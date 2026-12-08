<template>
  <transition name="fade">
    <div
      v-if="poi"
      class="detail-card glass"
      :class="{ dragging }"
      :style="{ '--drag-y': dragY + 'px' }"
    >
      <div
        class="dc-grip"
        aria-hidden="true"
        @pointerdown="onGripDown"
        @pointermove="onGripMove"
        @pointerup="onGripUp"
        @pointercancel="onGripUp"
      />
      <div class="dc-body">
        <div class="dc-name-row">
          <div class="dc-name">{{ poi.name }}</div>
          <div class="dc-tools">
            <button
              class="mark-btn fav-btn"
              :class="{ on: favorite }"
              :title="favorite ? '取消收藏' : '收藏该点位'"
              @click="$emit('favorite', poi)"
            >
              <svg viewBox="0 0 24 24">
                <path d="m12 3 2.7 5.5 6 .9-4.3 4.2 1 6-5.4-2.8-5.4 2.8 1-6-4.3-4.2 6-.9L12 3Z" />
              </svg>
            </button>
            <button
              class="mark-btn visited-btn"
              :class="{ on: visited }"
              :title="visited ? '取消打卡' : '标记为已去过'"
              @click="$emit('visited', poi)"
            >
              <svg viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="9" />
                <path d="m8 12 3 3 5-5" />
              </svg>
            </button>
            <button
              class="mark-btn"
              :class="{ on: marked }"
              :title="marked ? '取消标记' : '标记该点位'"
              @click="$emit('mark', poi)"
            >
              <svg viewBox="0 0 24 24">
                <path d="M6 3h12v18l-6-4-6 4V3Z" />
              </svg>
            </button>
            <button
              class="mark-btn close-btn"
              title="关闭"
              @click="$emit('close')"
            >
              <svg viewBox="0 0 24 24">
                <path d="M6 6l12 12M18 6l-12 12" />
              </svg>
            </button>
          </div>
        </div>
        <div class="dc-sub">
          <span class="tag">{{ typeLabel(poi.type) }}</span>
          <span>|</span>
          <span>{{ poi.district }}</span>
        </div>

        <div class="dc-tags">
          <span v-for="tag in tags" :key="tag" class="dc-tag">
            {{ tag }}
            <button
              class="tag-del"
              :title="`移除标签 ${tag}`"
              @click="$emit('remove-tag', poi.poi_id, tag)"
            >
              ×
            </button>
          </span>
          <input
            v-model="tagInput"
            class="tag-input"
            maxlength="16"
            placeholder="+ 分组标签"
            @keyup.enter="submitTag"
          />
        </div>

        <div v-if="selected" class="dc-note">
          <div class="dc-note-head">
            <span>备注</span>
            <span class="dc-note-count">{{ (note || "").length }}/50</span>
          </div>
          <input
            :value="note"
            class="dc-note-input"
            maxlength="50"
            placeholder="给这个点位写一句备注，生成路线会带入"
            @input="$emit('note', poi.poi_id, $event.target.value)"
          />
        </div>

        <p v-if="poi.description" class="dc-desc">{{ poi.description }}</p>

        <div class="dc-info">
          <div v-if="poi.open_time" class="dc-row">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="9" />
              <path d="M12 7v5l3 2" />
            </svg>
            <span class="k">开放时间</span>
            <span class="v">{{ poi.open_time }}</span>
          </div>
          <div v-if="poi.stay_minutes" class="dc-row">
            <svg viewBox="0 0 24 24">
              <path d="M12 21a9 9 0 100-18 9 9 0 000 18Z" />
              <path d="M12 8v4l3 2" />
            </svg>
            <span class="k">停留时长</span>
            <span class="v">约 {{ poi.stay_minutes }} 分钟</span>
          </div>
          <div v-if="poi.ticket" class="dc-row">
            <svg viewBox="0 0 24 24">
              <path d="M4 8a2 2 0 012-2h12a2 2 0 012 2v2a2 2 0 000 4v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2a2 2 0 000-4V8Z" />
              <path d="M12 6v12" />
            </svg>
            <span class="k">门票</span>
            <span class="v">{{ poi.ticket }}</span>
          </div>
          <div v-if="poi.cost" class="dc-row">
            <svg viewBox="0 0 24 24">
              <path d="M12 2v20M17 6H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H7" />
            </svg>
            <span class="k">消费参考</span>
            <span class="v">{{ poi.cost }}</span>
          </div>
        </div>
      </div>

      <div class="dc-actions">
        <button class="btn btn-ghost" @click="$emit('nearby', poi)">
          <svg viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="9" />
            <path d="M12 8v4l3 2" />
          </svg>
          查看周边
        </button>
        <button
          v-if="poi.type !== 'facility'"
          class="btn btn-primary"
          :disabled="selected"
          @click="$emit('add', poi)"
        >
          <svg viewBox="0 0 24 24">
            <path d="m5 12 5 5L20 7" v-if="selected" />
            <path d="M12 5v14M5 12h14" v-else />
          </svg>
          {{ selected ? "已添加" : "添加到路线" }}
        </button>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, watch } from "vue"

