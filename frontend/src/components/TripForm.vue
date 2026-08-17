<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { Search, Sparkles, MapPin, CalendarDays, Wallet, Tags } from 'lucide-vue-next'
import type { PlanRequest } from '../types'
import { toastInfo } from '../utils/message'

const emit = defineEmits<{ submit: [payload: PlanRequest] }>()

const MIN_BUDGET = 0
const MAX_BUDGET = 20000

const form = reactive({
  destination: '',
  days: 3,
  budgetMin: 2000,
  budgetMax: 3000,
  preferences: [] as string[],
})

const interestOptions = ['历史文化', '自然风光', '美食探店', '购物', '休闲度假', '冒险']

const examples = [
  { text: '成都 3天 2000-3000元 美食', value: { destination: '成都', days: 3, budgetMin: 2000, budgetMax: 3000, prefs: ['美食探店', '历史文化'] } },
  { text: '杭州 2天 1500-2500元 自然', value: { destination: '杭州', days: 2, budgetMin: 1500, budgetMax: 2500, prefs: ['自然风光'] } },
  { text: '北京 4天 4000-6000元 人文', value: { destination: '北京', days: 4, budgetMin: 4000, budgetMax: 6000, prefs: ['历史文化'] } },
  { text: '厦门 3天 2000-3500元 海岛', value: { destination: '厦门', days: 3, budgetMin: 2000, budgetMax: 3500, prefs: ['休闲度假', '自然风光'] } },
]

// ---------- 目的地自动补全（本地已搜城市） ----------
const recents = ref<string[]>([])
const suggestions = ref<string[]>([])
const showSuggest = ref(false)
const destInput = ref<HTMLInputElement | null>(null)

onMounted(() => {
  try {
    recents.value = JSON.parse(localStorage.getItem('tripai-recents') || '[]')
  } catch {
    recents.value = []
  }
})

function onDestInput() {
  const kw = form.destination.trim()
  if (!kw) {
    suggestions.value = recents.value.slice(0, 5)
  } else {
    suggestions.value = recents.value.filter((c) => c.includes(kw)).slice(0, 5)
  }
  showSuggest.value = true
}

function pickDest(city: string) {
  form.destination = city
  showSuggest.value = false
}

function onBlur() {
  setTimeout(() => (showSuggest.value = false), 150)
}

function saveRecent() {
  const city = form.destination.trim()
  if (!city) return
  const next = [city, ...recents.value.filter((c) => c !== city)].slice(0, 8)
  recents.value = next
  localStorage.setItem('tripai-recents', JSON.stringify(next))
}

// ---------- 天数 ----------
function changeDays(delta: number) {
  form.days = Math.min(14, Math.max(1, form.days + delta))
}

// ---------- 预算双滑块 ----------
const budgetValue = computed(() => `¥${form.budgetMin.toLocaleString()} — ¥${form.budgetMax.toLocaleString()}`)
const fillStyle = computed(() => {
  const left = ((form.budgetMin - MIN_BUDGET) / (MAX_BUDGET - MIN_BUDGET)) * 100
  const right = 100 - ((form.budgetMax - MIN_BUDGET) / (MAX_BUDGET - MIN_BUDGET)) * 100
  return { left: `${left}%`, right: `${right}%` }
})

function onMinInput(e: Event) {
  const v = Number((e.target as HTMLInputElement).value)
  form.budgetMin = Math.min(v, form.budgetMax - 100)
}
function onMaxInput(e: Event) {
  const v = Number((e.target as HTMLInputElement).value)
  form.budgetMax = Math.max(v, form.budgetMin + 100)
}

function togglePref(tag: string) {
  const i = form.preferences.indexOf(tag)
  if (i >= 0) form.preferences.splice(i, 1)
  else form.preferences.push(tag)
}

// ---------- 提交 ----------
function submit() {
  if (!form.destination.trim()) {
    toastInfo('先告诉我你想去哪儿吧 ✈️')
    destInput.value?.focus()
    return
  }
  if (form.preferences.length === 0) {
    form.preferences = ['自然风光']
  }
  const target = Math.round(((form.budgetMin + form.budgetMax) / 2) / 100) * 100
  saveRecent()
  emit('submit', {
    session_id: localStorage.getItem('tripai-session') || `user_${Date.now() % 100000}`,
    destination: form.destination.trim(),
    days: form.days,
    budget: target,
    preferences: [...form.preferences],
  })
}

