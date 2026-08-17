<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Plane, ArrowRight } from 'lucide-vue-next'
import NavBar from '../components/NavBar.vue'
import ParticleField from '../components/ParticleField.vue'
import TripForm from '../components/TripForm.vue'
import { streamPlan } from '../api/sse'
import { usePlanStore } from '../stores/plan'
import type { PlanRequest } from '../types'

const router = useRouter()
const store = usePlanStore()

const title = 'AI 为你定制专属旅行'
const subtitle = '输入目的地，3 秒生成你的完美行程'

const trustBadges = [
  { n: '10,000+', label: '位旅行者规划行程' },
  { n: '98.6%', label: '行程满意率' },
  { n: '200+', label: '覆盖城市' },
  { n: '3s', label: '极速生成' },
]

const partners = ['携程', '飞猪', '高德地图', '同程', '去哪儿']

const submitting = ref(false)

async function onPlan(payload: PlanRequest) {
  if (submitting.value) return
  submitting.value = true
  store.start(payload)
  router.push('/result')
  try {
    await streamPlan(payload, {
      onEvent: (evt) => store.pushEvent(evt),
      onDone: (r) => store.finish(r),
      onError: (m) => store.fail(m),
      signal: store.abort?.signal,
    })
  } finally {
    store.finish()
    submitting.value = false
  }
}

// ---------- 逐字渐显标题 ----------
const chars = title.split('')
const entered = ref(false)
onMounted(() => {
  entered.value = true
})

// ---------- 滚动进度条 ----------
const scrollTop = ref(0)
function onScroll() {
  const max = document.documentElement.scrollHeight - window.innerHeight
  scrollTop.value = max > 0 ? (window.scrollY / max) * 100 : 0
}
onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
onUnmounted(() => window.removeEventListener('scroll', onScroll))

const scrollBarStyle = computed(() => ({ width: `${scrollTop.value}%` }))
</script>

<template>
  <div class="relative min-h-screen overflow-x-hidden">
    <div class="scroll-progress no-print" :style="scrollBarStyle" />

    <!-- 背景 -->
    <div class="pointer-events-none fixed inset-0 -z-10">
      <ParticleField />
      <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(59,130,246,0.18),transparent_60%)]" />
    </div>

    <NavBar />

    <!-- Hero -->
    <section class="relative flex min-h-screen items-center justify-center px-4 pt-20">
      <div class="mx-auto w-full max-w-3xl text-center">
        <!-- 标题 -->
        <h1 class="mb-5 text-4xl font-black leading-tight tracking-tight sm:text-6xl">
          <span
            v-for="(c, i) in chars"
            :key="i"
            class="inline-block gradient-text"
            :style="{
              animation: entered ? `char-in 0.55s cubic-bezier(0.2,0.8,0.2,1) ${0.05 * i}s both` : 'none',
            }"
          >
            {{ c }}
          </span>
        </h1>

        <!-- 副标题 -->
        <p
          class="mb-10 text-base text-[var(--text-2)] sm:text-lg"
          :class="entered ? 'animate-[fade-up_0.7s_0.6s_ease_both]' : ''"
        >
          {{ subtitle }}
        </p>

        <!-- 输入表单 -->
        <div class="max-w-xl mx-auto" :class="entered ? 'animate-[fade-up_0.7s_0.75s_ease_both]' : ''">
          <TripForm @submit="onPlan" />
        </div>
      </div>
    </section>

    <!-- 信任标识 -->
    <section class="mx-auto max-w-5xl px-6 pb-10">
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div v-for="b in trustBadges" :key="b.label" class="glass glass-hover p-4 text-center">
          <div class="text-xl font-black text-[var(--text-1)]">{{ b.n }}</div>
          <div class="mt-1 text-xs text-[var(--text-3)]">{{ b.label }}</div>
        </div>
      </div>

      <div class="mt-8 flex flex-wrap items-center justify-center gap-3 text-[var(--text-3)]">
        <span class="mr-2 text-xs">数据合作伙伴</span>
        <span
          v-for="p in partners"
          :key="p"
          class="rounded-full border border-[var(--card-border)] bg-[var(--card)] px-3 py-1 text-xs opacity-70 grayscale transition hover:opacity-100 hover:grayscale-0"
        >
          {{ p }}
        </span>
      </div>
    </section>

    <!-- 底部提示 -->
    <footer class="flex flex-col items-center gap-2 pb-10 text-xs text-[var(--text-3)]">
      <div class="flex items-center gap-1">
        <Plane :size="13" /> 多智能体协作 · Harness 安全层 · SSE 流式
        <ArrowRight class="animate-pulse" :size="13" />
      </div>
      <span>© 2026 TripAI · FastAPI + LangGraph + DeepSeek + 高德地图</span>
    </footer>
  </div>
</template>