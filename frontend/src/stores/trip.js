/* 轻量全局状态：待选清单、我的标记、收藏、备注、分组标签、主题、提示 */
import { reactive, watch } from "vue"
import { DISTRICT_NAMES, POI_TYPE_VALUES } from "../utils/filterOptions"

const LS_KEY = "hongchen_state_v1"

function load() {
  try {
    return JSON.parse(localStorage.getItem(LS_KEY)) || {}
  } catch {
    return {}
  }
}
const saved = load()
const savedFilters = saved.filters || {}
const filtersV2 = savedFilters.version === 2

function initialFilterList(value, allValues) {
  if (!Array.isArray(value)) return [...allValues]
  const valid = allValues.filter((v) => value.includes(v))
  // 旧版本空数组表示“未筛选、显示全部”，升级时按全选处理；v2 的空数组表示“全不选”
  if (filtersV2) return valid
  return valid.length ? valid : [...allValues]
}

export const state = reactive({
  selectedIds: saved.selectedIds || [],
  markedIds: saved.markedIds || [],
  favoriteIds: saved.favoriteIds || [],
  visitedIds: saved.visitedIds || [],
  notes: saved.notes || {},
  tags: saved.tags || {},
  theme: saved.theme || "light",
  filters: {
    types: initialFilterList(savedFilters.types, POI_TYPE_VALUES),
    districts: initialFilterList(savedFilters.districts, DISTRICT_NAMES),
    favoriteOnly: savedFilters.favoriteOnly || false,
    hideVisited: savedFilters.hideVisited || false,
    version: 2,
  },
  toasts: [],
})

watch(
  () => [
    state.selectedIds,
    state.markedIds,
    state.favoriteIds,
    state.visitedIds,
    state.notes,
    state.tags,
    state.theme,
    state.filters,
  ],
  () => {
    localStorage.setItem(
      LS_KEY,
      JSON.stringify({
        selectedIds: state.selectedIds,
        markedIds: state.markedIds,
        favoriteIds: state.favoriteIds,
        visitedIds: state.visitedIds,
        notes: state.notes,
        tags: state.tags,
        theme: state.theme,
        filters: state.filters,
      })
    )
  },
  { deep: true }
)

/* 待选清单 */
export function addSelected(id) {
  if (state.selectedIds.includes(id)) return false
  state.selectedIds.push(id)
  return true
}
export function removeSelected(id) {
  const i = state.selectedIds.indexOf(id)
  if (i >= 0) state.selectedIds.splice(i, 1)
}
export function clearSelected() {
  state.selectedIds.splice(0)
}
export function moveSelected(from, to) {
  if (from === to) return false
  if (from < 0 || to < 0) return false
  if (from >= state.selectedIds.length || to >= state.selectedIds.length)
    return false
  const [moved] = state.selectedIds.splice(from, 1)
  state.selectedIds.splice(to, 0, moved)
  return true
}

/* 点位备注，最多 50 字 */
export function setNote(id, text) {
  const value = String(text ?? "").slice(0, 50)
  if (!value.trim()) delete state.notes[id]
  else state.notes[id] = value
}

/* 自定义分组标签（本期本地保存，不影响路线算法） */
export function addTag(id, name) {
  const tag = String(name ?? "").trim().slice(0, 16)
  if (!tag) return false
  const list = state.tags[id] || []
  if (list.includes(tag)) return false
  state.tags[id] = [...list, tag]
  return true
}
export function removeTag(id, name) {
  const list = state.tags[id] || []
  const next = list.filter((x) => x !== name)
  if (next.length) state.tags[id] = next
  else delete state.tags[id]
}

/* 我的标记 */
export function toggleMarked(id) {
  const i = state.markedIds.indexOf(id)
  if (i >= 0) state.markedIds.splice(i, 1)
  else state.markedIds.push(id)
}

/* 收藏 */
export function toggleFavorite(id) {
  const i = state.favoriteIds.indexOf(id)
  if (i >= 0) state.favoriteIds.splice(i, 1)
  else state.favoriteIds.push(id)
}

/* 打卡 */
export function toggleVisited(id) {
  const i = state.visitedIds.indexOf(id)
  if (i >= 0) state.visitedIds.splice(i, 1)
  else state.visitedIds.push(id)
}

/* 轻提示 */
export function showToast(message) {
  const toast = { id: Date.now() + Math.random(), message }
  state.toasts.push(toast)
  setTimeout(() => {
    const i = state.toasts.findIndex((x) => x.id === toast.id)
    if (i >= 0) state.toasts.splice(i, 1)
  }, 2200)
}

export function toggleTheme() {
  state.theme = state.theme === "light" ? "dark" : "light"
}
