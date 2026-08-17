<script setup lang="ts">
import { computed } from 'vue'
import { UtensilsCrossed, BedDouble } from 'lucide-vue-next'
import type { DayPlan, PlanResult } from '../types'

const props = defineProps<{ result: PlanResult }>()

interface DiningItem {
  name: string
  price: number
  specialty?: string
  days: number[]
}
interface HotelItem {
  name: string
  price: number
  specialty?: string
  days: number[]
}

function foodLike(text?: string): boolean {
  return /餐|饭|火锅|小吃|美食|早餐|午餐|晚餐|馆|面|粉|汤/.test(text || '')
}
function stayLike(text?: string): boolean {
  return /酒店|民宿|住宿|旅馆|客栈/.test(text || '')
}

/** 从当天活动兜底提取餐饮/住宿（兼容旧历史数据） */
function fallbackOf(day: DayPlan, kind: 'food' | 'stay'): { name: string; price: number; specialty?: string }[] {
  const acts = [day.morning, day.afternoon, day.evening].filter((a) => a && a.activity)
  const matched = acts.filter((a) => (kind === 'food' ? foodLike(a!.activity) : stayLike(a!.activity)))
  return matched.map((a) => ({
    name: a!.activity,
    price: a!.cost || 0,
    specialty: kind === 'food' ? '当地特色' : '行程住宿',
  }))
}

const dining = computed<DiningItem[]>(() => {
  const map = new Map<string, DiningItem>()
  for (const d of props.result.itinerary) {
    const sources = (d.dining && d.dining.length ? d.dining : fallbackOf(d, 'food')) || []
    for (const f of sources) {
      const cur = map.get(f.name)
      if (cur) {
        if (!cur.days.includes(d.day)) cur.days.push(d.day)
      } else {
        map.set(f.name, { name: f.name, price: f.price, specialty: f.specialty, days: [d.day] })
      }
    }
  }
  return Array.from(map.values())
})

const hotels = computed<HotelItem[]>(() => {
  const map = new Map<string, HotelItem>()
  for (const d of props.result.itinerary) {
    const sources = d.hotel?.name ? [d.hotel] : fallbackOf(d, 'stay')
    for (const h of sources) {
      if (!h.name) continue
      const cur = map.get(h.name)
      if (cur) {
        if (!cur.days.includes(d.day)) cur.days.push(d.day)
      } else {
        map.set(h.name, { name: h.name, price: h.price, specialty: h.specialty, days: [d.day] })
      }
    }
  }
  return Array.from(map.values())
})
</script>

<template>
  <div class="glass print-card p-5 sm:p-6">
    <div class="mb-4 flex items-center gap-2">
      <UtensilsCrossed class="text-[var(--highlight)]" :size="18" />
      <h3 class="text-base font-bold text-[var(--text-1)]">美食与酒店</h3>
      <span class="text-xs text-[var(--text-3)]">顺路推荐 · 当地特色 · 预算联动</span>
    </div>

    <div class="grid gap-2.5 sm:grid-cols-2">
      <!-- 当地美食 -->
      <div class="rounded-xl border border-orange-400/25 bg-orange-400/5 p-3">
        <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--highlight)]">
          <UtensilsCrossed :size="13" /> 当地美食
        </div>
        <div class="space-y-2">
          <div
            v-if="dining.length === 0"
            class="rounded-lg bg-[var(--card)]/70 px-2.5 py-2 text-xs text-[var(--text-3)]"
          >
            该行程暂未推荐当地美食
          </div>
          <div
            v-for="d in dining"
            :key="d.name"
            class="rounded-lg bg-[var(--card)]/70 px-2.5 py-2"
          >
            <div class="flex items-center justify-between gap-2 text-xs">
              <span class="truncate text-[var(--text-1)]">{{ d.name }}</span>
              <span class="mono shrink-0 font-semibold text-[var(--highlight)]">¥{{ d.price }}</span>
            </div>
            <div class="mt-1 flex items-center gap-1.5">
              <span
                v-if="d.specialty"
                class="shrink-0 rounded bg-orange-400/15 px-1.5 py-0.5 text-[10px] text-[var(--highlight)]"
              >
                {{ d.specialty }}
              </span>
              <span class="flex flex-wrap gap-1">
                <span
                  v-for="day in d.days"
                  :key="day"
                  class="rounded-full bg-[var(--track)] px-1.5 py-0.5 text-[10px] text-[var(--text-2)]"
                >
                  D{{ day }}
                </span>
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 推荐酒店 -->
      <div class="rounded-xl border border-purple-400/25 bg-purple-400/5 p-3">
        <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--primary)]">
          <BedDouble :size="13" /> 推荐酒店
        </div>
        <div class="space-y-2">
          <div
            v-if="hotels.length === 0"
            class="rounded-lg bg-[var(--card)]/70 px-2.5 py-2 text-xs text-[var(--text-3)]"
          >
            该行程暂未推荐酒店
          </div>
          <div
            v-for="h in hotels"
            :key="h.name"
            class="rounded-lg bg-[var(--card)]/70 px-2.5 py-2"
          >
            <div class="flex items-center justify-between gap-2 text-xs">
              <span class="truncate text-[var(--text-1)]">{{ h.name }}</span>
              <span class="mono shrink-0 font-semibold text-[var(--primary)]">¥{{ h.price }}</span>
            </div>
            <div class="mt-1 flex items-center gap-1.5">
              <span
                v-if="h.specialty"
                class="shrink-0 rounded bg-purple-400/15 px-1.5 py-0.5 text-[10px] text-[var(--primary)]"
              >
                {{ h.specialty }}
              </span>
              <span class="flex flex-wrap gap-1">
                <span
                  v-for="day in h.days"
                  :key="day"
                  class="rounded-full bg-[var(--track)] px-1.5 py-0.5 text-[10px] text-[var(--text-2)]"
                >
                  D{{ day }}
                </span>
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>