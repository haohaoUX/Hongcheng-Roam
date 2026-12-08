<template>
  <div ref="el" class="amap-stage"></div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from "vue"
import { DISTRICT_BOUNDARIES, DISTRICT_NAMES } from "../utils/districts"
import { state } from "../stores/trip"

const props = defineProps({
  pois: { type: Array, default: () => [] },
  visibleIds: { type: Array, default: () => [] },
  selectedIds: { type: Array, default: () => [] },
  markedIds: { type: Array, default: () => [] },
  favoriteIds: { type: Array, default: () => [] },
  visitedIds: { type: Array, default: () => [] },
  districts: { type: Array, default: () => [] },
  activeId: { type: Number, default: null },
})
const emit = defineEmits(["select", "fallback"])

const AMAP_KEY = import.meta.env.VITE_AMAP_KEY
const AMAP_SECURITY = import.meta.env.VITE_AMAP_SECURITY
const CENTER = [115.8921, 28.6779]
const START_ZOOM = 12
const COLOR = {
  spot: "#0A84FF",
  food: "#FF9500",
  leisure: "#30D158",
  facility: "#8E8E93",
}
const ICON = {
  spot: "M12 3.5 14.4 9l6 .7-4.5 4.1 1.2 5.9L12 16.9l-5.1 2.8 1.2-5.9L3.6 9.7l6-.7L12 3.5Z",
  food: "M7 3v7M5 3v7a2 2 0 004 0V3M7 10v11M17 3c-2 1.5-2.5 4-2.5 7s.5 5 2.5 5v6",
  leisure: "M6 8h12l-1 12H7L6 8ZM9 8V6a3 3 0 016 0v2",
  facility: "M12 8h.01M11 12h1v4h1M12 3a9 9 0 100 18 9 9 0 000-18Z",
}
const TYPE_LABELS = {
  spot: "景点",
  food: "正餐美食",
  leisure: "休闲市集小店",
  facility: "配套服务",
}

const el = ref(null)
let map = null
let scriptTag = null
const markers = new Map()
const districtOverlays = []

function loadAMap() {
  if (window.AMap) return Promise.resolve(window.AMap)
  if (!AMAP_KEY) return Promise.reject(new Error("未配置 VITE_AMAP_KEY"))
  if (AMAP_SECURITY) {
    window._AMapSecurityConfig = { securityJsCode: AMAP_SECURITY }
  }
  return new Promise((resolve, reject) => {
    const s = document.createElement("script")
    s.src = `https://webapi.amap.com/maps?v=2.0&key=${encodeURIComponent(AMAP_KEY)}`
    s.async = true
    s.onload = () => (window.AMap ? resolve(window.AMap) : reject(new Error("高德 JS API 未就绪")))
    s.onerror = () => reject(new Error("高德 JS API 加载失败，请检查网络或 Key 白名单"))
    document.head.appendChild(s)
    scriptTag = s
  })
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]))
}

function pinHTML(poi, count = 1) {
  const color = COLOR[poi.type] || COLOR.spot
  const selected = props.selectedIds.includes(poi.poi_id)
  const marked = props.markedIds.includes(poi.poi_id)
  const visited = props.visitedIds.includes(poi.poi_id)
  const active = props.activeId === poi.poi_id
  const cls = [
    "hc-map-pin",
    selected ? "is-selected" : "",
    marked ? "is-marked" : "",
    visited ? "is-visited" : "",
    active ? "is-active" : "",
    count > 1 ? "is-cluster" : "",
  ].filter(Boolean).join(" ")
  return (
    `<div class="${cls}" style="--hc-pin:${color}">` +
    `<span class="hc-map-pin__dot"><svg viewBox="0 0 24 24"><path d="${ICON[poi.type] || ICON.spot}"/></svg></span>` +
    (count > 1 ? `<span class="hc-map-pin__count">${count}</span>` : "") +
    `<span class="hc-map-pin__tip">` +
    `<span class="hc-map-pin__name">${escapeHtml(poi.name)}</span>` +
    `<span class="hc-map-pin__type">${TYPE_LABELS[poi.type] || "点位"}</span>` +
    `</span>` +
    `</div>`
  )
}

