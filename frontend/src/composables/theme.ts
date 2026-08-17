import { useDark, useToggle } from '@vueuse/core'
import { computed } from 'vue'

export const isDark = useDark({
  selector: 'html',
  attribute: 'data-theme',
  valueDark: 'dark',
  valueLight: 'light',
  storageKey: 'tripai-theme',
})

export const toggleTheme = useToggle(isDark)

export const themeLabel = computed(() => (isDark.value ? '暗色' : '亮色'))