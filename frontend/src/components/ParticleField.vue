<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { isDark } from '../composables/theme'

/**
 * 全屏动态粒子背景（Canvas，requestAnimationFrame，60fps）。
 * 粒子缓慢漂浮 + 近距连线，鼠标靠近产生轻微斥力。
 */
const canvasEl = ref<HTMLCanvasElement | null>(null)
let ctx: CanvasRenderingContext2D | null = null
let raf = 0
let particles: Array<{ x: number; y: number; vx: number; vy: number; r: number }> = []
let width = 0
let height = 0
let mouse = { x: -9999, y: -9999 }

function resize() {
  const el = canvasEl.value
  if (!el) return
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  width = el.clientWidth
  height = el.clientHeight
  el.width = width * dpr
  el.height = height * dpr
  ctx?.setTransform(dpr, 0, 0, dpr, 0, 0)
  const count = Math.min(90, Math.floor((width * height) / 16000))
  particles = Array.from({ length: count }, () => ({
    x: Math.random() * width,
    y: Math.random() * height,
    vx: (Math.random() - 0.5) * 0.45,
    vy: (Math.random() - 0.5) * 0.45,
    r: Math.random() * 1.8 + 0.6,
  }))
}

function step() {
  ctx?.clearRect(0, 0, width, height)
  const cssColor = getComputedStyle(document.documentElement).getPropertyValue('--particle').trim()

  particles.forEach((p) => {
    // 鼠标斥力
    const dx = p.x - mouse.x
    const dy = p.y - mouse.y
    const dist = Math.hypot(dx, dy)
    if (dist < 120 && dist > 0.1) {
      p.vx += (dx / dist) * 0.015
      p.vy += (dy / dist) * 0.015
    }
    p.x += p.vx
    p.y += p.vy
    // 边界回弹
    if (p.x < 0 || p.x > width) p.vx *= -1
    if (p.y < 0 || p.y > height) p.vy *= -1
    // 限速
    const sp = Math.hypot(p.vx, p.vy)
    if (sp > 0.6) {
      p.vx = (p.vx / sp) * 0.6
      p.vy = (p.vy / sp) * 0.6
    }

    ctx!.beginPath()
    ctx!.arc(p.x, p.y, p.r, 0, Math.PI * 2)
    ctx!.fillStyle = cssColor || 'rgba(96,165,250,0.55)'
    ctx!.fill()
  })

  // 连线
  const linkDist = 110
  ctx!.strokeStyle = cssColor || 'rgba(96,165,250,0.55)'
  ctx!.lineWidth = 0.5
  for (let i = 0; i < particles.length; i++) {
    for (let j = i + 1; j < particles.length; j++) {
      const a = particles[i]
      const b = particles[j]
      const d = Math.hypot(a.x - b.x, a.y - b.y)
      if (d < linkDist) {
        ctx!.globalAlpha = 1 - d / linkDist
        ctx!.beginPath()
        ctx!.moveTo(a.x, a.y)
        ctx!.lineTo(b.x, b.y)
        ctx!.stroke()
        ctx!.globalAlpha = 1
      }
    }
  }
  raf = requestAnimationFrame(step)
}

function onMouse(e: MouseEvent) {
  mouse.x = e.clientX
  mouse.y = e.clientY
}

onMounted(() => {
  ctx = canvasEl.value?.getContext('2d') ?? null
  resize()
  window.addEventListener('resize', resize)
  window.addEventListener('mousemove', onMouse)
  raf = requestAnimationFrame(step)
})

onUnmounted(() => {
  cancelAnimationFrame(raf)
  window.removeEventListener('resize', resize)
  window.removeEventListener('mousemove', onMouse)
})
</script>

<template>
  <canvas ref="canvasEl" class="pointer-events-none absolute inset-0 h-full w-full" />
</template>