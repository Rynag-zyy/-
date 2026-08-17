<script setup lang="ts">
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { isDark } from '../composables/theme'

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent])

const props = defineProps<{ budget: number; breakdown: Record<string, number> }>()

const CATEGORY_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899']

const rows = computed(() => {
  const skip = new Set(['总预算', '总计预算', '总计'])
  return Object.entries(props.breakdown || {})
    .filter(([k, v]) => !skip.has(k) && typeof v === 'number' && v > 0)
    .map(([k, v]) => ({ name: k, value: Math.round(v) }))
})

const total = computed(() => props.budget)

const dailyAvg = computed(() => rows.value.reduce((s, r) => s + r.value, 0) || props.budget)

const chartOption = computed(() => {
  const isD = isDark.value
  const text = isD ? 'rgba(255,255,255,0.7)' : 'rgba(15,23,42,0.75)'
  const data = rows.value.length
    ? rows.value
    : [{ name: '未细分', value: Math.round(props.budget) }]
  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: isD ? '#1e293b' : '#fff',
      borderColor: 'rgba(148,163,184,0.3)',
      textStyle: { color: isD ? '#fff' : '#0f172a' },
      formatter: '{b}: ¥{c} ({d}%)',
    },
    legend: {
      bottom: 0,
      textStyle: { color: text, fontSize: 11 },
      itemWidth: 10,
      itemHeight: 10,
      icon: 'circle',
    },
    series: [
      {
        name: '费用分布',
        type: 'pie',
        radius: ['48%', '72%'],
        center: ['50%', '44%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: 'transparent', borderWidth: 2, borderRadius: 6 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 15, fontWeight: 700, color: text } },
        data: data.map((d, i) => ({ ...d, itemStyle: { color: CATEGORY_COLORS[i % CATEGORY_COLORS.length] } })),
      },
    ],
  }
})
</script>

<template>
  <div class="glass print-card glass-hover p-5 sm:p-6">
    <div class="mb-4 flex items-center justify-between">
      <h3 class="text-sm font-bold text-[var(--text-1)]">费用汇总</h3>
      <div class="flex items-center gap-4 text-xs">
        <span class="text-[var(--text-3)]">
          总预算 <span class="mono font-bold text-[var(--text-1)]">¥{{ total.toLocaleString() }}</span>
        </span>
        <span class="text-[var(--text-3)]">
          日均 <span class="mono font-bold text-[var(--accent)]">¥{{ Math.round(dailyAvg).toLocaleString() }}</span>
        </span>
      </div>
    </div>
    <VChart class="h-64" :option="chartOption" autoresize />
  </div>
</template>