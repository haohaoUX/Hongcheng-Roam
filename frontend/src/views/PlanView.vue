<template>
  <section class="view active">
    <div class="plan-wrap">
      <h2 class="plan-title">行程规划</h2>

      <div class="plan-grid">
        <!-- 左列：待选与生成 -->
        <div class="plan-col">
          <div class="plan-card glass">
            <div class="pc-title">
              待选点位
              <span class="sp-count">{{ selectedPois.length }} 个</span>
            </div>

            <div class="seg">
              <button
                :class="{ on: genMode === 'smart' }"
                @click="genMode = 'smart'"
              >
                顺路最优
              </button>
              <button
                :class="{ on: genMode === 'manual' }"
                @click="genMode = 'manual'"
              >
                清单顺序
              </button>
            </div>

            <div class="seg">
              <button
                :class="{ on: travelMode === 'driving' }"
                @click="travelMode = 'driving'"
              >
                驾车
              </button>
              <button
                :class="{ on: travelMode === 'walking' }"
                @click="travelMode = 'walking'"
              >
                步行
              </button>
              <button
                :class="{ on: travelMode === 'transit' }"
                @click="travelMode = 'transit'"
              >
                步行+地铁
              </button>
            </div>

            <div class="plan-list">
              <p v-if="!selectedPois.length" class="empty">
                暂无点位，请先在地图页挑选
              </p>
              <div
                v-for="(poi, i) in selectedPois"
                :key="poi.poi_id"
                class="plan-item"
                :class="{ dragging: planDragFrom === i }"
                @dragover.prevent="planDragOver = i"
                @dragleave="planDragOver = -1"
                @drop.prevent="onPlanDrop(i)"
              >
                <span
                  class="plan-drag"
                  title="拖拽调整顺序"
                  draggable="true"
                  @dragstart="onPlanDragStart(i, $event)"
                  @dragend="clearPlanDrag"
                >
                  <svg viewBox="0 0 24 24">
                    <circle cx="8" cy="7" r="1.4" />
                    <circle cx="16" cy="7" r="1.4" />
                    <circle cx="8" cy="12" r="1.4" />
                    <circle cx="16" cy="12" r="1.4" />
                    <circle cx="8" cy="17" r="1.4" />
                    <circle cx="16" cy="17" r="1.4" />
                  </svg>
                </span>
                <span class="dot" :class="poi.type" />
                <span class="idx">{{ i + 1 }}</span>
                <div class="plan-meta">
                  <span class="nm">{{ poi.name }}</span>
                  <input
                    class="plan-note"
                    :value="state.notes[poi.poi_id] || ''"
                    maxlength="50"
                    placeholder="备注（50 字内）"
                    @input="onNote(poi.poi_id, $event.target.value)"
                  />
                </div>
                <button
                  class="del"
                  @click="removeSelected(poi.poi_id)"
                >
                  ×
                </button>
              </div>
            </div>
          </div>

          <button class="generate-btn" @click="generate">
            <svg viewBox="0 0 24 24">
              <path d="M5 12h14M13 6l6 6-6 6" />
            </svg>
            一键生成路线
          </button>
        </div>

        <!-- 右列：已生成路线 -->
        <div class="plan-col">
          <div class="pc-title">已生成路线</div>
          <p v-if="!routes.length" class="empty">暂无已生成的路线</p>

          <TransitionGroup name="rc" tag="div" class="route-cards">
            <article
              v-for="(r, ri) in routes"
              :key="r.route_id"
              class="route-card"
              :class="{ open: openId === r.route_id }"
            >
              <div class="rc-head" @click="toggleOpen(r.route_id)">
                <div class="rc-order">{{ ri + 1 }}</div>
                <div class="rc-meta">
                  <input
                    :value="r.name"
                    class="rc-name"
                    @click.stop
                    @change="onRename(r, $event)"
                  />
                  <div class="rc-count">
                    {{ r.poi_count }} 个点位 ·
                    {{ r.gen_mode === "smart" ? "顺路最优" : "清单顺序" }} ·
                    {{ travelLabel(r.travel_mode) }}
                  </div>
                </div>
                <button
                  class="rc-icon"
                  title="复制路线副本"
                  @click.stop="onCopy(r.route_id)"
                >
                  <svg viewBox="0 0 24 24">
                    <rect x="8" y="8" width="13" height="13" rx="3" />
                    <path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2" />
                  </svg>
                </button>
                <button
                  class="rc-icon"
                  title="导出为纯文本"
                  @click.stop="onExport(r)"
                >
                  <svg viewBox="0 0 24 24">
                    <path d="M8 3h6l5 5v13H8z" />
                    <path d="M14 3v5h5M11 12h6M11 16h4" />
                  </svg>
                </button>
                <button
                  class="rc-icon"
                  @click.stop="onDelete(r.route_id)"
                >
                  <svg viewBox="0 0 24 24">
                    <path d="M4 7h16M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2m-9 0 1 13h8l1-13" />
                  </svg>
                </button>
                <span class="rc-chevron">
                  <svg viewBox="0 0 24 24">
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </span>
              </div>

              <div v-if="openId === r.route_id" class="rc-body">
                <div class="rc-summary">
                  <span class="chip chip-em">预估 {{ fmt(displayMinutes(r)) }}</span>
                  <span class="chip">{{ travelLabel(r.travel_mode) }}估算</span>
                </div>

                <div class="rc-mode">
                  <button
                    :class="{ on: (r.travel_mode || 'driving') === 'driving' }"
                    @click.stop="recalcRoute(r, 'driving')"
                  >
                    驾车
                  </button>
                  <button
                    :class="{ on: (r.travel_mode || 'driving') === 'walking' }"
                    @click.stop="recalcRoute(r, 'walking')"
                  >
                    步行
                  </button>
                  <button
                    :class="{ on: (r.travel_mode || 'driving') === 'transit' }"
                    @click.stop="recalcRoute(r, 'transit')"
                  >
                    步行+地铁
                  </button>
                  <span class="rc-mode-hint">切换后按当前顺序重算</span>
                </div>

                <div class="mini-map">
                  <RouteMap
                    :items="detailMap[r.route_id]?.items || []"
                    :travel-mode="r.travel_mode || 'driving'"
                  />
                </div>

                <div class="itinerary">
                  <template
                    v-for="(it, i) in detailMap[r.route_id]?.items || []"
                    :key="it.seq"
                  >
                    <div
                      class="it-item"
                      :class="{
                        dragging:
                          dragState &&
                          dragState.routeId === r.route_id &&
                          dragState.index === i,
                      }"
                      draggable="true"
                      @dragstart="onDragStart(r, i, $event)"
                      @dragover.prevent
                      @drop.prevent="onDrop(r, i)"
                      @dragend="clearDrag"
                    >
                    <span
                      class="seq"
                      :style="{ background: colorOf(it.poi_id) }"
                    >
                      {{ i + 1 }}
                    </span>
                    <div class="it-meta">
                      <div class="it-nm">{{ it.name }}</div>
                      <div class="it-sub">
                        停留约 {{ it.stay_minutes || "—" }} 分钟
                      </div>
                      <div v-if="it.user_note" class="it-note">
                        备注：{{ it.user_note }}
                      </div>
                    </div>
                    <div class="it-ops">
                      <button
                        class="move"
                        title="上移"
                        :disabled="i === 0"
                        draggable="false"
                        @click.stop="moveItem(r, i, -1)"
                      >
                        ↑
                      </button>
                      <button
                        class="move"
                        title="下移"
                        :disabled="
                          i ===
                          (detailMap[r.route_id]?.items || []).length - 1
                        "
                        draggable="false"
                        @click.stop="moveItem(r, i, 1)"
                      >
                        ↓
                      </button>
                    </div>
                    </div>
                    <div
                      v-if="
                        i < (detailMap[r.route_id]?.items || []).length - 1 &&
                        legsOf(r)[i]
                      "
                      class="it-leg"
                      :class="'is-' + legsOf(r)[i].mode"
                    >
                      <span class="it-leg-mark" />
                      <span class="it-leg-text">{{ legsOf(r)[i].detail }}</span>
                    </div>
                  </template>
                </div>
              </div>
            </article>
          </TransitionGroup>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from "vue"