function rebuildMarkers() {
  if (!map) return
  markers.forEach((item) => item.marker.setMap(null))
  markers.clear()
  props.pois.forEach((poi) => {
    const marker = new window.AMap.Marker({
      position: [Number(poi.longitude), Number(poi.latitude)],
      content: pinHTML(poi),
      anchor: "center",
      zIndex: poi.type === "facility" ? 90 : 100,
    })
    marker.on("click", () => {
      if (marker._hcClusterCount > 1) {
        map.setZoomAndCenter(Math.min(map.getZoom() + 1, 16), marker.getPosition())
        return
      }
      emit("select", poi)
    })
    marker.setMap(map)
    markers.set(poi.poi_id, { marker, signature: "", clusterCount: 1 })
  })
  applyDeclutter()
}

function syncStyles(force = false) {
  markers.forEach((item, id) => {
    const poi = props.pois.find((p) => p.poi_id === id)
    if (!poi) return
    const visible = props.visibleIds.includes(id)
    const selected = props.selectedIds.includes(id)
    const marked = props.markedIds.includes(id)
    const visited = props.visitedIds.includes(id)
    const active = props.activeId === id
    const preferred = poi.type === "facility" ? 90 : 100
    item.marker.setzIndex(
      active ? preferred + 30 : selected ? preferred + 20 : marked ? preferred + 10 : preferred
    )
    if (visible) item.marker.show()
    else item.marker.hide()
    const signature = `${selected}|${marked}|${visited}|${active}|${item.clusterCount}`
    if (force || item.signature !== signature) {
      item.marker.setContent(pinHTML(poi, item.clusterCount))
      item.signature = signature
    }
  })
}

function declutterPriority(item, id) {
  if (props.activeId === id) return 0
  if (props.selectedIds.includes(id)) return 1
  if (props.markedIds.includes(id)) return 2
  const poi = props.pois.find((p) => p.poi_id === id)
  return poi?.type === "facility" ? 4 : 3
}

function applyDeclutter() {
  if (!map) return
  const zoom = map.getZoom()
  if (zoom >= 13) {
    markers.forEach((item) => {
      item.clusterCount = 1
      item.marker._hcClusterCount = 1
    })
    syncStyles(true)
    return
  }

  const groups = new Map()
  markers.forEach((item, id) => {
    if (!props.visibleIds.includes(id)) return
    const poi = props.pois.find((p) => p.poi_id === id)
    if (!poi) return
    const pixel = map.lngLatToContainer([
      Number(poi.longitude),
      Number(poi.latitude),
    ])
    if (!pixel) return
    const key = `${Math.floor(pixel.x / 56)}:${Math.floor(pixel.y / 56)}`
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key).push(id)
  })

  markers.forEach((item) => {
    item.clusterCount = 0
    item.marker._hcClusterCount = 0
  })
  groups.forEach((ids) => {
    ids.sort((a, b) => declutterPriority(null, a) - declutterPriority(null, b))
    const repId = ids[0]
    const rep = markers.get(repId)
    if (rep) {
      rep.clusterCount = ids.length
      rep.marker._hcClusterCount = ids.length
    }
  })

  syncStyles(true)
  markers.forEach((item, id) => {
    if (!props.visibleIds.includes(id)) return
    if (item.clusterCount > 0) item.marker.show()
    else item.marker.hide()
  })
}

function applyTheme() {
  if (!map) return
  map.setMapStyle(state.theme === "dark" ? "amap://styles/dark" : "amap://styles/whitesmoke")
}

function resetView() {
  if (!map) return false
  const list = Array.from(markers.values()).map((item) => item.marker)
  if (list.length) {
    map.setFitView(list, false, [80, 80, 80, 80])
    return true
  }
  map.setZoomAndCenter(START_ZOOM, CENTER)
  return true
}

function focusPoi(poi) {
  if (!map || !poi) return false
  map.setZoomAndCenter(
    16,
    [Number(poi.longitude), Number(poi.latitude)]
  )
  return true
}

function clearDistrictOverlays() {
  districtOverlays.forEach((overlay) => overlay.setMap(null))
  districtOverlays.splice(0)
}

function renderDistrictOverlays() {
  clearDistrictOverlays()
  if (!map || !props.districts.length) return
  if (props.districts.length === DISTRICT_NAMES.length) return
  props.districts.forEach((name) => {
    const rings = DISTRICT_BOUNDARIES[name] || []
    rings.forEach((ring) => {
      const polygon = new window.AMap.Polygon({
        path: ring.map(([lng, lat]) => [Number(lng), Number(lat)]),
        strokeColor: "#0A84FF",
        strokeOpacity: 0.85,
        strokeWeight: 2,
        fillColor: "#0A84FF",
        fillOpacity: 0.08,
        bubble: true,
        zIndex: 50,
      })
      polygon.setMap(map)
      districtOverlays.push(polygon)
    })
  })
}