const TYPE_LABELS = {
  spot: "景点",
  food: "正餐美食",
  leisure: "休闲市集小店",
  facility: "配套服务",
}
const props = defineProps({
  poi: Object,
  selected: Boolean,
  marked: Boolean,
  favorite: Boolean,
  visited: Boolean,
  note: { type: String, default: "" },
  tags: { type: Array, default: () => [] },
})
const emit = defineEmits([
  "close",
  "add",
  "nearby",
  "mark",
  "favorite",
  "visited",
  "note",
  "add-tag",
  "remove-tag",
])
const typeLabel = (t) => TYPE_LABELS[t]

const tagInput = ref("")
watch(
  () => props.poi?.poi_id,
  () => {
    tagInput.value = ""
  }
)

function submitTag() {
  const tag = tagInput.value.trim()
  if (!tag) return
  emit("add-tag", props.poi.poi_id, tag)
  tagInput.value = ""
}

const dragY = ref(0)
const dragging = ref(false)
let startY = 0

function sheetMode() {
  return window.matchMedia("(max-width: 900px)").matches
}
function onGripDown(e) {
  if (!sheetMode()) return
  dragging.value = true
  startY = e.clientY
  e.currentTarget.setPointerCapture?.(e.pointerId)
}
function onGripMove(e) {
  if (!dragging.value) return
  dragY.value = Math.max(0, e.clientY - startY)
}
function onGripUp(e) {
  if (!dragging.value) return
  if (dragY.value > 72) emit("close")
  dragY.value = 0
  dragging.value = false
  e.currentTarget.releasePointerCapture?.(e.pointerId)
}
</script>