import RouteMap from "../components/RouteMap.vue"
import { fetchPois } from "../api/poi"
import {
  copyRoute,
  createRoute,
  deleteRoute,
  fetchRoute,
  fetchRoutes,
  renameRoute,
  updateRouteItems,
} from "../api/route"
import { removeSelected, moveSelected, setNote, showToast, state } from "../stores/trip"

const pois = ref([])
const routes = ref([])
const detailMap = ref({})
const genMode = ref("smart")
const travelMode = ref("driving")
const openId = ref(null)
const dragState = ref(null)
const planDragFrom = ref(-1)
const planDragOver = ref(-1)
const countMap = ref({})
const countFrames = new Map()

function stopCount(routeId) {
  if (countFrames.has(routeId)) {
    cancelAnimationFrame(countFrames.get(routeId))
    countFrames.delete(routeId)
  }
}

function animateCount(routeId, target) {
  if (target == null) return
  stopCount(routeId)
  const startedAt = performance.now()
  const duration = 780
  const tick = (now) => {
    const p = Math.min(1, (now - startedAt) / duration)
    const eased = 1 - Math.pow(1 - p, 3)
    countMap.value = {
      ...countMap.value,
      [routeId]: Math.round(target * eased),
    }
    if (p < 1) countFrames.set(routeId, requestAnimationFrame(tick))
    else countFrames.delete(routeId)
  }
  countFrames.set(routeId, requestAnimationFrame(tick))
}

