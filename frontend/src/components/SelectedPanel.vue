<template>
  <div class="selected-panel glass" :class="{ collapsed: minimized }">
    <button
      type="button"
      class="sp-head"
      :title="minimized ? '展开待选点位' : '最小化待选点位'"
      :aria-expanded="!minimized"
      @click="minimized = !minimized"
    >
      <span class="sp-title">待选点位</span>
      <span class="sp-head-right">
        <span class="sp-count">已选择：{{ totalCount }} 个</span>
        <svg class="sp-toggle" viewBox="0 0 24 24" aria-hidden="true">
          <path d="m6 15 6-6 6 6" />
        </svg>
      </span>
    </button>

    <div v-show="!minimized" class="sp-body">
    <div class="sp-tools">
      <button
        v-for="f in FILTERS"
        :key="f.value"
        class="mini-chip"
        :class="{ on: listFilter === f.value }"
        @click="listFilter = f.value"
      >
        {{ f.label }}
      </button>
    </div>

    <div v-if="tagOptions.length" class="sp-tags">
      <span class="sp-tags-label">分组</span>
      <button
        class="tag-chip"
        :class="{ on: tagFilter === '' }"
        @click="tagFilter = ''"
      >
        全部
      </button>
      <button
        v-for="tag in tagOptions"
        :key="tag"
        class="tag-chip"
        :class="{ on: tagFilter === tag }"
        @click="tagFilter = tagFilter === tag ? '' : tag"
      >
        {{ tag }}
      </button>
    </div>

    <div class="sp-list">
      <p v-if="!totalCount" class="sp-empty">
        还没有选择点位<br />点击地图上的点位添加
      </p>
      <p v-else-if="!filtered.length" class="sp-empty">
        当前筛选下暂无点位
      </p>
      <template v-else>
        <div
          v-for="(poi, i) in filtered"
          :key="poi.poi_id"
          class="sp-item"
          :class="{ dragging: dragFrom === i, 'drag-over': dragOver === i }"
          @click="$emit('locate', poi)"
          @dragover.prevent="canDrag && (dragOver = i)"
          @dragleave="dragOver = -1"
          @drop.prevent="onDrop(i)"
        >
        <span
          v-if="canDrag"
          class="drag-handle"
          title="拖拽调整清单顺序"
          draggable="true"
          @dragstart="onDragStart(i, $event)"
          @dragend="clearDrag"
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
        <div class="meta">
          <div class="nm">{{ poi.name }}</div>
          <div class="ty">{{ typeLabel(poi.type) }} · {{ poi.district }}</div>
          <div v-if="tagsOf(poi).length" class="item-tags">
            <span v-for="tag in tagsOf(poi)" :key="tag" class="item-tag">
              {{ tag }}
            </span>
          </div>
          <input
            class="note-input"
            :value="notes[poi.poi_id] || ''"
            maxlength="50"
            placeholder="备注（50 字内）"
            title="点位备注，生成路线时会带入行程"
            @click.stop
            @input="$emit('note', poi.poi_id, $event.target.value)"
          />
        </div>
        <button class="del" @click.stop="$emit('remove', poi.poi_id)">
          <svg viewBox="0 0 24 24">
            <path d="M18 6 6 18M6 6l18 18" />
          </svg>
        </button>
      </div>
      </template>
    </div>

    <div class="sp-foot">
      <button
        v-if="tagFilter"
        class="batch-btn"
        @click="$emit('remove-tag-group', tagFilter)"
      >
        批量移除「{{ tagFilter }}」点位
      </button>
      <button class="text-btn" @click="$emit('clear')">一键清空</button>
    </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue"

const FILTERS = [
  { value: "all", label: "全部" },
  { value: "spot", label: "景点" },
  { value: "food", label: "美食" },
  { value: "leisure", label: "休闲" },
]
const listFilter = ref("all")
const tagFilter = ref("")
const dragFrom = ref(-1)
const dragOver = ref(-1)
const minimized = ref(true)

const props = defineProps({
  pois: { type: Array, default: () => [] },
  totalCount: Number,
  notes: { type: Object, default: () => ({}) },
  tags: { type: Object, default: () => ({}) },
})
const emit = defineEmits([
  "remove",
  "clear",
  "locate",
  "move",
  "note",
  "remove-tag-group",
])

const filtered = computed(() => {
  let list = props.pois
  if (listFilter.value !== "all") {
    list = list.filter((p) => p.type === listFilter.value)
  }
  if (tagFilter.value) {
    list = list.filter((p) => (props.tags[p.poi_id] || []).includes(tagFilter.value))
  }
  return list
})

const tagOptions = computed(() => {
  const set = new Set()
  props.pois.forEach((p) => {
    ;(props.tags[p.poi_id] || []).forEach((t) => set.add(t))
  })
  return [...set]
})

const canDrag = computed(
  () => listFilter.value === "all" && !tagFilter.value && filtered.value.length > 1
)

const TYPE_LABELS = {
  spot: "景点",
  food: "正餐美食",
  leisure: "休闲",
  facility: "配套",
}
const typeLabel = (t) => TYPE_LABELS[t]
const tagsOf = (poi) => props.tags[poi.poi_id] || []

function onDragStart(index, event) {
  dragFrom.value = index
  dragOver.value = index
  event.dataTransfer?.setData("text/plain", String(index))
  if (event.dataTransfer) event.dataTransfer.effectAllowed = "move"
}

