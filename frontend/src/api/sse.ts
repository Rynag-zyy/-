import type { PlanRequest, SseEvent } from '../types'

export interface StreamHandlers {
  onEvent: (evt: SseEvent) => void
  onDone?: (result?: SseEvent['result']) => void
  onError?: (msg: string) => void
  signal?: AbortSignal
}

function parseEventBlock(block: string, emit: (evt: SseEvent) => void) {
  for (const line of block.split('\n')) {
    if (!line.startsWith('data:')) continue
    const payload = line.slice(5).trim()
    if (!payload) continue
    try {
      emit(JSON.parse(payload) as SseEvent)
    } catch {
      /* 忽略损坏帧 */
    }
  }
}

/**
 * POST SSE 流式接收（后端 /api/trip/plan?stream=true）。
 * 使用 fetch + ReadableStream 解析，支持 AbortController 取消。
 */
export async function streamPlan(req: PlanRequest, handlers: StreamHandlers): Promise<void> {
  const { onEvent, onDone, onError, signal } = handlers
  let resp: Response
  try {
    resp = await fetch('/api/trip/plan?stream=true', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
      signal,
    })
  } catch (err: any) {
    if (err?.name === 'AbortError') return
    onError?.(err?.message || '网络请求失败')
    return
  }

  if (!resp.ok || !resp.body) {
    onError?.(`HTTP ${resp.status}`)
    return
  }

  const reader = resp.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let lastResult: SseEvent['result'] | undefined

  try {
    // eslint-disable-next-line no-constant-condition
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      let idx = buffer.indexOf('\n\n')
      while (idx !== -1) {
        const block = buffer.slice(0, idx)
        buffer = buffer.slice(idx + 2)
        parseEventBlock(block, (evt) => {
          if (evt.result) lastResult = evt.result
          onEvent(evt)
        })
        idx = buffer.indexOf('\n\n')
      }
    }
    // 尾部残帧
    if (buffer.trim()) parseEventBlock(buffer, onEvent)
    onDone?.(lastResult)
  } catch (err: any) {
    if (err?.name === 'AbortError') return
    onError?.(err?.message || '流式解析失败')
  }
}

/**
 * GET 实时进度（后端 /api/trip/stream?session_id=），基于 EventSource。
 * 用于"查看中间结果 / 实时进度"。返回关闭函数。
 */
export function connectProgress(
  sessionId: string,
  onEvent: (evt: SseEvent) => void,
  onClose: () => void,
): () => void {
  const es = new EventSource(`/api/trip/stream?session_id=${encodeURIComponent(sessionId)}`)
  es.onmessage = (e) => {
    try {
      onEvent(JSON.parse(e.data) as SseEvent)
    } catch {
      /* ignore */
    }
  }
  es.onerror = () => {
    es.close()
    onClose()
  }
  return () => es.close()
}