<style scoped>
.detail-card {
  position: absolute;
  right: 22px;
  top: 50%;
  width: 330px;
  transform: translateY(-50%);
  border-radius: var(--r-xl);
  z-index: 22;
  max-height: calc(100% - 180px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.dc-grip {
  display: none;
}
.dc-body {
  padding: 18px;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}
.dc-name-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}
.dc-tools {
  display: flex;
  gap: 6px;
  flex: none;
}
.dc-name {
  font-size: 18px;
  font-weight: 600;
}
.mark-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  flex: none;
  background: var(--glass-inner);
}
.mark-btn svg {
  width: 17px;
  height: 17px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 1.9;
  stroke-linejoin: round;
}
.mark-btn.on {
  background: var(--accent-soft);
}
.mark-btn.on svg {
  stroke: var(--accent);
  fill: var(--accent);
}
.close-btn svg {
  stroke-width: 2.1;
}
.fav-btn.on {
  background: rgba(255, 149, 0, 0.14);
}
.fav-btn.on svg {
  stroke: var(--c-food);
  fill: var(--c-food);
}
.visited-btn.on {
  background: rgba(48, 209, 88, 0.14);
}
.visited-btn.on svg {
  stroke: var(--c-leisure);
}
.dc-sub {
  font-size: 12px;
  color: var(--text-2);
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.dc-sub .tag {
  color: var(--accent);
}
.dc-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 11px;
}
.dc-tag {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 3px 4px 3px 8px;
  border-radius: 11px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 11px;
  line-height: 1.3;
}
.tag-del {
  width: 15px;
  height: 15px;
  border-radius: 50%;
  color: var(--accent);
  font-size: 12px;
  line-height: 1;
}
.tag-del:hover {
  background: rgba(10, 132, 255, 0.16);
}
.tag-input {
  width: 82px;
  min-height: 23px;
  padding: 3px 8px;
  border-radius: 11px;
  border: 1px dashed var(--line);
  outline: none;
  background: transparent;
  color: var(--text);
  font-size: 11px;
}
.tag-input:focus {
  border-color: var(--accent);
  background: var(--glass-inner);
}
.tag-input::placeholder {
  color: var(--text-3);
}
.dc-note {
  margin-top: 12px;
  padding: 9px 10px 10px;
  border-radius: var(--r-m);
  background: var(--glass-inner);
}
.dc-note-head {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-2);
  margin-bottom: 5px;
}
.dc-note-count {
  color: var(--text-3);
  font-variant-numeric: tabular-nums;
}
.dc-note-input {
  width: 100%;
  height: 28px;
  padding: 0 8px;
  border-radius: 8px;
  border: 1px solid var(--line);
  outline: none;
  background: var(--glass-bg-strong);
  color: var(--text);
  font-size: 12px;
}
.dc-note-input:focus {
  border-color: var(--accent);
}
.dc-note-input::placeholder {
  color: var(--text-3);
}
.dc-desc {
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--text);
  margin-top: 12px;
}
.dc-info {
  margin-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.dc-row {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 13px;
}
.dc-row svg {
  width: 16px;
  height: 16px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
  flex: none;
}
.dc-row .k {
  color: var(--text-2);
  width: 58px;
  flex: none;
}
.dc-row .v {
  color: var(--text);
}
.dc-actions {
  display: flex;
  gap: 8px;
  padding: 12px 18px 16px;
}
.btn {
  flex: 1;
  height: 42px;
  border-radius: var(--r-m);
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: transform 0.15s var(--ease), background 0.2s;
}
.btn svg {
  width: 16px;
  height: 16px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.btn:active {
  transform: scale(0.97);
}
.btn-primary {
  background: var(--accent);
  color: #fff;
}
.btn-primary:disabled {
  background: var(--text-3);
  cursor: default;
}
.btn-ghost {
  background: var(--glass-inner);
  color: var(--text);
}
.fade-enter-active,
.fade-leave-active {
  transition: 0.3s var(--ease);
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-46%);
}

@media (max-width: 900px) {
  .detail-card {
    left: 12px;
    right: 12px;
    top: auto;
    bottom: 96px;
    width: auto;
    max-height: min(62vh, 520px);
    transform: translateY(var(--drag-y, 0px));
    border-radius: 22px;
    transition: transform 0.25s var(--ease), opacity 0.3s var(--ease);
  }
  .detail-card.dragging {
    transition: none;
  }
  .dc-grip {
    display: block;
    width: 38px;
    height: 4px;
    margin: 9px auto 2px;
    border-radius: 2px;
    background: rgba(60, 60, 67, 0.35);
    flex: none;
    touch-action: none;
    cursor: grab;
  }
  .dc-body {
    padding: 12px 16px 14px;
  }
  .dc-actions {
    padding: 10px 16px 14px;
  }
  .dc-name {
    font-size: 17px;
  }
  .fade-enter-from,
  .fade-leave-to {
    opacity: 0;
    transform: translateY(40px);
  }
}
@media (max-width: 640px) {
  .detail-card {
    left: 8px;
    right: 8px;
    bottom: 88px;
    max-height: 66vh;
  }
  .dc-body {
    padding: 10px 14px 12px;
  }
  .dc-actions {
    padding: 10px 14px 12px;
  }
  .btn {
    height: 40px;
    font-size: 13.5px;
  }
}
</style>
