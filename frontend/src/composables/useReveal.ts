import type { Ref } from 'vue'
import { onMounted, onUnmounted, ref } from 'vue'

/**
 * 滚动到视口渐显动效（IntersectionObserver，60fps，仅 opacity/transform）。
 * 返回 el ref 与 isVisible，配合 .reveal / .is-visible 使用。
 */
export function useReveal<T extends HTMLElement>(options?: { threshold?: number; delay?: number }) {
  const el = ref<T | null>(null) as Ref<T | null>
  const visible = ref(false)
  let observer: IntersectionObserver | null = null

  onMounted(() => {
    observer = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting) {
          visible.value = true
          observer?.disconnect()
        }
      },
      { threshold: options?.threshold ?? 0.12 },
    )
    if (el.value) observer.observe(el.value)
  })

  onUnmounted(() => observer?.disconnect())

  return { el, visible }
}