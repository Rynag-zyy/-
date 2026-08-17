<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { CircleCheck, LoaderCircle, X } from 'lucide-vue-next'
import type { SseEvent } from '../types'

const props = defineProps<{ events: SseEvent[]; running: boolean }>()
const emit = defineEmits<{ cancel: [] }>()

const STEPS = [
  { label: '理解需求', icon: '🧠' },
  { label: '搜索资源', icon: '🔍' },
  { label: '规划行程', icon: '🗺️' },
  { label: '生成报告', icon: '📋' },
]

const FUN_COPY = [
  '🌍 正在定位目的地...',
  '🏛️ 搜索当地必去景点...',
  '🌤️ 查询最佳旅行天气...',
  '📐 计算景点间距离，优化游览顺序...',
  '🍜 顺路推荐地道美食与酒店...',
  '💸 核对行程预算...',
  '📋 生成专属行程单...',
]

const progress = computed(() =>
  props.events.length ? Math.max(0, props.events[props.events.length - 1].progress) : 0,
)
const activeStep = computed(() => {
  const p = progress.value
  if (p >= 80) return 3
  if (p >= 50) return 2
  if (p >= 20) return 1
  return 0
})
const finished = computed(() => props.running === false && progress.value >= 100)

const lastStep = computed(() => props.events[props.events.length - 1]?.step || '')
const useLastStep = ref(false)

// 每 2 秒切换趣味文案（当没有新事件时）
let timer = 0
const funIndex = ref(0)
const displayCopy = computed(() => FUN_COPY[funIndex.value % FUN_COPY.length])

watch(
  () => props.events.length,
  (n) => {
    if (n > 0) useLastStep.value = true
  },
)

onMounted(() => {
  timer = window.setInterval(() => {
    funIndex.value++
    if (!useLastStep.value) useLastStep.value = false
  }, 2000)
})
onUnmounted(() => window.clearInterval(timer))

const primaryText = computed(() => {
  if (lastStep.value && useLastStep.value) return lastStep.value
  return displayCopy.value
})
</script>

<template>
  <div class="glass print-card p-6">
    <div class="mb-5 flex items-center justify-between">
      <h3 class="flex items-center gap-2 text-sm font-bold text-[var(--text-1)]">
        <LoaderCircle
          v-if="running"
          class="animate-spin text-[var(--primary)]"
          :size="16"
        />
        多智能体协作中
      </h3>
      <span class="mono text-lg font-black text-[var(--primary)]">{{ progress }}%</span>
    </div>

    <!-- 4 步骤节点 -->
    <div class="relative mb-6 flex items-center">
      <div class="absolute left-0 right-0 top-4 h-0.5 bg-[var(--track)]">
        <div
          class="h-full bg-gradient-to-r from-[var(--primary)] to-[var(--accent)] transition-all duration-500"
          :style="{ width: `${(activeStep / (STEPS.length - 1)) * 100}%` }"
        />
      </div>
      <div
        v-for="(s, i) in STEPS"
        :key="s.label"
        class="relative z-10 flex flex-1 flex-col items-center gap-1.5"
      >
        <div
          class="flex h-8 w-8 items-center justify-center rounded-full border text-sm transition-all duration-300"
          :class="
            i < activeStep
              ? 'border-[var(--accent)] bg-[var(--accent)] text-white'
              : i === activeStep
                ? 'breathing border-[var(--primary)] bg-[var(--primary)] text-white'
                : 'border-[var(--card-border)] bg-[var(--card)] text-[var(--text-3)]'
          "
        >
          <CircleCheck v-if="i < activeStep" :size="15" />
          <span v-else>{{ s.icon }}</span>
        </div>
        <span
          class="text-[11px] transition"
          :class="i <= activeStep ? 'font-semibold text-[var(--text-1)]' : 'text-[var(--text-3)]'"
        >
          {{ s.label }}
        </span>
      </div>
    </div>

    <!-- 动态文案 -->
    <div class="min-h-[22px] text-sm text-[var(--text-2)] transition-all">
      <span :key="primaryText" class="inline-block animate-[char-in_0.4s_ease]">
        {{ primaryText }}
      </span>
    </div>

    <!-- 操作 -->
    <div class="mt-4 flex items-center justify-between text-xs">
      <span class="text-[var(--text-3)]">共 {{ events.length }} 条进度事件</span>
      <button
        v-if="running"
        class="flex items-center gap-1 rounded-full border border-[var(--card-border)] px-3 py-1 text-[var(--text-2)] transition hover:border-red-400 hover:text-red-400"
        @click="emit('cancel')"
      >
        <X :size="13" /> 取消
      </button>
      <span v-if="finished" class="flex items-center gap-1 font-semibold text-[var(--accent)]">
        <CircleCheck :size="14" /> 行程规划完成！
      </span>
    </div>
  </div>
</template>