function clearDrag() {
  dragFrom.value = -1
  dragOver.value = -1
}

function onDrop(index) {
  const from = dragFrom.value
  const wasDragging = from >= 0
  clearDrag()
  if (!wasDragging || from === index) return
  emit("move", { from, to: index })
}
</script>

<style scoped>
.selected-panel {
  flex: 1;
  min-height: 46px;
  border-radius: var(--r-l);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: flex-grow 0.22s var(--ease);
}
.selected-panel.collapsed {
  flex: none;
  height: 46px;
}
.sp-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}
.sp-head {
  width: 100%;
  padding: 13px 14px 10px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: none;
  text-align: left;
  cursor: pointer;
}
.selected-panel.collapsed .sp-head {
  height: 46px;
  padding: 0 14px;
}
.sp-head-right {
  display: flex;
  align-items: center;
  gap: 7px;
}
.sp-title {
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
}
.sp-count {
  font-size: 12px;
  color: var(--text-2);
  background: var(--glass-inner);
  padding: 3px 9px;
  border-radius: 11px;
  white-space: nowrap;
}
.sp-toggle {
  width: 16px;
  height: 16px;
  flex: none;
  fill: none;
  stroke: var(--text-2);
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
  transition: transform 0.2s var(--ease);
}
.selected-panel.collapsed .sp-toggle {
  transform: rotate(180deg);
}
.sp-tools {
  display: flex;
  gap: 6px;
  padding: 0 12px 8px;
  flex: none;
}
.mini-chip {
  font-size: 11.5px;
  color: var(--text-2);
  padding: 4px 10px;
  border-radius: 12px;
  background: var(--glass-inner);
  transition: all 0.15s var(--ease);
}
.mini-chip.on {
  background: var(--accent-soft);
  color: var(--accent);
}
.sp-tags {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 0 12px 9px;
  overflow-x: auto;
  flex: none;
  scrollbar-width: none;
}
.sp-tags::-webkit-scrollbar {
  display: none;
}
.sp-tags-label {
  font-size: 10.5px;
  color: var(--text-3);
  flex: none;
}
.tag-chip {
  font-size: 10.5px;
  color: var(--text-2);
  padding: 3px 8px;
  border-radius: 10px;
  background: var(--glass-inner);
  white-space: nowrap;
  flex: none;
}
.tag-chip.on {
  color: var(--accent);
  background: var(--accent-soft);
}
.sp-list {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 0 10px 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.sp-empty {
  text-align: center;
  color: var(--text-3);
  font-size: 12.5px;
  padding: 34px 10px;
  line-height: 1.8;
}
.sp-item {
  border-radius: var(--r-m);
  background: var(--glass-inner);
  padding: 8px 8px 8px 5px;
  display: flex;
  align-items: flex-start;
  gap: 7px;
  transition: transform 0.18s var(--ease), box-shadow 0.18s var(--ease);
  cursor: pointer;
}
.sp-item:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-s);
}
.sp-item.dragging {
  opacity: 0.55;
}
.sp-item.drag-over {
  outline: 2px solid var(--accent);
  outline-offset: -1px;
}
.drag-handle {
  width: 18px;
  height: 26px;
  display: grid;
  place-items: center;
  flex: none;
  cursor: grab;
  touch-action: none;
}
.drag-handle svg {
  width: 15px;
  height: 20px;
  fill: var(--text-3);
}
.dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  flex: none;
  margin-top: 5px;
}
.dot.spot {
  background: var(--c-spot);
}
.dot.food {
  background: var(--c-food);
}
.dot.leisure {
  background: var(--c-leisure);
}
.dot.facility {
  background: var(--c-facility);
}
.meta {
  flex: 1;
  min-width: 0;
}
.nm {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ty {
  font-size: 11px;
  color: var(--text-2);
  margin-top: 1px;
}
.item-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 3px;
  margin-top: 4px;
}
.item-tag {
  font-size: 10px;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 1px 5px;
  border-radius: 7px;
}
.note-input {
  width: 100%;
  height: 25px;
  margin-top: 5px;
  padding: 0 7px;
  border: 1px solid var(--line);
  border-radius: 7px;
  outline: none;
  background: transparent;
  color: var(--text);
  font-size: 11px;
}
.note-input:focus {
  border-color: var(--accent);
  background: var(--glass-bg-strong);
}
.note-input::placeholder {
  color: var(--text-3);
}
.del {
  width: 22px;
  height: 22px;
  border-radius: 7px;
  display: grid;
  place-items: center;
  flex: none;
}
.del svg {
  width: 13px;
  height: 13px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
}
.del:hover {
  background: rgba(255, 59, 48, 0.12);
}
.del:hover svg {
  stroke: var(--danger);
}
.sp-foot {
  padding: 9px 12px 12px;
  flex: none;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.batch-btn {
  font-size: 11.5px;
  color: var(--accent);
  width: 100%;
  padding: 6px;
  border-radius: 9px;
  background: var(--accent-soft);
}
.text-btn {
  font-size: 12px;
  color: var(--danger);
  width: 100%;
  padding: 6px;
  border-radius: 10px;
  background: var(--glass-inner);
  transition: all 0.15s;
}
.text-btn:active {
  transform: scale(0.97);
}
</style>
