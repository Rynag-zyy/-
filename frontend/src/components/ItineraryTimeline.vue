<script setup lang="ts">
import { computed } from 'vue'
import { MapPin, Clock, Coins, Route, Utensils, BedDouble, Bus, Home, CloudSun, AlertTriangle, CalendarDays } from 'lucide-vue-next'
import { DAY_COLORS, type Activity, type DayPlan } from '../types'

const props = defineProps<{ day: DayPlan }>()
const emit = defineEmits<{ focus: [] }>()

interface NodeType {
  key: 'morning' | 'afternoon' | 'evening'
  label: string
  time: string
}

const nodes: NodeType[] = [
  { key: 'morning', label: '上午', time: '09:00 - 11:00' },
  { key: 'afternoon', label: '下午', time: '14:00 - 17:00' },
  { key: 'evening', label: '晚上', time: '18:30 - 21:00' },
]

const dayColor = computed(() => DAY_COLORS[(props.day.day - 1) % DAY_COLORS.length])

function typeOf(act?: Activity): { kind: 'sight' | 'food' | 'stay'; label: string } {
  const text = `${act?.activity || ''} ${act?.location || ''}`
  if (/酒店|民宿|住宿|旅馆/.test(text)) return { kind: 'stay', label: '住宿' }
  if (/餐|饭|火锅|小吃|美食|早餐|午餐|晚餐|馆/.test(text)) return { kind: 'food', label: '餐饮' }
  return { kind: 'sight', label: '景点' }
}

const KIND_COLOR: Record<string, string> = {
  sight: '#3b82f6',
  food: '#f59e0b',
  stay: '#8b5cf6',
}

function dayTotal(): number {
  return (props.day.morning?.cost || 0) + (props.day.afternoon?.cost || 0) + (props.day.evening?.cost || 0)
}

function duration(act?: Activity): string {
  const t = act?.time || ''
  if (!t) return '建议 2-3 小时'
  return t
}
</script>

