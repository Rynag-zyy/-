<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { MessageCircle, X, Send, Bot, Sparkles } from 'lucide-vue-next'
import type { PlanResult } from '../types'
import { tripChat } from '../api/client'

interface Msg {
  role: 'user' | 'assistant'
  content: string
}

const props = defineProps<{ plan: PlanResult }>()

const open = ref(false)
const loading = ref(false)
const input = ref('')
const list = ref<Msg[]>([])
const box = ref<HTMLElement | null>(null)

function scrollBottom() {
  nextTick(() => {
    if (box.value) box.value.scrollTop = box.value.scrollHeight
  })
}

function push(role: Msg['role'], content: string) {
  list.value.push({ role, content })
  scrollBottom()
}

async function send() {
  const text = input.value.trim()
  if (!text || loading.value) return
  input.value = ''
  push('user', text)
  loading.value = true
  try {
    const history = list.value.slice(0, -1).map((m) => ({ role: m.role, content: m.content }))
    const res = await tripChat(text, props.plan, history)
    push('assistant', res.success ? res.reply : `⚠️ ${res.reply}`)
  } catch (e: any) {
    push('assistant', `⚠️ 请求失败：${e?.message || '网络异常'}`)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <!-- 悬浮按钮 -->
  <div class="no-print fixed bottom-6 right-6 z-50">
    <Transition name="fade">
      <div v-if="open" class="chat-panel">
        <div class="flex items-center justify-between border-b border-[var(--card-border)] bg-[var(--card)]/80 px-4 py-3 backdrop-blur">
          <div class="flex items-center gap-2">
            <Bot class="text-[var(--primary)]" :size="18" />
            <span class="text-sm font-bold text-[var(--text-1)]">伴游 AI</span>
          </div>
          <button class="rounded-lg p-1 text-[var(--text-3)] transition hover:bg-[var(--track)] hover:text-[var(--text-1)]" @click="open = false">
            <X :size="16" />
          </button>
        </div>

        <div ref="box" class="flex-1 space-y-3 overflow-y-auto px-4 py-4">
          <div v-if="list.length === 0" class="pt-6 text-center">
            <Sparkles class="mx-auto text-[var(--primary)]" :size="28" />
            <p class="mt-2 text-xs text-[var(--text-3)]">
              我是你的贴身伴游管家 🌟<br />可以问我行程细节、景点预约、美食酒店、天气交通……
            </p>
          </div>
          <div
            v-for="(m, i) in list"
            :key="i"
            class="flex"
            :class="m.role === 'user' ? 'justify-end' : 'justify-start'"
          >
            <div
              class="max-w-[85%] whitespace-pre-wrap rounded-2xl px-3.5 py-2 text-xs leading-relaxed"
              :class="
                m.role === 'user'
                  ? 'rounded-br-sm bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] text-white'
                  : 'rounded-bl-sm bg-[var(--card)] text-[var(--text-1)]'
              "
            >
              {{ m.content }}
            </div>
          </div>
          <div v-if="loading" class="flex justify-start">
            <div class="rounded-2xl rounded-bl-sm bg-[var(--card)] px-3.5 py-2 text-xs text-[var(--text-3)]">
              正在思考…
            </div>
          </div>
        </div>

        <div class="border-t border-[var(--card-border)] bg-[var(--card)]/80 p-3 backdrop-blur">
          <div class="flex gap-2">
            <input
              v-model="input"
              type="text"
              placeholder="问点关于行程的…"
              class="flex-1 rounded-xl border border-[var(--card-border)] bg-[var(--track)]/50 px-3.5 py-2 text-xs text-[var(--text-1)] outline-none transition placeholder:text-[var(--text-3)] focus:border-[var(--primary)]"
              @keydown.enter="send"
            />
            <button
              class="flex items-center gap-1 rounded-xl bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] px-3.5 py-2 text-xs font-semibold text-white shadow-lg shadow-[var(--primary-glow)] disabled:opacity-50"
              :disabled="loading"
              @click="send"
            >
              <Send :size="14" />
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <button
      class="flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] text-white shadow-xl shadow-[var(--primary-glow)] transition-transform hover:scale-110"
      @click="open = !open"
    >
      <MessageCircle :size="22" />
    </button>
  </div>
</template>

<style scoped>
.chat-panel {
  position: absolute;
  right: 0;
  bottom: 76px;
  width: 340px;
  height: 460px;
  display: flex;
  flex-direction: column;
  border-radius: 1rem;
  border: 1px solid var(--card-border);
  background: var(--card);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
  overflow: hidden;
}
.fade-enter-active,
.fade-leave-active {
  transition: all 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(8px) scale(0.98);
}
</style>