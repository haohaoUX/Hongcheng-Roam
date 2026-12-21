<template>
  <div class="route-map">
    <div ref="el" class="route-map__canvas" :class="{ ready }"></div>

    <div v-if="loading" class="route-map__state">正在加载真实地图…</div>

    <div v-else-if="error" class="route-map__fallback">
      <svg viewBox="0 0 100 44" preserveAspectRatio="none" aria-hidden="true">
        <polyline
          v-if="fallbackPoints.length > 1"
          :points="fallbackPolyline"
          fill="none"
          :stroke="lineColor"
          stroke-width="0.8"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <g v-for="(pt, i) in fallbackPoints" :key="i">
          <circle :cx="pt.x" :cy="pt.y" r="2.4" :fill="pt.color" stroke="#fff" stroke-width="0.6" />
          <text :x="pt.x" :y="pt.y + 0.1" class="rm-fallback-num" dominant-baseline="central">{{ i + 1 }}</text>
        </g>
      </svg>
      <span class="route-map__state">真实地图暂不可用，已显示路线示意</span>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch, nextTick } from "vue"
import { loadAMap } from "../utils/amap"
import { state } from "../stores/trip"

const props = defineProps({
  items: { type: Array, default: () => [] },
  travelMode: { type: String, default: "driving" },
})

const el = ref(null)
const ready = ref(false)
const loading = ref(true)
const error = ref("")
let map = null
let overlays = []
let resizeObserver = null
let renderTimer = null
let disposed = false

const TYPE_COLOR = {
  spot: "#0A84FF",
  food: "#FF9500",
  leisure: "#30D158",
  facility: "#8E8E93",
}
const MODE_COLOR = {
  driving: "#0A84FF",
  walking: "#34C759",
  transit: "#FF9500",
}
const AMAP_KEY = import.meta.env.VITE_AMAP_KEY
const CENTER = [115.8921, 28.6779]

const lineColor = computed(() => MODE_COLOR[props.travelMode] || MODE_COLOR.driving)

const fallbackPoints = computed(() => {
  const items = props.items || []
  if (!items.length) return []
  const lngs = items.map((it) => Number(it.longitude))
  const lats = items.map((it) => Number(it.latitude))
  const minLng = Math.min(...lngs)
  const maxLng = Math.max(...lngs)
  const minLat = Math.min(...lats)
  const maxLat = Math.max(...lats)
  const spanLng = Math.max(maxLng - minLng, 0.004)
  const spanLat = Math.max(maxLat - minLat, 0.004)
  return items.map((it, i) => ({
    x: 10 + ((Number(it.longitude) - minLng) / spanLng) * 80,
    y: 34 - ((Number(it.latitude) - minLat) / spanLat) * 26,
    color: TYPE_COLOR[it.poi_type] || TYPE_COLOR.spot,
    index: i + 1,
  }))
})

const fallbackPolyline = computed(() =>
  fallbackPoints.value.map((p) => `${p.x},${p.y}`).join(" ")
)

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]))
}

function markerHTML(item, index) {
  const color = TYPE_COLOR[item.poi_type] || TYPE_COLOR.spot
  return (
    `<div class="rm-marker" style="--rm-color:${color}">` +
    `<span class="rm-marker__num">${index + 1}</span>` +
    `<span class="rm-marker__name">${escapeHtml(item.name)}</span>` +
    `</div>`
  )
}

function clearOverlays() {
  overlays.forEach((overlay) => overlay.setMap(null))
  overlays = []
}

