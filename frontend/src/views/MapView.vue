<template>
  <section class="view active">
    <MapStage
      ref="mapStage"
      :pois="pois"
      :visible-ids="visibleIds"
      :selected-ids="state.selectedIds"
      :marked-ids="state.markedIds"
      :favorite-ids="state.favoriteIds"
      :visited-ids="state.visitedIds"
      :districts="districts"
      :active-id="activeId"
      :show-metro="metroOn"
      @select="onSelectPoi"
    />

    <SearchBar
      @search="onSearch"
      @submit="onSearchSubmit"
      @clear="keyword = ''"
    />

    <button class="fab theme-btn" title="切换深浅色" @click="toggleTheme">
      <svg viewBox="0 0 24 24">
        <path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8Z" />
      </svg>
    </button>

    <button
      class="fab metro-btn"
      :class="{ 'is-on': metroOn }"
      :aria-pressed="metroOn"
      :title="metroOn ? '隐藏地铁线路' : '显示地铁线路'"
      @click="toggleMetro"
    >
      <svg viewBox="0 0 24 24">
        <rect x="5" y="3" width="14" height="15" rx="4" />
        <path d="M5 11h14M9 21l1-3M15 21l-1-3M9 14.5h.01M15 14.5h.01" />
      </svg>
    </button>

    <div
      v-if="narrow && drawerOpen"
      class="drawer-mask"
      @click="drawerOpen = false"
    />

    <MapSidebar
      :filter-open="filterOpen"
      :mark-active="markMode"
      :types="types"
      :districts="districts"
      :selected-pois="selectedPois"
      :total-count="state.selectedIds.length"
      :narrow="narrow"
      :drawer-open="drawerOpen"
      :favorite-only="favoriteOnly"
      :hide-visited="hideVisited"
      :favorite-count="state.favoriteIds.length"
      :notes="state.notes"
      :tags="state.tags"
      @toggle-filter="onToggleFilter"
      @toggle-mark="onToggleMark"
      @toggle-drawer="drawerOpen = !drawerOpen"
      @toggle-type="toggleIn(types, $event)"
      @toggle-district="toggleIn(districts, $event)"
      @toggle-all-types="onToggleAllTypes"
      @toggle-all-districts="onToggleAllDistricts"
      @toggle-favorite-only="favoriteOnly = !favoriteOnly"
      @toggle-hide-visited="hideVisited = !hideVisited"
      @add-favorites="onAddFavorites"
      @remove="onRemove"
      @clear="onClear"
      @locate="openDetail"
      @move-selected="onMoveSelected"
      @note="onNote"
      @remove-tag-group="onRemoveTagGroup"
    />

    <button
      class="fab reset-btn"
      :class="{ 'fab-hide': currentPoi }"
      title="复位视角"
      @click="onReset"
    >
      <svg viewBox="0 0 24 24">
        <path d="M3 12a9 9 0 1 0 3-6.7L3 8" />
        <path d="M3 3v5h5" />
      </svg>
    </button>

    <DetailCard
      :poi="currentPoi"
      :selected="isSelected"
      :marked="isMarked"
      :favorite="isFavorite"
      :visited="isVisited"
      :note="currentPoi ? state.notes[currentPoi.poi_id] || '' : ''"
      :tags="currentPoi ? state.tags[currentPoi.poi_id] || [] : []"
      @close="currentPoi = null"
      @add="onAdd"
      @nearby="onNearby"
      @mark="onMark"
      @favorite="onFavorite"
      @visited="onVisited"
      @note="onNote"
      @add-tag="onAddTag"
      @remove-tag="onRemoveTag"
    />

    <NearbyPanel
      v-if="nearbyOpen"
      :origin="nearbyOrigin"
      :items="nearbyItems"
      :type="nearbyType"
      :loading="nearbyLoading"
      @close="nearbyOpen = false"
      @change-type="loadNearby"
      @select="onNearbySelect"
    />

    <div v-if="loading" class="map-state">
      <span class="map-state__spinner" />
      正在加载南昌点位…
    </div>
    <div v-else-if="loadError" class="map-state map-state--error">
      <strong>点位加载失败</strong>
      <span>{{ loadError }}</span>
      <button @click="loadPois">重新加载</button>
    </div>
    <div v-else-if="!pois.length" class="map-state">
      暂无可展示的点位，请检查后端服务是否已启动。
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue"
import MapStage from "../components/MapStage.vue"
import SearchBar from "../components/SearchBar.vue"
import MapSidebar from "../components/MapSidebar.vue"
import DetailCard from "../components/DetailCard.vue"
import NearbyPanel from "../components/NearbyPanel.vue"
import { fetchNearby, fetchPois } from "../api/poi"
import { DISTRICT_NAMES, POI_TYPE_VALUES } from "../utils/filterOptions"
import {
  addSelected,
  addTag,
  clearSelected,
  moveSelected,
  removeSelected,
  removeTag,
  setNote,
  showToast,
  state,
  toggleFavorite,
  toggleMarked,
  toggleTheme,
  toggleVisited,
} from "../stores/trip"