defineExpose({ resetView, focusPoi })

onMounted(async () => {
  try {
    const AMap = await loadAMap()
    map = new AMap.Map(el.value, {
      zoom: START_ZOOM,
      center: CENTER,
      viewMode: "2D",
      resizeEnable: true,
      showLabel: true,
      mapStyle: state.theme === "dark" ? "amap://styles/dark" : "amap://styles/whitesmoke",
    })
    map.on("complete", () => {
      rebuildMarkers()
      renderDistrictOverlays()
    })
    map.on("zoomend", applyDeclutter)
    map.on("moveend", applyDeclutter)
    rebuildMarkers()
    renderDistrictOverlays()
    window.addEventListener("resize", () => map && map.resize())
  } catch (err) {
    emit("fallback", err)
  }
})

watch(() => props.pois, () => rebuildMarkers(), { deep: false })
watch(
  () => [
    props.visibleIds,
    props.selectedIds,
    props.markedIds,
    props.visitedIds,
    props.activeId,
  ],
  () => applyDeclutter(),
  { deep: true }
)
watch(() => props.districts, renderDistrictOverlays, { deep: true })
watch(() => state.theme, applyTheme)

onBeforeUnmount(() => {
  clearDistrictOverlays()
  markers.forEach((item) => item.marker.setMap(null))
  markers.clear()
  if (map) {
    map.destroy()
    map = null
  }
  if (scriptTag) scriptTag.remove()
})
</script>

<style>
.amap-stage {
  position: absolute;
  inset: 0;
  background: var(--map-bg);
}
.hc-map-pin {
  position: relative;
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  cursor: pointer;
}
.hc-map-pin__dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  border: 2.5px solid #fff;
  background: var(--hc-pin, #0a84ff);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25);
  display: grid;
  place-items: center;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.hc-map-pin__dot svg {
  width: 13px;
  height: 13px;
  stroke: #fff;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.hc-map-pin:hover .hc-map-pin__dot,
.hc-map-pin.is-selected .hc-map-pin__dot {
  transform: scale(1.18);
}
.hc-map-pin__tip {
  position: absolute;
  bottom: calc(100% + 4px);
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  font-size: 12px;
  font-weight: 500;
  padding: 5px 10px;
  border-radius: 8px;
  background: var(--glass-bg-strong, #fff);
  border: 1px solid var(--glass-border, rgba(0, 0, 0, 0.08));
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.12);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s var(--ease, ease);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1px;
}
.hc-map-pin__name {
  line-height: 1.25;
}
.hc-map-pin__type {
  font-size: 10px;
  font-weight: 500;
  color: var(--text-2, #6e6e73);
}
.hc-map-pin:hover .hc-map-pin__tip {
  opacity: 1;
}
.hc-map-pin.is-active .hc-map-pin__dot {
  outline: 3px solid rgba(255, 255, 255, 0.95);
  outline-offset: 1px;
  box-shadow: 0 0 0 5px rgba(10, 132, 255, 0.28), 0 2px 8px rgba(0, 0, 0, 0.3);
}
.hc-map-pin.is-visited .hc-map-pin__dot {
  opacity: 0.35;
}
.hc-map-pin__count {
  position: absolute;
  top: -5px;
  right: -6px;
  min-width: 17px;
  height: 17px;
  padding: 0 4px;
  border-radius: 9px;
  background: var(--text, #1d1d1f);
  color: #fff;
  font-size: 10px;
  line-height: 17px;
  text-align: center;
  font-weight: 600;
  border: 2px solid #fff;
  box-sizing: content-box;
}
.hc-map-pin.is-cluster .hc-map-pin__tip {
  display: none;
}
.hc-map-pin.is-marked::after {
  content: "";
  position: absolute;
  inset: -5px;
  border-radius: 50%;
  border: 2px solid var(--accent, #0a84ff);
  animation: hc-pin-pulse 1.6s ease-in-out infinite;
}
@keyframes hc-pin-pulse {
  0%,
  100% {
    opacity: 0.9;
    transform: scale(1);
  }
  50% {
    opacity: 0.3;
    transform: scale(1.12);
  }
}
</style>
