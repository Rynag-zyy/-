import { defineStore } from 'pinia'
import type { PlanRequest, PlanResult, SseEvent } from '../types'

interface PlanState {
  sessionId: string
  running: boolean
  events: SseEvent[]
  result: PlanResult | null
  error: string
  lastRequest: PlanRequest | null
  abort: AbortController | null
}

const defaultSession = () => {
  let sid = localStorage.getItem('tripai-session')
  if (!sid) {
    sid = `user_${Math.random().toString(36).slice(2, 8)}`
    localStorage.setItem('tripai-session', sid)
  }
  return sid
}

export const usePlanStore = defineStore('plan', {
  state: (): PlanState => ({
    sessionId: defaultSession(),
    running: false,
    events: [],
    result: null,
    error: '',
    lastRequest: null,
    abort: null,
  }),

  getters: {
    progress: (s) => (s.events.length ? Math.max(0, s.events[s.events.length - 1].progress) : 0),
    finished: (s) => s.progress >= 100 && !!s.result,
  },

  actions: {
    reset() {
      this.events = []
      this.error = ''
      this.running = false
    },
    start(req: PlanRequest) {
      this.sessionId = req.session_id
      this.lastRequest = req
      this.running = true
      this.result = null
      this.events = []
      this.error = ''
      this.abort = new AbortController()
    },
    pushEvent(evt: SseEvent) {
      this.events.push(evt)
      if (evt.result) this.result = evt.result
      if (evt.error) this.error = evt.step
    },
    finish(result?: PlanResult) {
      if (result) this.result = result
      this.running = false
    },
    fail(msg: string) {
      this.error = msg
      this.running = false
    },
    cancel() {
      this.abort?.abort()
      this.abort = null
      this.running = false
    },
    setResult(result: PlanResult) {
      this.result = result
      this.running = false
    },
  },
})