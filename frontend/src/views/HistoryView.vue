<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Search, Trash2, Share2, Copy, Eye, History, CalendarDays, Wallet, MapPin } from 'lucide-vue-next'
import dayjs from 'dayjs'
import NavBar from '../components/NavBar.vue'
import { fetchHistory } from '../api/client'
import { usePlanStore } from '../stores/plan'
import type { HistoryRow, PlanResult } from '../types'
import { toastInfo, toastSuccess } from '../utils/message'

const router = useRouter()
const store = usePlanStore()

const rows = ref<HistoryRow[]>([])
const loading = ref(true)
const keyword = ref('')

const CARD_EMOJIS = ['🏔️', '🏝️', '🏯', '🏙️', '🏞️', '🎡', '🕌', '⛰️']

function emojiOf(dest: string): string {
  let h = 0
  for (const c of dest) h = (h * 31 + c.charCodeAt(0)) % 997
  return CARD_EMOJIS[h % CARD_EMOJIS.length]
}

function parse(row: HistoryRow): PlanResult | null {
  try {
    return JSON.parse(row.plan_json) as PlanResult
  } catch {
    return null
  }
}

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  if (!kw) return rows.value
  return rows.value.filter(
    (r) =>
      r.destination.toLowerCase().includes(kw) ||
      dayjs(r.created_at * 1000).format('YYYY-MM-DD').includes(kw),
  )
})

async function load() {
  loading.value = true
  try {
    rows.value = await fetchHistory(store.sessionId)
  } catch (e: any) {
    toastInfo(e?.message || '加载失败')
  } finally {
    loading.value = false
  }
}

function viewDetail(row: HistoryRow) {
  const plan = parse(row)
  if (!plan) {
    toastInfo('该记录无法解析')
    return
  }
  store.sessionId = row.session_id
  store.setResult(plan)
  router.push('/result')
}

function copyTrip(row: HistoryRow) {
  const plan = parse(row)
  const text = `🧭 TripAI 行程\n目的地：${row.destination} · ${row.days} 天\n预算：¥${row.budget}\n${plan?.itinerary
    .map((d) => `Day${d.day}: ${d.morning?.activity} → ${d.afternoon?.activity} → ${d.evening?.activity}`)
    .join('\n')}`
  navigator.clipboard.writeText(text).then(() => toastSuccess('行程已复制'))
}

async function shareTrip(row: HistoryRow) {
  const text = `🧭 我的 ${row.destination} ${row.days} 天行程（预算 ¥${row.budget}）`
  if (navigator.share) {
    try {
      await navigator.share({ title: 'TripAI 行程', text })
    } catch {
      /* canceled */
    }
  } else {
    await copyTrip(row)
  }
}

onMounted(load)
</script>

<template>
  <div class="min-h-screen">
    <NavBar />

    <main class="mx-auto max-w-7xl px-4 pb-16 pt-24 sm:px-6">
      <div class="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 class="flex items-center gap-2 text-2xl font-black text-[var(--text-1)]">
            <History class="text-[var(--primary)]" :size="24" />
            我的行程
          </h1>
          <p class="mt-1 text-sm text-[var(--text-3)]">共 {{ rows.length }} 条历史规划记录</p>
        </div>

        <div class="relative w-full sm:w-72">
          <Search class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--text-3)]" />
          <input
            v-model="keyword"
            type="text"
            placeholder="搜索目的地 / 日期"
            class="w-full rounded-xl border border-[var(--card-border)] bg-[var(--card)] py-2.5 pl-10 pr-4 text-sm text-[var(--text-1)] outline-none transition placeholder:text-[var(--text-3)] focus:border-[var(--primary)] focus:shadow-[0_0_0_3px_var(--primary-glow)]"
          />
        </div>
      </div>

      <!-- 空态 -->
      <div v-if="!loading && filtered.length === 0" class="glass mx-auto mt-10 max-w-md p-10 text-center">
        <div class="text-4xl">🗂️</div>
        <p class="mt-3 text-sm text-[var(--text-2)]">{{ keyword ? '没有匹配的行程' : '还没有行程记录' }}</p>
        <button
          class="mt-4 rounded-xl bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] px-5 py-2 text-sm font-semibold text-white shadow-lg shadow-[var(--primary-glow)]"
          @click="router.push('/')"
        >
          去规划一个 ✨
        </button>
      </div>

      <!-- 卡片网格 -->
      <div v-else class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="row in filtered"
          :key="row.id"
          class="glass glass-hover group cursor-pointer overflow-hidden"
          @click="viewDetail(row)"
        >
          <!-- 封面 -->
          <div
            class="relative flex h-36 items-center justify-center text-6xl transition-transform duration-500 group-hover:scale-[1.04]"
            :style="{
              background: `linear-gradient(135deg, hsl(${(row.id * 47) % 360} 70% 30%), hsl(${(row.id * 137) % 360} 70% 20%))`,
            }"
          >
            <span class="drop-shadow-lg transition-transform duration-500 group-hover:scale-110 group-hover:rotate-6">
              {{ emojiOf(row.destination) }}
            </span>
            <span class="absolute right-3 top-3 rounded-full bg-black/30 px-2 py-0.5 text-[10px] text-white backdrop-blur">
              {{ dayjs(row.created_at * 1000).format('YYYY-MM-DD') }}
            </span>
            <span
              class="absolute bottom-3 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-full bg-black/40 px-3 py-1 text-sm font-bold text-white backdrop-blur"
            >
              {{ row.destination }}
            </span>
          </div>

          <!-- 信息 -->
          <div class="p-4">
            <div class="flex items-center gap-4 text-xs text-[var(--text-2)]">
              <span class="flex items-center gap-1"><CalendarDays :size="13" /> {{ row.days }} 天</span>
              <span class="flex items-center gap-1"><Wallet :size="13" /> ¥{{ row.budget.toLocaleString() }}</span>
              <span class="flex items-center gap-1"><MapPin :size="13" /> {{ parse(row)?.attractions.length || 0 }} 景点</span>
            </div>

            <!-- 操作 -->
            <div class="no-print mt-4 flex gap-2 border-t border-[var(--card-border)] pt-3 opacity-0 transition-opacity group-hover:opacity-100">
              <button
                class="flex flex-1 items-center justify-center gap-1 rounded-lg bg-[var(--card)] py-1.5 text-xs text-[var(--text-2)] transition hover:text-[var(--primary)]"
                @click.stop="viewDetail(row)"
              >
                <Eye :size="13" /> 查看详情
              </button>
              <button
                class="flex items-center justify-center gap-1 rounded-lg bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-2)] transition hover:text-[var(--accent)]"
                @click.stop="copyTrip(row)"
                title="复制行程"
              >
                <Copy :size="13" />
              </button>
              <button
                class="flex items-center justify-center gap-1 rounded-lg bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-2)] transition hover:text-[var(--primary)]"
                @click.stop="shareTrip(row)"
                title="分享"
              >
                <Share2 :size="13" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>