const pois = ref([])
const mapStage = ref(null)
const types = ref(state.filters.types)
const districts = ref(state.filters.districts)
const keyword = ref("")
const filterOpen = ref(false)
const markMode = ref(false)
const metroOn = ref(true)
const favoriteOnly = ref(state.filters.favoriteOnly)
const hideVisited = ref(state.filters.hideVisited)
const currentPoi = ref(null)
const narrow = ref(false)
const drawerOpen = ref(false)
const nearbyOpen = ref(false)
const nearbyOrigin = ref(null)
const nearbyItems = ref([])
const nearbyType = ref("")
const nearbyLoading = ref(false)
const loading = ref(true)
const loadError = ref("")
let narrowQuery = null

const activeId = computed(() => currentPoi.value?.poi_id || null)

watch(
  [types, districts, favoriteOnly, hideVisited],
  () => {
    state.filters.types = [...types.value]
    state.filters.districts = [...districts.value]
    state.filters.favoriteOnly = favoriteOnly.value
    state.filters.hideVisited = hideVisited.value
  },
  { deep: true }
)

// 选中行政区后自动把视角移到该区范围内（新扩充的南昌县、进贤县、安义县离主城区较远）
watch(
  districts,
  async () => {
    await nextTick()
    if (districts.value.length) mapStage.value?.fitVisible()
  },
  { deep: true }
)

function syncNarrow(event) {
  narrow.value = event.matches
  if (!event.matches) drawerOpen.value = false
}

async function loadPois() {
  loading.value = true
  loadError.value = ""
  try {
    const res = await fetchPois({ page_size: 200 })
    pois.value = res.data.items
  } catch (e) {
    pois.value = []
    loadError.value = e.message || "无法连接后端服务"
    showToast(loadError.value)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  narrowQuery = window.matchMedia("(max-width: 640px)")
  syncNarrow(narrowQuery)
  narrowQuery.addEventListener("change", syncNarrow)
  await loadPois()
})

onBeforeUnmount(() => {
  narrowQuery?.removeEventListener("change", syncNarrow)
})

function baseVisible(poi) {
  if (markMode.value) return state.selectedIds.includes(poi.poi_id)
  if (favoriteOnly.value && !state.favoriteIds.includes(poi.poi_id))
    return false
  if (hideVisited.value && state.visitedIds.includes(poi.poi_id))
    return false
  if (!types.value.includes(poi.type)) return false
  if (!districts.value.includes(poi.district)) return false
  return true
}

const visibleIds = computed(() => {
  if (markMode.value) {
    return pois.value
      .filter((p) => state.selectedIds.includes(p.poi_id))
      .map((p) => p.poi_id)
  }
  return pois.value
    .filter((p) => {
      if (!baseVisible(p)) return false
      if (keyword.value && !p.name.includes(keyword.value)) return false
      return true
    })
    .map((p) => p.poi_id)
})

const selectedPois = computed(() =>
  state.selectedIds
    .map((id) => pois.value.find((p) => p.poi_id === id))
    .filter(Boolean)
)

const isSelected = computed(() =>
  currentPoi.value
    ? state.selectedIds.includes(currentPoi.value.poi_id)
    : false
)

const isMarked = computed(() =>
  currentPoi.value
    ? state.markedIds.includes(currentPoi.value.poi_id)
    : false
)

const isFavorite = computed(() =>
  currentPoi.value
    ? state.favoriteIds.includes(currentPoi.value.poi_id)
    : false
)

const isVisited = computed(() =>
  currentPoi.value
    ? state.visitedIds.includes(currentPoi.value.poi_id)
    : false
)