<template>
  <div class="glass print-card glass-hover p-5 sm:p-6">
    <!-- 卡片头 -->
    <div class="mb-5 flex flex-wrap items-center gap-3">
      <span
        class="flex h-11 w-11 items-center justify-center rounded-xl text-sm font-black text-white shadow-lg"
        :style="{ backgroundColor: dayColor }"
      >
        {{ day.day }}
      </span>
      <div class="flex-1">
        <div class="text-base font-bold text-[var(--text-1)]">Day {{ day.day }}</div>
        <div class="text-xs text-[var(--text-3)]">{{ day.date || `第 ${day.day} 天` }}</div>
      </div>
      <div class="flex items-center gap-1.5 rounded-full bg-[var(--card)] px-3 py-1.5 text-xs">
        <Coins class="text-[var(--highlight)]" :size="13" />
        <span class="font-semibold text-[var(--text-1)]">¥{{ dayTotal() }}</span>
        <span class="text-[var(--text-3)]">今日花费</span>
      </div>
      <div
        v-if="day.distance_km"
        class="flex items-center gap-1 rounded-full bg-[color-mix(in_srgb,var(--primary)_12%,transparent)] px-3 py-1.5 text-xs"
        title="主控已按景点间距优化，避免折返跑"
      >
        <Route class="text-[var(--primary)]" :size="13" />
        <span class="mono font-semibold text-[var(--primary)]">{{ day.distance_km }}</span>
        <span class="text-[var(--text-3)]">公里</span>
      </div>
    </div>

    <!-- 行程描述 -->
    <p
      v-if="day.description"
      class="mb-4 rounded-xl border-l-4 border-[var(--primary)] bg-[var(--card)]/60 px-4 py-3 text-sm leading-relaxed text-[var(--text-2)]"
    >
      📝 {{ day.description }}
    </p>

    <!-- 交通 / 住宿 / 天气 概览 -->
    <div class="mb-4 flex flex-wrap gap-2">
      <span
        v-if="day.transportation"
        class="flex items-center gap-1.5 rounded-full bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-1)]"
      >
        <Bus class="text-[var(--accent)]" :size="13" /> {{ day.transportation }}
      </span>
      <span
        v-if="day.accommodation"
        class="flex items-center gap-1.5 rounded-full bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-1)]"
      >
        <Home class="text-[var(--primary)]" :size="13" /> {{ day.accommodation }}
      </span>
      <span
        v-if="day.weather"
        class="flex items-center gap-1.5 rounded-full bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-1)]"
      >
        <CloudSun class="text-[var(--highlight)]" :size="13" />
        {{ day.weather.day_weather || '天气' }} {{ day.weather.day_temp || '' }}°
        <template v-if="day.weather.night_weather"> / 夜 {{ day.weather.night_weather }} {{ day.weather.night_temp || '' }}°</template>
      </span>
      <span
        v-if="day.date"
        class="flex items-center gap-1.5 rounded-full bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-3)]"
      >
        <CalendarDays :size="13" /> {{ day.date }}
      </span>
    </div>

    <!-- 垂直时间线 -->
    <div class="relative">
      <div class="absolute bottom-3 left-[17px] top-3 w-px bg-[var(--track)]" />
      <div
        v-for="(n, i) in nodes"
        :key="n.key"
        class="relative mb-4 flex gap-4 last:mb-0"
      >
        <!-- 节点 -->
        <div class="relative z-10 flex w-[34px] shrink-0 justify-center pt-0.5">
          <span
            class="flex h-[18px] w-[18px] items-center justify-center rounded-full border-2 border-white/60 transition-transform duration-200 hover:scale-125"
            :style="{ backgroundColor: KIND_COLOR[typeOf(day[n.key]).kind], boxShadow: `0 0 10px ${KIND_COLOR[typeOf(day[n.key]).kind]}66` }"
          >
            <span class="text-[8px] font-bold text-white">{{ i + 1 }}</span>
          </span>
        </div>

        <!-- 内容 -->
        <div
          v-if="day[n.key]"
          class="group flex-1 rounded-xl border border-[var(--card-border)] bg-[var(--card)] p-3.5 transition hover:bg-[var(--card-hover)]"
          @click="emit('focus')"
        >
          <div class="flex flex-wrap items-center gap-2">
            <span
              class="rounded-full px-2 py-0.5 text-[10px] font-bold text-white"
              :style="{ backgroundColor: KIND_COLOR[typeOf(day[n.key]).kind] }"
            >
              {{ typeOf(day[n.key]).label }}
            </span>
            <span class="text-sm font-semibold text-[var(--text-1)]">{{ day[n.key]?.activity }}</span>
            <span
              v-if="day[n.key]?.cost"
              class="mono ml-auto rounded-full bg-[var(--track)] px-2 py-0.5 text-[11px] font-semibold text-[var(--highlight)]"
            >
              ¥{{ day[n.key]?.cost }}
            </span>
          </div>

          <div class="mt-1.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-[var(--text-3)]">
            <span v-if="n.time" class="flex items-center gap-1">
              <Clock :size="11" /> {{ n.time }}
            </span>
            <span v-if="day[n.key]?.location" class="flex items-center gap-1">
              <MapPin :size="11" /> {{ day[n.key]?.location }}
            </span>
            <span class="text-[var(--text-3)]/70">游玩 {{ duration(day[n.key]) }}</span>
          </div>

          <p
            v-if="day[n.key]?.tips"
            class="mt-2 rounded-lg bg-[var(--track)]/60 px-2.5 py-1.5 text-xs leading-relaxed text-[var(--text-2)]"
          >
            💡 {{ day[n.key]?.tips }}
          </p>
        </div>

        <div v-else class="flex-1 text-xs text-[var(--text-3)]">自由活动 / 休息</div>
      </div>
    </div>

    <!-- 景点安排：地址 / 游览时长 / 描述 / 预约提醒 -->
    <div v-if="day.attractions?.length" class="mt-5">
      <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--text-1)]">
        <MapPin :size="13" class="text-[#5AD8A6]" /> 景点安排
      </div>
      <div class="grid gap-2.5 sm:grid-cols-2">
        <div
          v-for="a in day.attractions"
          :key="a.name"
          class="rounded-xl border border-emerald-400/20 bg-emerald-400/5 p-3"
        >
          <div class="flex items-center gap-2">
            <span class="truncate text-sm font-semibold text-[var(--text-1)]">{{ a.name }}</span>
            <span
              v-if="a.ticket_price"
              class="mono ml-auto shrink-0 rounded-full bg-[var(--track)] px-2 py-0.5 text-[11px] font-semibold text-[var(--highlight)]"
            >
              ¥{{ a.ticket_price }}
            </span>
          </div>
          <div class="mt-2 space-y-1 text-xs text-[var(--text-3)]">
            <p v-if="a.address" class="flex items-start gap-1">
              <MapPin :size="11" class="mt-0.5 shrink-0" /> {{ a.address }}
            </p>
            <p v-if="a.visit_duration" class="flex items-center gap-1">
              <Clock :size="11" /> 建议游览 {{ a.visit_duration }} 分钟
            </p>
            <p v-if="a.description" class="leading-relaxed text-[var(--text-2)]">{{ a.description }}</p>
          </div>
          <div
            v-if="a.reservation_required"
            class="mt-2 flex items-start gap-1.5 rounded-lg border border-red-400/30 bg-red-500/10 px-2.5 py-1.5 text-xs text-red-300"
          >
            <AlertTriangle :size="12" class="mt-0.5 shrink-0" />
            <span>需提前预约{{ a.reservation_tips ? `：${a.reservation_tips}` : '' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 餐饮安排 -->
    <div v-if="day.meals?.length" class="mt-5 rounded-xl border border-orange-400/25 bg-orange-400/5 p-3">
      <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--highlight)]">
        <Utensils :size="13" /> 餐饮安排
      </div>
      <div class="space-y-1.5">
        <div
          v-for="m in day.meals"
          :key="m.type || m.name"
          class="flex items-center justify-between gap-2 text-xs"
        >
          <span class="flex min-w-0 items-center gap-1.5">
            <span
              class="shrink-0 rounded bg-[var(--track)] px-1.5 py-0.5 text-[10px] text-[var(--text-2)]"
            >
              {{ { breakfast: '早餐', lunch: '午餐', dinner: '晚餐', snack: '小吃' }[m.type || ''] || m.type || '餐饮' }}
            </span>
            <span class="truncate text-[var(--text-1)]">{{ m.name }}</span>
            <span v-if="m.description" class="hidden truncate text-[var(--text-3)] sm:inline">- {{ m.description }}</span>
          </span>
          <span v-if="m.estimated_cost" class="mono shrink-0 text-[var(--highlight)]">¥{{ m.estimated_cost }}</span>
        </div>
      </div>
    </div>

    <!-- 顺路推荐：美食 + 酒店（主控统筹，预算联动） -->
    <div v-if="day.dining?.length || day.hotel" class="mt-5 grid gap-2.5 sm:grid-cols-2">
      <div
        v-if="day.dining?.length"
        class="rounded-xl border border-orange-400/25 bg-orange-400/5 p-3"
      >
        <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--highlight)]">
          <Utensils :size="13" /> 顺路美食
        </div>
        <div class="space-y-1.5">
          <div
            v-for="d in day.dining"
            :key="d.name"
            class="flex items-center justify-between gap-2 text-xs"
          >
            <span class="flex min-w-0 items-center gap-1.5">
              <span class="truncate text-[var(--text-1)]">{{ d.name }}</span>
              <span
                v-if="d.specialty"
                class="shrink-0 rounded bg-orange-400/15 px-1.5 py-0.5 text-[10px] text-[var(--highlight)]"
              >
                {{ d.specialty }}
              </span>
            </span>
            <span class="mono shrink-0 rounded-full bg-[var(--track)] px-2 py-0.5 font-semibold text-[var(--highlight)]">
              ¥{{ d.price }}
            </span>
          </div>
        </div>
      </div>

      <div
        v-if="day.hotel"
        class="rounded-xl border border-purple-400/25 bg-purple-400/5 p-3"
      >
        <div class="mb-2 flex items-center gap-1.5 text-xs font-bold text-[var(--primary)]">
          <BedDouble :size="13" /> 推荐酒店
        </div>
        <div class="flex items-center justify-between gap-2 text-xs">
          <span class="flex min-w-0 items-center gap-1.5">
            <span class="truncate text-[var(--text-1)]">{{ day.hotel.name }}</span>
            <span
              v-if="day.hotel.specialty"
              class="shrink-0 rounded bg-purple-400/15 px-1.5 py-0.5 text-[10px] text-[var(--primary)]"
            >
              {{ day.hotel.specialty }}
            </span>
          </span>
          <span class="mono shrink-0 rounded-full bg-[var(--track)] px-2 py-0.5 font-semibold text-[var(--primary)]">
            ¥{{ day.hotel.price }}
          </span>
        </div>
        <div class="mt-1 text-[10px] text-[var(--text-3)]">已按当日预算匹配</div>
      </div>
    </div>
  </div>
</template>