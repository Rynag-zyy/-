<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { Loader2 } from 'lucide-vue-next'
import { DAY_COLORS, type Attraction, type DayPlan } from '../types'

const AMAP_KEY = '70ad19ef4f01abfc8e8a3a77299bb70e'
const AMAP_SECURITY_CODE = '9e265b19b06f2cd68deb919b406c907f'

const props = defineProps<{
  attractions: Attraction[]
  itinerary: DayPlan[]
  height?: string
  destination?: string
}>()

const emit = defineEmits<{ focus: [day: number] }>()

const mapEl = ref<HTMLDivElement | null>(null)
const loading = ref(true)
const loaded = ref(false)

let map: any = null
let markers: any[] = []
let polylines: any[] = []

function dayOf(name: string): number {
  const idx = props.itinerary.findIndex(
    (d) =>
      d.morning?.activity === name ||
      d.afternoon?.activity === name ||
      d.evening?.activity === name,
  )
  return idx >= 0 ? idx + 1 : 0
}

function colorOf(day: number): string {
  return day > 0 ? DAY_COLORS[(day - 1) % DAY_COLORS.length] : '#64748b'
}

function render() {
  if (!map) return
  clear()
  const AMap = (map as any).constructor
  const byDay = new Map<number, any[]>()

  props.attractions.forEach((a) => {
    if (a.longitude == null || a.latitude == null) return
    const day = dayOf(a.name)
    const color = colorOf(day)
    if (!byDay.has(day)) byDay.set(day, [])

    const marker = new AMap.Marker({
      position: [a.longitude, a.latitude],
      title: a.name,
      zIndex: 10,
      content: `<div class="tripai-marker" style="background:${color}">${day > 0 ? day : '?'}</div>`,
    })

    marker.on('click', () => {
      const info = new AMap.InfoWindow({
        offset: new AMap.Pixel(0, -10),
        content: `<div class="tripai-info"><b>${a.name}</b><span>${a.address || a.description || ''}</span><span>${a.rating ? '⭐ ' + a.rating : ''}</span></div>`,
      })
      info.open(map, marker.getPosition())
      if (day > 0) emit('focus', day)
    })

    map.add(marker)
    markers.push(marker)
    byDay.get(day)!.push([a.longitude, a.latitude])
  })

  // 按天连线
  byDay.forEach((points, day) => {
    if (day === 0 || points.length < 2) return
    const line = new AMap.Polyline({
      path: points,
      strokeColor: colorOf(day),
      strokeWeight: 3,
      strokeOpacity: 0.65,
      lineJoin: 'round',
      showDir: true,
    })
    map.add(line)
    polylines.push(line)
  })

  if (markers.length > 1) map.setFitView(markers, false, [50, 50, 50, 50])
}

function clear() {
  markers.forEach((m) => m.remove())
  polylines.forEach((l) => l.remove())
  markers = []
  polylines = []
}

function geocodeCity(AMap: any, city: string): Promise<[number, number] | null> {
  return new Promise((resolve) => {
    const geocoder = new AMap.Geocoder({ city: '全国' })
    geocoder.getLocation(city, (status: string, result: any) => {
      if (status === 'complete' && result?.geocodes?.length) {
        const loc = result.geocodes[0].location
        resolve([loc.lng, loc.lat])
      } else {
        resolve(null)
      }
    })
  })
}

async function initMap() {
  try {
    const loader = (await import('@amap/amap-jsapi-loader')).default
    const AMap = await loader.load({
      key: AMAP_KEY,
      securityJsCode: AMAP_SECURITY_CODE,
      version: '2.0',
      plugins: ['AMap.Scale', 'AMap.ToolBar', 'AMap.Geocoder'],
    })
    map = new AMap.Map(mapEl.value, {
      zoom: 11,
      center: [104.0657, 30.6595],
      viewMode: '2D',
      mapStyle: 'amap://styles/dark',
    })
    map.addControl(new AMap.Scale())
    // 按目的地城市定位（景点无坐标时也能看到正确城市）
    if (props.destination) {
      const cityLoc = await geocodeCity(AMap, props.destination)
      if (cityLoc) {
        map.setCenter(cityLoc)
        map.setZoom(10)
      }
    }
    render()
    loaded.value = true
    loading.value = false
  } catch (err: any) {
    loading.value = false
    console.error('高德地图加载失败', err)
  }
}

watch(() => [props.attractions, props.itinerary], render, { deep: true })

onMounted(() => {
  if (props.attractions.length) {
    initMap()
  } else {
    loading.value = false
  }
})

onUnmounted(() => {
  if (map) map.destroy()
  map = null
})
</script>

<template>
  <div class="relative overflow-hidden rounded-2xl" :style="{ height }">
    <div ref="mapEl" class="h-full w-full" />

    <!-- 加载态 -->
    <div
      v-if="loading"
      class="absolute inset-0 flex flex-col items-center justify-center gap-2 bg-[var(--bg-a)]/80 backdrop-blur"
    >
      <Loader2 class="animate-spin text-[var(--primary)]" :size="26" />
      <span class="text-xs text-[var(--text-2)]">地图加载中…</span>
    </div>

    <!-- 图例 -->
    <div
      v-if="loaded && itinerary.length"
      class="no-print absolute left-3 top-3 rounded-xl border border-[var(--card-border)] bg-[color-mix(in_srgb,var(--bg-a)_80%,transparent)] px-3 py-2 text-[11px] shadow-lg backdrop-blur-md"
    >
      <div class="mb-1 font-semibold text-[var(--text-1)]">按天分色</div>
      <div class="flex flex-wrap gap-x-2.5 gap-y-1">
        <span
          v-for="(c, i) in DAY_COLORS.slice(0, Math.max(1, itinerary.length))"
          :key="i"
          class="flex items-center gap-1 text-[var(--text-2)]"
        >
          <span class="inline-block h-2 w-2 rounded-full" :style="{ background: c }" />
          Day {{ i + 1 }}
        </span>
      </div>
    </div>

    <div
      v-if="!loading && props.attractions.length === 0"
      class="absolute inset-0 flex items-center justify-center bg-[var(--bg-a)]/60 text-xs text-[var(--text-3)]"
    >
      暂无坐标景点
    </div>
  </div>
</template>

<style>
.tripai-marker {
  width: 26px;
  height: 26px;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 800;
  font-size: 12px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
  cursor: pointer;
}
.tripai-marker::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 0;
}
.tripai-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  padding: 2px;
}
.tripai-info b {
  font-size: 13px;
}
.tripai-info span {
  color: #64748b;
}
</style>