function onFavorite(poi) {
  toggleFavorite(poi.poi_id)
  const on = state.favoriteIds.includes(poi.poi_id)
  showToast(on ? `已收藏「${poi.name}」` : `已取消收藏「${poi.name}」`)
}

function onVisited(poi) {
  toggleVisited(poi.poi_id)
  const on = state.visitedIds.includes(poi.poi_id)
  showToast(on ? `已打卡「${poi.name}」` : `已取消打卡「${poi.name}」`)
}

function onAddFavorites() {
  let added = 0
  state.favoriteIds.forEach((id) => {
    const poi = pois.value.find((p) => p.poi_id === id)
    if (!poi || poi.type === "facility") return
    if (addSelected(id)) added += 1
  })
  showToast(
    added
      ? `已加入 ${added} 个收藏点位`
      : "收藏点位均已在清单中或不可加入"
  )
}

function onMark(poi) {
  toggleMarked(poi.poi_id)
  const on = state.markedIds.includes(poi.poi_id)
  showToast(on ? `已标记「${poi.name}」` : `已取消标记「${poi.name}」`)
}

function toggleIn(list, value) {
  const arr = Array.isArray(list) ? list : list.value
  const i = arr.indexOf(value)
  if (i >= 0) arr.splice(i, 1)
  else arr.push(value)
}

function onToggleAllTypes() {
  const allSelected = POI_TYPE_VALUES.every((t) => types.value.includes(t))
  types.value = allSelected ? [] : [...POI_TYPE_VALUES]
  showToast(allSelected ? "已取消全部点位类型" : "已全选点位类型")
}

function onToggleAllDistricts() {
  const allSelected = DISTRICT_NAMES.every((d) => districts.value.includes(d))
  districts.value = allSelected ? [] : [...DISTRICT_NAMES]
  showToast(allSelected ? "已取消全部行政区" : "已全选行政区")
}

function toggleMarkMode() {
  markMode.value = !markMode.value
  if (markMode.value) {
    showToast(
      state.selectedIds.length
        ? `标记模式：仅显示待选清单内 ${state.selectedIds.length} 个点位`
        : "待选清单为空，标记模式下暂无点位可显示"
    )
  } else {
    showToast("已退出标记模式")
  }
}

function onToggleFilter() {
  filterOpen.value = !filterOpen.value
  if (narrow.value) drawerOpen.value = true
}

function onToggleMark() {
  toggleMarkMode()
  if (narrow.value) drawerOpen.value = true
}

function toggleMetro() {
  metroOn.value = !metroOn.value
  showToast(metroOn.value ? "已显示地铁线路" : "已隐藏地铁线路")
}

function onSearch(kw) {
  keyword.value = kw
}

function onSearchSubmit(kw) {
  const q = kw.trim()
  keyword.value = q
  if (!q) {
    showToast("已清除搜索")
    return
  }
  const matches = pois.value.filter((p) => p.name.includes(q))
  if (!matches.length) {
    currentPoi.value = null
    showToast(`未找到名称包含「${q}」的点位`)
    return
  }
  const visible = matches.find((p) => baseVisible(p))
  if (!visible) {
    currentPoi.value = null
    showToast(`找到「${matches[0].name}」，但它被当前筛选或标记模式隐藏`)
    return
  }
  currentPoi.value = visible
  nearbyOpen.value = false
  mapStage.value?.focusPoi(visible)
  showToast(
    matches.length > 1
      ? `找到 ${matches.length} 个匹配，已定位「${visible.name}」`
      : `已定位「${visible.name}」`
  )
}

function onSelectPoi(poi) {
  currentPoi.value = poi
  nearbyOpen.value = false
}

function openDetail(poi) {
  currentPoi.value = poi
  nearbyOpen.value = false
  mapStage.value?.focusPoi(poi)
}

function onAdd(poi) {
  addSelected(poi.poi_id)
  const n = state.selectedIds.length
  if (n >= 15 && n % 5 === 0) {
    showToast(`已选择 ${n} 个点位，数量较多，可能影响单日游览体验`)
  } else {
    showToast(`已添加「${poi.name}」`)
  }
}

function onRemove(id) {
  removeSelected(id)
  if (currentPoi.value?.poi_id === id) currentPoi.value = null
}

function onMoveSelected({ from, to }) {
  if (moveSelected(from, to)) showToast("待选清单顺序已更新")
}