function displayMinutes(r) {
  const current = countMap.value[r.route_id]
  return current == null ? r.total_minutes : current
}

onBeforeUnmount(() => {
  countFrames.forEach((frame) => cancelAnimationFrame(frame))
  countFrames.clear()
})

onMounted(async () => {
  try {
    const res = await fetchPois({ page_size: 200 })
    pois.value = res.data.items
    const r = await fetchRoutes()
    routes.value = r.data
  } catch (e) {
    showToast(e.message)
  }
})

const selectedPois = computed(() =>
  state.selectedIds
    .map((id) => pois.value.find((p) => p.poi_id === id))
    .filter(Boolean)
)

async function generate() {
  if (!state.selectedIds.length) {
    showToast("请先在地图页添加点位")
    return
  }
  try {
    await createRoute({
      gen_mode: genMode.value,
      travel_mode: travelMode.value,
      poi_ids: state.selectedIds,
      notes: { ...state.notes },
    })
    showToast("路线生成成功，可在下方查看")
    const r = await fetchRoutes()
    routes.value = r.data
  } catch (e) {
    showToast(e.message)
  }
}

async function toggleOpen(routeId) {
  if (openId.value === routeId) {
    openId.value = null
    return
  }
  openId.value = routeId
  stopCount(routeId)
  countMap.value = { ...countMap.value, [routeId]: 0 }
  const detail = await ensureDetail(routeId)
  if (openId.value !== routeId) return
  const fallback = routes.value.find((x) => x.route_id === routeId)
  animateCount(routeId, detail?.total_minutes ?? fallback?.total_minutes)
}

async function ensureDetail(routeId) {
  if (!detailMap.value[routeId]) {
    const res = await fetchRoute(routeId)
    detailMap.value[routeId] = res.data
  }
  return detailMap.value[routeId]
}

async function onRename(r, e) {
  const name = e.target.value.trim()
  if (!name || name === r.name) {
    e.target.value = r.name
    return
  }
  await renameRoute(r.route_id, name)
  const list = await fetchRoutes()
  routes.value = list.data
}

