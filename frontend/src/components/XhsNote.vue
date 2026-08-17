<script setup lang="ts">
import { ref } from 'vue'
import { Sparkles, Copy, Loader2 } from 'lucide-vue-next'
import { NModal, NButton, NSelect } from 'naive-ui'
import type { PlanResult } from '../types'
import { genXhsNote } from '../api/client'
import { toastError, toastSuccess } from '../utils/message'

const props = defineProps<{ plan: PlanResult }>()

const show = ref(false)
const loading = ref(false)
const style = ref('种草攻略')
const note = ref('')

const styles = [
  { label: '🔥 种草攻略', value: '种草攻略' },
  { label: '⚠️ 避坑指南', value: '避坑指南' },
  { label: '👨‍👩‍👧 亲子游记', value: '亲子游记' },
  { label: '💑 情侣旅行', value: '情侣旅行' },
]

async function generate() {
  loading.value = true
  note.value = ''
  try {
    const res = await genXhsNote(props.plan, style.value)
    if (res.success) {
      note.value = res.note
      show.value = true
    } else {
      toastError(res.note || '生成失败')
    }
  } catch (e: any) {
    toastError(e?.message || '生成失败')
  } finally {
    loading.value = false
  }
}

async function copy() {
  await navigator.clipboard.writeText(note.value)
  toastSuccess('笔记已复制，去小红书发布吧 ✨')
}
</script>

<template>
  <div class="no-print">
    <button
      class="flex items-center gap-1.5 rounded-xl border border-[var(--card-border)] bg-[var(--card)] px-3.5 py-2 text-xs font-semibold text-[var(--text-1)] transition hover:border-[var(--primary)] hover:text-[var(--primary)] disabled:opacity-50"
      :disabled="loading"
      @click="generate"
    >
      <Loader2 v-if="loading" :size="14" class="animate-spin" />
      <Sparkles v-else :size="14" class="text-[var(--highlight)]" />
      {{ loading ? '生成中…' : '生成小红书笔记' }}
    </button>

    <n-modal
      v-model:show="show"
      preset="card"
      :title="'小红书笔记 · ' + style"
      style="max-width: 620px"
    >
      <div class="mb-3 flex items-center gap-2">
        <span class="text-xs text-[var(--text-2)]">风格：</span>
        <n-select
          v-model:value="style"
          :options="styles"
          size="small"
          style="width: 160px"
        />
      </div>
      <div class="max-h-[50vh] overflow-y-auto rounded-xl bg-[var(--track)]/60 p-4 text-xs leading-relaxed text-[var(--text-1)]">
        <pre class="whitespace-pre-wrap font-sans">{{ note }}</pre>
      </div>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button size="small" @click="show = false">关闭</n-button>
          <n-button size="small" type="primary" @click="copy">
            <template #icon><Copy :size="13" /></template>
            复制
          </n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>