function onNote(id, value) {
  setNote(id, value)
}

function onAddTag(id, tag) {
  if (addTag(id, tag)) showToast(`已添加标签「${tag}」`)
  else showToast("标签为空或已存在")
}

function onRemoveTag(id, tag) {
  removeTag(id, tag)
}

function onRemoveTagGroup(tag) {
  const ids = state.selectedIds.filter((id) =>
    (state.tags[id] || []).includes(tag)
  )
  if (!ids.length) return
  if (!window.confirm(`从待选清单移除 ${ids.length} 个「${tag}」标签点位？`))
    return
  ids.forEach((id) => removeSelected(id))
  if (ids.includes(currentPoi.value?.poi_id)) currentPoi.value = null
  showToast(`已批量移除 ${ids.length} 个「${tag}」点位`)
}

function onClear() {
  if (!state.selectedIds.length) {
    showToast("清单已经是空的")
    return
  }
  clearSelected()
  showToast("已清空全部待选点位")
}

async function loadNearby(type = "") {
  if (!nearbyOrigin.value) return
  nearbyType.value = type
  nearbyLoading.value = true
  try {
    const res = await fetchNearby(nearbyOrigin.value.poi_id, 1000, type)
    nearbyItems.value = res.data
  } catch (e) {
    nearbyItems.value = []
    showToast(e.message)
  } finally {
    nearbyLoading.value = false
  }
}

async function onNearby(poi) {
  nearbyOrigin.value = poi
  nearbyOpen.value = true
  await loadNearby("")
}

function onNearbySelect(poiId) {
  const poi = pois.value.find((p) => p.poi_id === poiId)
  if (!poi) {
    showToast("该周边点位缺少详情数据")
    return
  }
  nearbyOpen.value = false
  openDetail(poi)
}

function onReset() {
  mapStage.value?.resetView()
  showToast("视角已复位至默认城区视角")
}
</script>

<style scoped>
.fab {
  position: absolute;
  z-index: 25;
  width: 44px;
  height: 44px;
  border-radius: var(--r-m);
  display: grid;
  place-items: center;
  background: var(--glass-bg-strong);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-s);
}
.fab svg {
  width: 19px;
  height: 19px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 1.9;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.theme-btn {
  right: 18px;
  top: 16px;
}
.metro-btn {
  right: 18px;
  top: 68px;
  opacity: 0.72;
  transition: opacity 0.2s var(--ease), background 0.2s var(--ease),
    transform 0.15s var(--ease);
}
.metro-btn.is-on {
  opacity: 1;
  background: var(--accent);
  border-color: transparent;
  box-shadow: 0 6px 16px rgba(10, 132, 255, 0.32);
}
.metro-btn.is-on svg {
  stroke: #fff;
}
.reset-btn {
  right: 18px;
  bottom: 108px;
}
.fab:active {
  transform: scale(0.94);
}
.drawer-mask {
  position: absolute;
  inset: 0;
  z-index: 19;
  background: rgba(0, 0, 0, 0.22);
}
.map-state {
  position: absolute;
  left: 50%;
  top: 50%;
  z-index: 18;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px 20px;
  border-radius: var(--r-m);
  background: var(--glass-bg-strong);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-s);
  color: var(--text-2);
  font-size: 13px;
  text-align: center;
  max-width: 320px;
}
.map-state--error {
  color: var(--text);
}
.map-state--error span {
  font-size: 12px;
  color: var(--text-2);
  word-break: break-all;
}
.map-state--error button {
  margin-top: 4px;
  padding: 6px 14px;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  font-size: 13px;
}
.map-state__spinner {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid var(--glass-border);
  border-top-color: var(--accent);
  animation: hc-spin 0.8s linear infinite;
}
@keyframes hc-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 900px) {
  .theme-btn {
    right: 14px;
  }
  .metro-btn {
    right: 14px;
  }
  .reset-btn {
    right: 14px;
    bottom: 100px;
  }
  .fab-hide {
    display: none;
  }
}
@media (max-width: 640px) {
  .theme-btn {
    right: 12px;
    top: 64px;
  }
  .metro-btn {
    right: 12px;
    top: 114px;
  }
  .reset-btn {
    right: 12px;
    bottom: 96px;
  }
  .fab {
    width: 42px;
    height: 42px;
  }
}
</style>