async function onCopy(routeId) {
  await copyRoute(routeId)
  showToast("已复制路线副本")
  const r = await fetchRoutes()
  routes.value = r.data
}

async function onDelete(routeId) {
  await deleteRoute(routeId)
  if (openId.value === routeId) openId.value = null
  stopCount(routeId)
  delete detailMap.value[routeId]
  showToast("路线已删除")
  const r = await fetchRoutes()
  routes.value = r.data
}

function onDragStart(r, index, event) {
  dragState.value = { routeId: r.route_id, index }
  event.dataTransfer?.setData("text/plain", String(index))
  if (event.dataTransfer) event.dataTransfer.effectAllowed = "move"
}

function clearDrag() {
  dragState.value = null
}

function onDrop(r, toIndex) {
  const from = dragState.value
  dragState.value = null
  if (!from || from.routeId !== r.route_id || from.index === toIndex) return
  const detail = detailMap.value[r.route_id]
  if (!detail) return
  const items = [...detail.items]
  const [moved] = items.splice(from.index, 1)
  items.splice(toIndex, 0, moved)
  detail.items = items
  saveOrder(r)
}

function moveItem(r, index, delta) {
  const detail = detailMap.value[r.route_id]
  const to = index + delta
  if (!detail || to < 0 || to >= detail.items.length) return
  const items = [...detail.items]
  const [moved] = items.splice(index, 1)
  items.splice(to, 0, moved)
  detail.items = items
  saveOrder(r)
}

async function saveOrder(r, mode = null) {
  const detail = detailMap.value[r.route_id]
  if (!detail) return
  const nextMode = mode || detail.travel_mode || r.travel_mode || travelMode.value
  try {
    const res = await updateRouteItems(
      r.route_id,
      detail.items.map((it) => ({
        poi_id: it.poi_id,
        user_note: it.user_note || null,
      })),
      nextMode
    )
    detailMap.value[r.route_id] = res.data
    const list = await fetchRoutes()
    routes.value = list.data
    const nextTotal =
      res.data?.total_minutes ??
      routes.value.find((x) => x.route_id === r.route_id)?.total_minutes
    if (openId.value === r.route_id && nextTotal != null) {
      countMap.value = { ...countMap.value, [r.route_id]: 0 }
      animateCount(r.route_id, nextTotal)
    }
    showToast(
      mode
        ? `已切换为${travelLabel(nextMode)}，总时长已重算`
        : "顺序已更新，总时长已重算"
    )
  } catch (e) {
    showToast(e.message)
    try {
      const res = await fetchRoute(r.route_id)
      detailMap.value[r.route_id] = res.data
    } catch {
      /* 保持现有展示 */
    }
  }
}

async function recalcRoute(r, mode) {
  if ((r.travel_mode || "driving") === mode && detailMap.value[r.route_id])
    return
  await ensureDetail(r.route_id)
  await saveOrder(r, mode)
}

function travelLabel(mode) {
  if (mode === "walking") return "步行"
  if (mode === "transit") return "步行+地铁"
  return "驾车"
}

function legsOf(r) {
  const detail = detailMap.value[r.route_id]
  if (!detail) return []
  if (Array.isArray(detail.legs) && detail.legs.length) return detail.legs
  // 兼容旧接口：没有 legs 时按直线距离给出简化说明
  const items = detail.items || []
  const out = []
  for (let i = 0; i < items.length - 1; i += 1) {
    const a = items[i]
    const b = items[i + 1]
    const km = distanceKm(a, b)
    const speed = detail.travel_mode === "driving" ? 30 : 5
    const minutes = Math.round((km / speed) * 60)
    const label = detail.travel_mode === "driving" ? "驾车" : "步行"
    out.push({
      from_seq: a.seq,
      to_seq: b.seq,
      mode: detail.travel_mode === "driving" ? "drive" : "walk",
      minutes,
      detail: `${label}约 ${minutes} 分钟（${km.toFixed(1)} 公里）`,
    })
  }
  return out
}

