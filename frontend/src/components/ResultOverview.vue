<script setup lang="ts">
import { computed } from 'vue'
import { Download, Share2, MapPin, CalendarDays, Wallet, Layers } from 'lucide-vue-next'
import type { PlanResult } from '../types'
import WeatherWidget from './WeatherWidget.vue'
import { toastInfo } from '../utils/message'

const props = defineProps<{ result: PlanResult }>()

const totalSpent = computed(() => {
  const bb = props.result.budget_breakdown || {}
  return Object.entries(bb)
    .filter(([k, v]) => !/总/.test(k) && typeof v === 'number')
    .reduce((s, [, v]) => s + v, 0)
})

function exportPdf() {
  window.print()
}

async function share() {
  const text = `🧭 我的 ${props.result.destination} ${props.result.days} 天行程已生成，预算 ¥${props.result.budget}`
  if (navigator.share) {
    try {
      await navigator.share({ title: 'TripAI 行程', text })
    } catch {
      /* 用户取消 */
    }
  } else {
    try {
      await navigator.clipboard.writeText(text)
      toastInfo('行程摘要已复制到剪贴板')
    } catch {
      toastInfo('分享不可用')
    }
  }
}
</script>

<template>
  <div class="glass print-card glass-hover p-5 sm:p-6">
    <div class="flex flex-wrap items-start justify-between gap-4">
      <!-- 左侧：核心信息 -->
      <div>
        <div class="flex items-center gap-2">
          <span class="text-2xl">📍</span>
          <h2 class="text-2xl font-black text-[var(--text-1)]">{{ result.destination }}</h2>
          <span
            class="mono rounded-full bg-[var(--card)] px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-[var(--primary)]"
          >
            {{ result.source }}
          </span>
        </div>

        <div class="mt-3 flex flex-wrap gap-x-6 gap-y-2 text-sm">
          <span class="flex items-center gap-1.5 text-[var(--text-2)]">
            <CalendarDays class="text-[var(--primary)]" :size="15" />
            {{ result.days }} 天 {{ result.itinerary?.length || 0 }} 日行程
          </span>
          <span class="flex items-center gap-1.5 text-[var(--text-2)]">
            <Wallet class="text-[var(--accent)]" :size="15" />
            预算 ¥{{ result.budget.toLocaleString() }}
          </span>
          <span class="flex items-center gap-1.5 text-[var(--text-2)]">
            <MapPin class="text-[var(--highlight)]" :size="15" />
            {{ result.attractions.length }} 个景点
          </span>
        </div>

        <div class="mt-3 flex flex-wrap gap-1.5">
          <span
            v-for="p in result.preferences"
            :key="p"
            class="rounded-full border border-[var(--card-border)] px-2.5 py-0.5 text-[11px] text-[var(--text-2)]"
          >
            #{{ p }}
          </span>
        </div>

        <div
          v-if="result.optimized"
          class="mt-3 flex items-start gap-2 rounded-xl border border-[var(--primary)]/25 bg-[var(--primary)]/8 px-3 py-2 text-xs leading-relaxed text-[var(--text-2)]"
        >
          <span class="shrink-0">🧭</span>
          <span>
            {{ result.optimization_note || '主控已按景点间距统筹优化游览顺序' }}
          </span>
        </div>
      </div>

      <!-- 右侧：天气 + 导出 -->
      <div class="flex min-w-[240px] flex-1 flex-col gap-3 sm:max-w-[360px]">
        <div class="rounded-xl border border-[var(--card-border)] bg-[var(--card)] p-3">
          <WeatherWidget :weather="result.weather" :destination="result.destination" />
        </div>

        <div class="flex gap-2 no-print">
          <button
            class="flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] py-2 text-sm font-semibold text-white shadow-lg shadow-[var(--primary-glow)] transition hover:brightness-110 active:scale-[0.98]"
            @click="exportPdf"
          >
            <Download :size="15" /> 导出 PDF
          </button>
          <button
            class="flex items-center justify-center gap-1.5 rounded-xl border border-[var(--card-border)] bg-[var(--card)] px-4 py-2 text-sm font-medium text-[var(--text-2)] transition hover:text-[var(--text-1)] active:scale-[0.98]"
            @click="share"
          >
            <Share2 :size="15" /> 分享
          </button>
        </div>
      </div>
    </div>
  </div>
</template>