function fillExample(ex: (typeof examples)[number]['value']) {
  form.destination = ex.destination
  form.days = ex.days
  form.budgetMin = ex.budgetMin
  form.budgetMax = ex.budgetMax
  form.preferences = [...ex.prefs]
}
</script>

<template>
  <form class="glass relative p-6 sm:p-8" @submit.prevent="submit">
    <div class="pointer-events-none absolute -inset-px rounded-[1.25rem] bg-gradient-to-br from-[var(--primary)]/20 via-transparent to-[var(--accent)]/20 opacity-60" />

    <div class="relative space-y-6">
      <!-- 目的地 -->
      <div class="relative">
        <label class="mb-2 flex items-center gap-1.5 text-sm font-medium text-[var(--text-2)]">
          <MapPin :size="15" /> 目的地
        </label>
        <div class="relative">
          <Search class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--text-3)]" />
          <input
            ref="destInput"
            v-model="form.destination"
            type="text"
            placeholder="输入城市，如 成都、杭州、北京"
            class="w-full rounded-xl border border-[var(--card-border)] bg-[var(--card)] py-3 pl-10 pr-4 text-[15px] text-[var(--text-1)] outline-none transition placeholder:text-[var(--text-3)] focus:border-[var(--primary)] focus:shadow-[0_0_0_3px_var(--primary-glow)]"
            @input="onDestInput"
            @focus="onDestInput"
            @blur="onBlur"
          />
          <ul
            v-if="showSuggest && suggestions.length"
            class="absolute z-30 mt-1 w-full overflow-hidden rounded-xl border border-[var(--card-border)] bg-[color-mix(in_srgb,var(--bg-a)_92%,transparent)] shadow-xl backdrop-blur-xl"
          >
            <li
              v-for="c in suggestions"
              :key="c"
              class="cursor-pointer px-4 py-2.5 text-sm text-[var(--text-2)] transition hover:bg-[var(--card)] hover:text-[var(--text-1)]"
              @mousedown.prevent="pickDest(c)"
            >
              <span class="mr-2 text-[var(--text-3)]">🕘</span>{{ c }}
            </li>
          </ul>
        </div>
      </div>

      <!-- 天数 -->
      <div>
        <label class="mb-2 flex items-center justify-between text-sm font-medium text-[var(--text-2)]">
          <span class="flex items-center gap-1.5"><CalendarDays :size="15" /> 游玩天数</span>
          <span class="mono text-sm font-bold text-[var(--primary)]">{{ form.days }} 天</span>
        </label>
        <div class="flex items-center gap-4">
          <button
            type="button"
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[var(--card-border)] bg-[var(--card)] text-lg text-[var(--text-2)] transition hover:text-[var(--text-1)] active:scale-90"
            @click="changeDays(-1)"
          >
            −
          </button>
          <input
            type="range"
            min="1"
            max="14"
            :value="form.days"
            :style="{ '--days': form.days }"
            class="range-slider flex-1"
            @input="form.days = Number(($event.target as HTMLInputElement).value)"
          />
          <button
            type="button"
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[var(--card-border)] bg-[var(--card)] text-lg text-[var(--text-2)] transition hover:text-[var(--text-1)] active:scale-90"
            @click="changeDays(1)"
          >
            +
          </button>
        </div>
      </div>

      <!-- 预算范围 -->
      <div>
        <label class="mb-2 flex items-center justify-between text-sm font-medium text-[var(--text-2)]">
          <span class="flex items-center gap-1.5"><Wallet :size="15" /> 预算范围</span>
          <span class="mono text-sm font-bold text-[var(--accent)]">{{ budgetValue }}</span>
        </label>
        <div class="dual-slider relative h-7">
          <div class="absolute top-1/2 h-1.5 w-full -translate-y-1/2 rounded-full bg-[var(--track)]" />
          <div
            class="absolute top-1/2 h-1.5 -translate-y-1/2 rounded-full bg-gradient-to-r from-[var(--primary)] to-[var(--accent)]"
            :style="fillStyle"
          />
          <input
            type="range"
            :min="MIN_BUDGET"
            :max="MAX_BUDGET"
            step="100"
            :value="form.budgetMin"
            class="dual-thumb"
            @input="onMinInput"
          />
          <input
            type="range"
            :min="MIN_BUDGET"
            :max="MAX_BUDGET"
            step="100"
            :value="form.budgetMax"
            class="dual-thumb"
            @input="onMaxInput"
          />
        </div>
      </div>

      <!-- 偏好 -->
      <div>
        <label class="mb-2 flex items-center gap-1.5 text-sm font-medium text-[var(--text-2)]">
          <Tags :size="15" /> 兴趣偏好
        </label>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="tag in interestOptions"
            :key="tag"
            type="button"
            class="rounded-full border px-3.5 py-1.5 text-[13px] transition-all active:scale-95"
            :class="
              form.preferences.includes(tag)
                ? 'scale-105 border-transparent bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] font-semibold text-white shadow-lg shadow-[var(--primary-glow)]'
                : 'border-[var(--card-border)] bg-[var(--card)] text-[var(--text-2)] hover:border-[var(--primary)] hover:text-[var(--text-1)]'
            "
            @click="togglePref(tag)"
          >
            {{ tag }}
          </button>
        </div>
      </div>

      <!-- 提交 -->
      <button
        type="submit"
        class="btn-ripple group relative w-full overflow-hidden rounded-xl bg-gradient-to-r from-[var(--primary)] via-[#2563eb] to-[var(--accent)] py-3.5 text-[15px] font-bold text-white shadow-lg shadow-[var(--primary-glow)] transition hover:shadow-xl hover:brightness-110 active:scale-[0.99]"
      >
        <span class="flex items-center justify-center gap-2">
          <Sparkles class="h-4.5 w-4.5 transition-transform group-hover:rotate-12" :size="18" />
          开始规划
        </span>
      </button>

      <!-- 示例 -->
      <div class="pt-1">
        <p class="mb-2 text-xs text-[var(--text-3)]">试试：</p>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="(ex, i) in examples"
            :key="i"
            type="button"
            class="rounded-full border border-[var(--card-border)] px-3 py-1 text-xs text-[var(--text-2)] transition hover:border-[var(--highlight)] hover:text-[var(--highlight)]"
            @click="fillExample(ex.value)"
          >
            {{ ex.text }}
          </button>
        </div>
      </div>
    </div>
  </form>
