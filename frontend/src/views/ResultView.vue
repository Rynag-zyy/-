<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, Compass, Footprints, CalendarRange, AlertCircle } from 'lucide-vue-next'
import NavBar from '../components/NavBar.vue'
import SseProgress from '../components/SseProgress.vue'
import ResultOverview from '../components/ResultOverview.vue'
import ItineraryTimeline from '../components/ItineraryTimeline.vue'
import DiningHotelSection from '../components/DiningHotelSection.vue'
import KnowledgeGraph from '../components/KnowledgeGraph.vue'
import XhsNote from '../components/XhsNote.vue'
import AIChat from '../components/AIChat.vue'
import BudgetChart from '../components/BudgetChart.vue'
import SidebarMap from '../components/SidebarMap.vue'
import { usePlanStore } from '../stores/plan'

const router = useRouter()
const store = usePlanStore()

const result = computed(() => store.result)
const running = computed(() => store.running)
const events = computed(() => store.events)

const hasContent = computed(() => !!store.result || store.running)

const totalAttractions = computed(() => store.result?.attractions.length || 0)

// ---------- 聚焦某天：滚动到对应卡片 ----------
const dayRefs = new Map<number, HTMLElement>()
function setDayRef(day: number) {
  return (el: any) => {
    if (el) dayRefs.set(day, el as HTMLElement)
  }
}
function focusDay(day: number) {
  const el = dayRefs.get(day)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'center' })
    el.classList.remove('ring-flash')
    void el.offsetWidth
    el.classList.add('ring-flash')
  }
}

// ---------- 滚动进度条 ----------
const scrollTop = ref(0)
function onScroll() {
  const max = document.documentElement.scrollHeight - window.innerHeight
  scrollTop.value = max > 0 ? (window.scrollY / max) * 100 : 0
}
onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
onUnmounted(() => window.removeEventListener('scroll', onScroll))

function goHome() {
  router.push('/')
}

// ---------- 滚动渐显：结果到达后再挂载观察器（reveal 默认透明） ----------
let revealObserver: IntersectionObserver | null = null

function observeReveal() {
  revealObserver?.disconnect()
  const els = Array.from(document.querySelectorAll<HTMLElement>('.reveal'))
  if (!els.length) return
  revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible')
          revealObserver?.unobserve(e.target)
        }
      })
    },
    { threshold: 0.12 },
  )
  els.forEach((el) => revealObserver?.observe(el))
}

watch(
  () => store.result,
  async () => {
    await nextTick()
    observeReveal()
  },
  { immediate: true },
)

onUnmounted(() => revealObserver?.disconnect())

const tips = computed(() => {
  const t: string[] = []
  if (store.result?.suggestion) t.push(store.result.suggestion)
  const hasRain = store.result?.weather.some((w) => /雨/.test(w.day_weather || ''))
  if (hasRain) t.push('行程中有降雨天气，记得带伞')
  t.push('热门景点建议提前 1-3 天预约门票')
  t.push('当地特色美食可安排非高峰时段体验')
  return t.slice(0, 4)
})
</script>

