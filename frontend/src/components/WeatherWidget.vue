<script setup lang="ts">
import { computed } from 'vue'
import type { WeatherItem } from '../types'

const props = defineProps<{ weather: WeatherItem[]; destination: string }>()

function iconOf(w: WeatherItem): string {
  const s = String(w.day_weather || w.night_weather || '')
  if (s.includes('雷')) return '⛈️'
  if (s.includes('雨')) return '🌧️'
  if (s.includes('雪')) return '❄️'
  if (s.includes('云')) return '☁️'
  if (s.includes('阴')) return '⛅'
  if (s.includes('雾')) return '🌫️'
  if (s.includes('晴')) return '☀️'
  return '🌤️'
}

const today = computed(() => props.weather[0])
const rest = computed(() => props.weather.slice(0, 7))
</script>

<template>
  <div class="flex items-center gap-4">
    <div class="text-center">
      <div class="text-3xl">{{ today ? iconOf(today) : '🌤️' }}</div>
      <div class="mono mt-1 text-lg font-bold text-[var(--text-1)]">
        {{ today?.day_temp || '-' }}°
      </div>
      <div class="text-[11px] text-[var(--text-3)]">{{ destination }}</div>
    </div>

    <div class="flex-1">
      <div class="mb-1 text-xs text-[var(--text-2)]">{{ today?.day_weather || '—' }} · {{ today?.day_wind || '' }}</div>
      <div class="flex gap-2.5 overflow-x-auto pb-1">
        <div
          v-for="(w, i) in rest"
          :key="i"
          class="flex min-w-[46px] flex-col items-center rounded-lg bg-[var(--card)] px-1.5 py-1.5"
        >
          <span class="text-[10px] text-[var(--text-3)]">
            {{ i === 0 ? '今' : (w.date || `D${i + 1}`).slice(-2) }}
          </span>
          <span class="text-base">{{ iconOf(w) }}</span>
          <span class="mono text-[10px] text-[var(--text-2)]">{{ w.day_temp || '-' }}°</span>
        </div>
      </div>
    </div>
  </div>
</template>