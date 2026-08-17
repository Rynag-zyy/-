import axios from 'axios'
import type { HealthInfo, HistoryRow, PlanRequest, PlanResult } from '../types'

const client = axios.create({
  baseURL: '/api',
  timeout: 90000,
})

client.interceptors.response.use(
  (resp) => resp,
  (err) => {
    const msg =
      err?.response?.data?.detail || err?.response?.data?.msg || err?.message || '请求失败'
    return Promise.reject(new Error(msg))
  },
)

export async function fetchHealth(): Promise<HealthInfo> {
  const resp = await fetch('/health')
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
  return resp.json()
}

export async function planTrip(req: PlanRequest): Promise<PlanResult> {
  const { data } = await client.post<PlanResult>('/trip/plan', req)
  return data
}

export async function fetchHistory(sessionId: string): Promise<HistoryRow[]> {
  const { data } = await client.get<{ items: HistoryRow[] }>('/trip/history', {
    params: { session_id: sessionId },
  })
  return data.items || []
}

export async function tripChat(message: string, plan: PlanResult, history: { role: string; content: string }[] = []) {
  const { data } = await client.post<{ success: boolean; reply: string }>('/trip/chat', {
    message,
    plan,
    history,
  })
  return data
}

export async function genXhsNote(plan: PlanResult, style = '种草攻略') {
  const { data } = await client.post<{ success: boolean; note: string }>('/trip/xhs', {
    plan,
    style,
  })
  return data
}