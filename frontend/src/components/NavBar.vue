<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { Moon, Sun, Github, Plane } from 'lucide-vue-next'
import { isDark, toggleTheme } from '../composables/theme'

const route = useRoute()

const links = [
  { to: '/', label: '首页' },
  { to: '/result', label: '我的行程' },
  { to: '/history', label: '历史记录' },
]

const isActive = computed(() => (to: string) => {
  if (to === '/') return route.path === '/'
  return route.path.startsWith(to)
})
</script>

<template>
  <header
    class="fixed inset-x-0 top-0 z-50 border-b border-[var(--card-border)] backdrop-blur-xl"
    style="background: color-mix(in srgb, var(--bg-a) 55%, transparent)"
  >
    <div class="mx-auto flex h-16 max-w-7xl items-center gap-6 px-4 sm:px-6">
      <router-link to="/" class="flex items-center gap-2.5">
        <span
          class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-primary-500 to-emerald-400 shadow-lg shadow-[var(--primary-glow)]"
        >
          <Plane class="h-5 w-5 text-white" />
        </span>
        <span class="text-lg font-black tracking-tight gradient-text">TripAI</span>
      </router-link>

      <nav class="hidden items-center gap-1 md:flex">
        <router-link
          v-for="l in links"
          :key="l.to"
          :to="l.to"
          class="rounded-full px-4 py-1.5 text-sm transition"
          :class="
            isActive(l.to)
              ? 'bg-[var(--card)] font-semibold text-[var(--text-1)]'
              : 'text-[var(--text-2)] hover:bg-[var(--card)] hover:text-[var(--text-1)]'
          "
        >
          {{ l.label }}
        </router-link>
      </nav>

      <div class="ml-auto flex items-center gap-2">
        <a
          href="#"
          class="hidden items-center gap-1.5 rounded-full border border-[var(--card-border)] bg-[var(--card)] px-3 py-1.5 text-xs text-[var(--text-2)] transition hover:bg-[var(--card-hover)] sm:flex"
          @click.prevent
        >
          <Github class="h-3.5 w-3.5" />
          <span class="font-semibold">Star</span>
          <span class="rounded-full bg-[var(--track)] px-1.5 text-[10px]">1.2k</span>
        </a>

        <button
          class="flex h-9 w-9 items-center justify-center rounded-full border border-[var(--card-border)] bg-[var(--card)] text-[var(--text-2)] transition hover:text-[var(--text-1)]"
          :aria-label="isDark ? '切换到亮色' : '切换到暗色'"
          @click="toggleTheme()"
        >
          <Sun v-if="isDark" class="h-4.5 w-4.5" :size="18" />
          <Moon v-else :size="18" />
        </button>
      </div>
    </div>
  </header>
</template>