function distanceKm(a, b) {
  const rad = (d) => (d * Math.PI) / 180
  const lat1 = rad(Number(a.latitude))
  const lat2 = rad(Number(b.latitude))
  const dLat = lat2 - lat1
  const dLng = rad(Number(b.longitude) - Number(a.longitude))
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2
  return 2 * 6371.0088 * Math.asin(Math.sqrt(h))
}

function onNote(id, value) {
  setNote(id, value)
}

function onPlanDragStart(index, event) {
  planDragFrom.value = index
  planDragOver.value = index
  event.dataTransfer?.setData("text/plain", String(index))
  if (event.dataTransfer) event.dataTransfer.effectAllowed = "move"
}

function clearPlanDrag() {
  planDragFrom.value = -1
  planDragOver.value = -1
}

function onPlanDrop(index) {
  const from = planDragFrom.value
  const wasDragging = from >= 0
  clearPlanDrag()
  if (!wasDragging || from === index) return
  if (moveSelected(from, index)) showToast("待选清单顺序已更新")
}

function routeText(detail) {
  const lines = [`【${detail.name}】`]
  const legs = detail.legs || []
  detail.items.forEach((it, i) => {
    const stay = it.stay_minutes ? `，停留约 ${it.stay_minutes} 分钟` : ""
    const note = it.user_note ? `，备注：${it.user_note}` : ""
    lines.push(`${i + 1}. ${it.name}${stay}${note}`)
    if (legs[i]) lines.push(`   ↳ ${legs[i].detail}`)
  })
  lines.push(`出行方式：${travelLabel(detail.travel_mode || "driving")}`)
  lines.push(`总时长：${fmt(detail.total_minutes)}`)
  return lines.join("\n")
}

async function copyText(text) {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text)
      return
    } catch {
      /* 权限不足时走下面的兜底 */
    }
  }
  const area = document.createElement("textarea")
  area.value = text
  area.style.position = "fixed"
  area.style.opacity = "0"
  document.body.appendChild(area)
  area.select()
  const ok = document.execCommand("copy")
  document.body.removeChild(area)
  if (!ok) throw new Error("复制失败，请检查浏览器权限")
}

async function onExport(r) {
  try {
    const detail = await ensureDetail(r.route_id)
    await copyText(routeText(detail))
    showToast("行程文本已复制到剪贴板")
  } catch (e) {
    showToast(e.message || "复制失败，请检查浏览器权限")
  }
}

function fmt(minutes) {
  if (minutes == null) return "—"
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h ? `${h}小时${m ? m + "分钟" : ""}` : `${m}分钟`
}

function colorOf(poiId) {
  const p = pois.value.find((x) => x.poi_id === poiId)
  const map = {
    spot: "var(--c-spot)",
    food: "var(--c-food)",
    leisure: "var(--c-leisure)",
    facility: "var(--c-facility)",
  }
  return map[p?.type] || "var(--accent)"
}
</script>

