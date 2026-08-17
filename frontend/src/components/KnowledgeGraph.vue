<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import type { KnowledgeGraphData } from '../types'

const props = defineProps<{ graph: KnowledgeGraphData }>()

const el = ref<HTMLElement | null>(null)
let chart: echarts.ECharts | null = null

function render() {
  if (!el.value) return
  if (!chart) chart = echarts.init(el.value)
  const g = props.graph
  if (!g?.nodes?.length) {
    chart.clear()
    return
  }
  chart.setOption({
    tooltip: {
      formatter: (p: any) => {
        const node = p.data
        return `${node.name}${node.value ? `<br/><span style="color:#999">${node.value}</span>` : ''}`
      },
    },
    legend: [
      {
        data: g.categories.map((c) => c.name),
        bottom: 0,
        textStyle: { color: '#8b8fa3' },
        itemWidth: 12,
        itemHeight: 12,
      },
    ],
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: g.nodes.map((n) => ({
          ...n,
          label: { show: true, fontSize: 10, color: '#c9ccdd' },
          itemStyle: n.itemStyle || { color: '#5B8FF9' },
        })),
        links: g.edges.map((e) => ({ source: e.source, target: e.target, label: { show: false } })),
        categories: g.categories.map((c) => ({ name: c.name })),
        roam: true,
        draggable: true,
        force: {
          repulsion: 420,
          edgeLength: [70, 140],
          gravity: 0.08,
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: { width: 2 },
        },
        lineStyle: { color: 'source', curveness: 0.12, opacity: 0.6 },
        edgeSymbol: ['none', 'arrow'],
        edgeSymbolSize: 6,
      },
    ],
  })
}

function resize() {
  chart?.resize()
}

onMounted(() => {
  render()
  window.addEventListener('resize', resize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
  chart = null
})

watch(() => props.graph, render, { deep: true })
</script>

<template>
  <div
    ref="el"
    class="kg-chart"
    style="height: 420px; width: 100%"
  />
</template>