<template>
  <div class="min-h-screen">
    <div class="scroll-progress no-print" :style="{ width: `${scrollTop}%` }" />
    <NavBar />

    <main class="mx-auto max-w-7xl px-4 pb-16 pt-24 sm:px-6">
      <!-- 顶部返回 -->
      <button
        class="no-print mb-5 flex items-center gap-1.5 text-sm text-[var(--text-2)] transition hover:text-[var(--text-1)]"
        @click="goHome"
      >
        <ArrowLeft :size="16" /> 返回首页
      </button>

      <!-- 空状态 -->
      <div
        v-if="!hasContent"
        class="glass mx-auto mt-16 flex max-w-md flex-col items-center gap-3 p-10 text-center"
      >
        <Compass class="text-[var(--primary)]" :size="42" />
        <p class="text-[var(--text-1)]">还没有行程，先去规划一个吧</p>
        <button
          class="rounded-xl bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] px-6 py-2.5 text-sm font-semibold text-white shadow-lg shadow-[var(--primary-glow)]"
          @click="goHome"
        >
          开始规划 ✨
        </button>
      </div>

      <template v-else>
        <!-- SSE 进度 -->
        <div v-if="running || events.length" class="no-print mb-6">
          <SseProgress :events="events" :running="running" @cancel="store.cancel()" />
        </div>

        <div
          v-if="store.error"
          class="mb-5 flex items-center gap-2 rounded-xl border border-red-400/30 bg-red-500/10 px-4 py-3 text-sm text-red-300"
        >
          <AlertCircle :size="16" />
          {{ store.error }}
        </div>

        <!-- 结果 -->
        <div v-if="result" class="grid gap-6 lg:grid-cols-[1fr_380px]">
          <!-- 左主内容 -->
          <div class="min-w-0 space-y-6">
            <ResultOverview :result="result" />

            <!-- 每日行程 -->
            <div class="space-y-5">
              <h3 class="flex items-center gap-2 text-base font-bold text-[var(--text-1)]">
                <CalendarRange class="text-[var(--primary)]" :size="18" />
                每日行程
              </h3>
              <div
                v-for="d in result.itinerary"
                :key="d.day"
                :ref="setDayRef(d.day)"
                class="reveal"
                :style="{ transitionDelay: `${(d.day - 1) * 0.08}s` }"
              >
                <ItineraryTimeline :day="d" @focus="focusDay(d.day)" />
              </div>
            </div>

            <!-- 美食与酒店 -->
            <div class="reveal" :style="{ transitionDelay: `${result.itinerary.length * 0.08}s` }">
              <DiningHotelSection :result="result" />
            </div>

            <!-- 知识图谱 -->
            <div
              v-if="result.graph?.nodes?.length"
              class="glass print-card reveal p-5 sm:p-6"
              :style="{ transitionDelay: `${(result.itinerary.length + 1) * 0.08}s` }"
            >
              <div class="mb-3 flex items-center justify-between">
                <h3 class="flex items-center gap-2 text-base font-bold text-[var(--text-1)]">
                  <svg class="text-[var(--primary)]" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="12" cy="18" r="3"/><path d="M9 8l2 7M15 8l-2 7"/></svg>
                  知识图谱
                </h3>
                <XhsNote :plan="result" />
              </div>
              <KnowledgeGraph :graph="result.graph" />
              <p class="mt-2 text-[10px] text-[var(--text-3)]">节点=城市/日程/景点/酒店/餐饮/天气/预算，连线=行程关系；可拖动、缩放。</p>
            </div>

            <!-- 费用汇总 -->
            <BudgetChart :budget="result.budget" :breakdown="result.budget_breakdown" />
          </div>

          <!-- 右侧侧边栏 -->
          <aside class="space-y-6 lg:sticky lg:top-20 lg:self-start">
            <!-- 地图 -->
            <div class="glass print-card overflow-hidden p-3">
              <h3 class="mb-2 px-1 text-sm font-bold text-[var(--text-1)]">景点地图</h3>
              <SidebarMap
                :attractions="result.attractions"
                :itinerary="result.itinerary"
                :destination="result.destination"
                :height="'380px'"
                @focus="focusDay"
              />
            </div>

            <!-- 行程摘要 -->
            <div class="glass print-card p-5">
              <h3 class="mb-4 text-sm font-bold text-[var(--text-1)]">行程摘要</h3>

              <div class="mb-4 grid grid-cols-3 gap-2 text-center">
                <div class="rounded-xl bg-[var(--card)] p-3">
                  <div class="text-lg font-black text-[var(--primary)]">{{ result.days }}</div>
                  <div class="text-[10px] text-[var(--text-3)]">总天数</div>
                </div>
                <div class="rounded-xl bg-[var(--card)] p-3">
                  <div class="flex items-center justify-center gap-1 text-lg font-black text-[var(--accent)]">
                    <Footprints :size="16" /> {{ totalAttractions }}
                  </div>
                  <div class="text-[10px] text-[var(--text-3)]">景点数</div>
                </div>
                <div class="rounded-xl bg-[var(--card)] p-3">
                  <div class="text-lg font-black text-[var(--highlight)]">{{ result.itinerary.length }}</div>
                  <div class="text-[10px] text-[var(--text-3)]">行程卡</div>
                </div>
              </div>

              <!-- 每日天气概览 -->
              <div class="mb-4">
                <div class="mb-2 text-xs font-medium text-[var(--text-2)]">每日天气</div>
                <div class="flex gap-2">
                  <div
                    v-for="(w, i) in result.weather.slice(0, result.days)"
                    :key="i"
                    class="flex-1 rounded-lg bg-[var(--card)] py-1.5 text-center"
                  >
                    <div class="text-[10px] text-[var(--text-3)]">D{{ i + 1 }}</div>
                    <div class="text-sm">
                      {{ /雨/.test(w.day_weather || '') ? '🌧️' : /云/.test(w.day_weather || '') ? '☁️' : '☀️' }}
                    </div>
                    <div class="mono text-[10px] text-[var(--text-2)]">{{ w.day_temp || '-' }}°</div>
                  </div>
                </div>
              </div>

              <!-- 实用 Tips -->
              <div>
                <div class="mb-2 text-xs font-medium text-[var(--text-2)]">实用 Tips</div>
                <ul class="space-y-2">
                  <li
                    v-for="(t, i) in tips"
                    :key="i"
                    class="flex items-start gap-2 rounded-lg bg-[var(--track)]/60 px-2.5 py-2 text-xs leading-relaxed text-[var(--text-2)]"
                  >
                    <span>💡</span>{{ t }}
                  </li>
                </ul>
              </div>
            </div>
          </aside>
        </div>
      </template>
    </main>

    <AIChat v-if="result" :plan="result" />
  </div>
</template>

<style scoped>
.ring-flash {
  animation: ring-flash 1.2s ease;
}
@keyframes ring-flash {
  0%,
  100% {
    box-shadow: 0 0 0 0 rgba(59, 130, 246, 0);
  }
  30% {
    box-shadow: 0 0 0 6px rgba(59, 130, 246, 0.4);
  }
}
</style>