<style scoped>
.plan-wrap {
  position: absolute;
  inset: 0;
  padding: 74px 24px 108px;
  overflow-y: auto;
}
.plan-title {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.3px;
}
.plan-grid {
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: 18px;
  margin-top: 18px;
  align-items: start;
}
.plan-col {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
}
.plan-card {
  border-radius: var(--r-l);
  padding: 16px;
}
.pc-title {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.sp-count {
  font-size: 12px;
  color: var(--text-2);
  background: var(--glass-inner);
  padding: 3px 9px;
  border-radius: 11px;
}
.seg {
  display: flex;
  background: var(--glass-inner);
  border-radius: 12px;
  padding: 3px;
  gap: 3px;
  margin-bottom: 12px;
}
.seg button {
  flex: 1;
  height: 32px;
  border-radius: 9px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--text-2);
  transition: all 0.2s var(--ease);
}
.seg button.on {
  background: var(--glass-bg-strong);
  color: var(--text);
  box-shadow: var(--shadow-s);
}
.plan-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 300px;
  overflow-y: auto;
}
.empty {
  color: var(--text-3);
  font-size: 13px;
  padding: 18px 4px;
}
.plan-item {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  font-size: 13px;
  background: var(--glass-inner);
  border-radius: var(--r-m);
  padding: 8px 8px 8px 5px;
}
.plan-item.dragging {
  opacity: 0.55;
}
.plan-drag {
  width: 17px;
  height: 24px;
  display: grid;
  place-items: center;
  flex: none;
  cursor: grab;
  touch-action: none;
}
.plan-drag svg {
  width: 14px;
  height: 18px;
  fill: var(--text-3);
}
.plan-item .dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  flex: none;
  margin-top: 6px;
}
.dot.spot { background: var(--c-spot); }
.dot.food { background: var(--c-food); }
.dot.leisure { background: var(--c-leisure); }
.dot.facility { background: var(--c-facility); }
.idx {
  color: var(--text-3);
  font-size: 11px;
  margin-top: 4px;
}
.plan-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.nm { flex: 1; }
.plan-note {
  width: 100%;
  height: 24px;
  padding: 0 7px;
  border: 1px solid var(--line);
  border-radius: 7px;
  outline: none;
  background: transparent;
  color: var(--text);
  font-size: 11px;
}
.plan-note:focus {
  border-color: var(--accent);
  background: var(--glass-bg-strong);
}
.plan-note::placeholder {
  color: var(--text-3);
}
.del {
  width: 22px;
  height: 22px;
  border-radius: 7px;
  font-size: 14px;
}
.del:hover {
  background: rgba(255, 59, 48, 0.12);
  color: var(--danger);
}
.generate-btn {
  height: 46px;
  border-radius: var(--r-m);
  background: var(--accent-gradient);
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  box-shadow: 0 8px 20px rgba(10, 132, 255, 0.32),
    inset 0 1px 0 rgba(255, 255, 255, 0.28);
  transition: transform 0.18s var(--ease), box-shadow 0.25s var(--ease),
    filter 0.2s var(--ease);
}
.generate-btn:hover {
  filter: brightness(1.05);
  box-shadow: 0 10px 24px rgba(10, 132, 255, 0.38),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}
.generate-btn svg {
  width: 18px;
  height: 18px;
  stroke: #fff;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
}
.generate-btn:active { transform: scale(0.98); }