</template>

<style scoped>
/* 单滑块（天数） */
.range-slider {
  -webkit-appearance: none;
  appearance: none;
  height: 6px;
  border-radius: 99px;
  background: linear-gradient(
    to right,
    var(--primary) 0%,
    var(--primary) calc(((var(--days, 3) - 1) / 13) * 100%),
    var(--track) calc(((var(--days, 3) - 1) / 13) * 100%),
    var(--track) 100%
  );
  outline: none;
}
.range-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #fff;
  border: 3px solid var(--primary);
  box-shadow: 0 2px 8px var(--primary-glow);
  cursor: pointer;
}
.range-slider::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #fff;
  border: 3px solid var(--primary);
  cursor: pointer;
}

/* 双滑块（预算） */
.dual-thumb {
  -webkit-appearance: none;
  appearance: none;
  position: absolute;
  top: 50%;
  left: 0;
  width: 100%;
  height: 7px;
  transform: translateY(-50%);
  background: transparent;
  pointer-events: none;
  outline: none;
}
.dual-thumb::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #fff;
  border: 3px solid var(--primary);
  box-shadow: 0 2px 8px var(--primary-glow);
  cursor: grab;
  pointer-events: auto;
}
.dual-thumb::-webkit-slider-thumb:active {
  cursor: grabbing;
}
.dual-thumb::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #fff;
  border: 3px solid var(--primary);
  cursor: grab;
  pointer-events: auto;
}
</style>