function renderRoute() {
  if (!map || disposed) return
  clearOverlays()
  const items = props.items || []
  if (!items.length) return

  const path = items.map((it) => [Number(it.longitude), Number(it.latitude)])
  if (path.length > 1) {
    const casing = new window.AMap.Polyline({
      path,
      strokeColor: state.theme === "dark" ? "#1c1c1e" : "#ffffff",
      strokeOpacity: 0.9,
      strokeWeight: 8,
      lineJoin: "round",
      lineCap: "round",
      zIndex: 78,
    })
    casing.setMap(map)
    overlays.push(casing)

    const line = new window.AMap.Polyline({
      path,
      strokeColor: lineColor.value,
      strokeOpacity: 0.95,
      strokeWeight: 5,
      lineJoin: "round",
      lineCap: "round",
      zIndex: 80,
      showDir: true,
    })
    line.setMap(map)
    overlays.push(line)
  }

  items.forEach((item, index) => {
    const marker = new window.AMap.Marker({
      position: [Number(item.longitude), Number(item.latitude)],
      content: markerHTML(item, index),
      anchor: "center",
      zIndex: 90 + index,
    })
    marker.setMap(map)
    overlays.push(marker)
  })

  if (path.length === 1) {
    map.setZoomAndCenter(15, path[0])
  } else {
    map.setFitView(overlays, true, [34, 34, 34, 34], 15)
  }
}

function scheduleRender(delay = 40) {
  clearTimeout(renderTimer)
  renderTimer = setTimeout(() => {
    if (disposed || !map) return
    map.resize()
    renderRoute()
  }, delay)
}

onMounted(async () => {
  if (!AMAP_KEY) {
    loading.value = false
    error.value = "未配置高德地图 Key"
    return
  }
  try {
    const AMap = await loadAMap()
    if (disposed || !el.value) return
    map = new AMap.Map(el.value, {
      zoom: 12,
      center: CENTER,
      viewMode: "2D",
      resizeEnable: true,
      showLabel: true,
      dragEnable: true,
      scrollWheel: false,
      doubleClickZoom: false,
      mapStyle: state.theme === "dark" ? "amap://styles/dark" : "amap://styles/whitesmoke",
    })
    ready.value = true
    loading.value = false
    await nextTick()
    scheduleRender(60)
    if (typeof ResizeObserver !== "undefined") {
      resizeObserver = new ResizeObserver(() => scheduleRender(30))
      resizeObserver.observe(el.value)
    }
  } catch (err) {
    loading.value = false
    error.value = err?.message || "高德地图加载失败"
  }
})

watch(
  () => [props.items, props.travelMode],
  () => scheduleRender(20),
  { deep: true }
)

watch(
  () => state.theme,
  (theme) => {
    if (!map) return
    map.setMapStyle(theme === "dark" ? "amap://styles/dark" : "amap://styles/whitesmoke")
    scheduleRender(20)
  }
)

onBeforeUnmount(() => {
  disposed = true
  clearTimeout(renderTimer)
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  clearOverlays()
  if (map) {
    map.destroy()
    map = null
  }
})
</script>

<style>
.route-map {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: var(--map-bg);
}
.route-map__canvas {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.35s var(--ease);
}
.route-map__canvas.ready {
  opacity: 1;
}
.route-map__state {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  font-size: 11.5px;
  color: var(--text-3);
  background: var(--glass-bg-strong);
  border: 1px solid var(--glass-border);
  padding: 5px 10px;
  border-radius: 9px;
  white-space: nowrap;
  z-index: 2;
}
.route-map__fallback {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  background: var(--map-bg);
}
.route-map__fallback svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
.route-map__fallback .route-map__state {
  top: auto;
  bottom: 8px;
  transform: translateX(-50%);
  font-size: 10px;
  padding: 3px 8px;
}
.rm-fallback-num {
  font-size: 2.7px;
  font-weight: 700;
  fill: #fff;
  text-anchor: middle;
}
.rm-marker {
  position: relative;
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  cursor: pointer;
}
.rm-marker__num {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--rm-color, #0a84ff);
  border: 2px solid #fff;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.28);
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  display: grid;
  place-items: center;
  line-height: 1;
}
.rm-marker__name {
  position: absolute;
  bottom: calc(100% + 4px);
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  font-size: 11px;
  font-weight: 500;
  color: var(--text, #1d1d1f);
  background: var(--glass-bg-strong, #fff);
  border: 1px solid var(--glass-border, rgba(0, 0, 0, 0.08));
  border-radius: 7px;
  padding: 3px 7px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.14);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s var(--ease);
}
.rm-marker:hover .rm-marker__name {
  opacity: 1;
}
</style>