.route-cards {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.rc-enter-active {
  transition: opacity 0.42s var(--ease), transform 0.5s var(--spring);
}
.rc-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.97);
}
.rc-move {
  transition: transform 0.35s var(--ease);
}
.route-card {
  border-radius: var(--r-l);
  overflow: hidden;
  background: var(--glass-bg-strong);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-s);
}
.rc-head {
  padding: 15px 16px;
  display: flex;
  align-items: center;
  gap: 11px;
  cursor: pointer;
  min-height: 56px;
}
.rc-order {
  width: 30px;
  height: 30px;
  border-radius: var(--r-s);
  background: var(--accent-gradient);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  display: grid;
  place-items: center;
  flex: none;
  box-shadow: 0 4px 10px rgba(10, 132, 255, 0.28);
}
.rc-meta { flex: 1; min-width: 0; }
.rc-name {
  background: none;
  border: none;
  outline: none;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--text);
  width: 150px;
  border-radius: 6px;
  padding: 1px 4px;
}
.rc-name:focus { background: var(--glass-inner); }
.rc-count {
  font-size: 12px;
  color: var(--text-2);
  margin-top: 2px;
}
.rc-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
}
.rc-icon svg {
  width: 15px;
  height: 15px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 1.9;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.rc-icon:hover { background: var(--glass-inner); }
.rc-chevron svg {
  width: 18px;
  height: 18px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 2;
  transition: transform 0.25s var(--ease);
}
.route-card.open .rc-chevron svg { transform: rotate(180deg); }
.rc-body { padding: 0 16px 16px; }
.rc-summary {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.rc-summary .chip {
  font-size: 12px;
  color: var(--text-2);
  background: var(--glass-inner);
  padding: 5px 11px;
  border-radius: 11px;
}
.rc-summary .chip.chip-em {
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
.rc-mode {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px;
  margin: -4px 0 12px;
}
.rc-mode button {
  font-size: 11px;
  color: var(--text-2);
  padding: 4px 9px;
  border-radius: 9px;
  background: var(--glass-inner);
}
.rc-mode button.on {
  color: var(--accent);
  background: var(--accent-soft);
}
.rc-mode-hint {
  font-size: 10.5px;
  color: var(--text-3);
}
.mini-map {
  height: 200px;
  border-radius: var(--r-m);
  overflow: hidden;
  position: relative;
  background: var(--map-bg);
  margin-bottom: 12px;
}
.itinerary { display: flex; flex-direction: column; }
.it-item {
  display: flex;
  gap: 11px;
  padding: 10px 2px;
}
.it-item + .it-item { border-top: 1px solid var(--line); }
.it-leg {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  margin: -3px 0 3px 8px;
  padding: 4px 8px 4px 0;
  font-size: 11px;
  line-height: 1.55;
  color: var(--text-2);
}
.it-leg-mark {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  margin-top: 4px;
  flex: none;
  background: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-soft);
}
.it-leg.is-metro .it-leg-mark {
  background: #ff9500;
  box-shadow: 0 0 0 2px rgba(255, 149, 0, 0.18);
}
.it-leg.is-walk .it-leg-mark {
  background: #34c759;
  box-shadow: 0 0 0 2px rgba(52, 199, 89, 0.18);
}
.it-leg.is-drive .it-leg-mark {
  background: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-soft);
}
.it-leg-text {
  min-width: 0;
  word-break: break-word;
}
.it-item .seq {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  font-size: 11.5px;
  font-weight: 700;
  display: grid;
  place-items: center;
  color: #fff;
  flex: none;
}
.it-meta {
  flex: 1;
  min-width: 0;
}
.it-nm { font-size: 13.5px; font-weight: 500; }
.it-sub { font-size: 11.5px; color: var(--text-2); margin-top: 2px; }
.it-note {
  font-size: 11px;
  color: var(--text-2);
  margin-top: 3px;
  padding-left: 7px;
  border-left: 2px solid var(--accent-soft);
  line-height: 1.5;
}
.it-item[draggable="true"] {
  cursor: grab;
}
.it-item.dragging {
  opacity: 0.55;
}
.it-ops {
  display: flex;
  gap: 4px;
  flex: none;
}
.move {
  width: 26px;
  height: 26px;
  border-radius: 7px;
  background: var(--glass-inner);
  color: var(--text-2);
  font-size: 13px;
  transition: background 0.18s var(--ease);
}
.move:hover:not(:disabled) {
  background: var(--accent-soft);
  color: var(--accent);
}
.move:disabled {
  opacity: 0.3;
  cursor: default;
}

@media (max-width: 900px) {
  .plan-wrap {
    padding: 70px 16px 100px;
  }
  .plan-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  .plan-list {
    max-height: none;
  }
}
@media (max-width: 640px) {
  .plan-wrap {
    padding: 64px 12px 96px;
  }
  .plan-title {
    font-size: 22px;
  }
  .plan-grid {
    margin-top: 14px;
    gap: 14px;
  }
  .plan-card {
    padding: 14px;
  }
  .rc-head {
    padding: 13px 12px;
    gap: 8px;
  }
  .rc-name {
    width: 100%;
    font-size: 14px;
  }
  .rc-body {
    padding: 0 12px 12px;
  }
  .rc-summary .chip {
    font-size: 11.5px;
    padding: 4px 9px;
  }
  .mini-map {
    height: 180px;
  }
}
</style>
