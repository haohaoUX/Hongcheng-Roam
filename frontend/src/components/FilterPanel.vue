<template>
  <transition name="pop">
    <div v-if="open" class="filter-panel glass">
      <button
        type="button"
        class="group-head"
        :aria-label="allDistricts ? '行政区全不选' : '行政区全选'"
        @click="$emit('toggle-all-districts')"
      >
        <span class="group-title">行政区</span>
        <span class="group-action">{{ allDistricts ? "全不选" : "全选" }}</span>
      </button>
      <div class="group">
        <button
          v-for="d in DISTRICT_NAMES"
          :key="d"
          type="button"
          class="chk"
          :class="{ on: districts.includes(d) }"
          @click="$emit('toggle-district', d)"
        >
          <span class="box">
            <svg viewBox="0 0 24 24">
              <path d="m5 12 5 5L20 7" />
            </svg>
          </span>
          {{ d }}
        </button>
      </div>

      <button
        type="button"
        class="group-head"
        :aria-label="allTypes ? '点位类型全不选' : '点位类型全选'"
        @click="$emit('toggle-all-types')"
      >
        <span class="group-title">点位类型</span>
        <span class="group-action">{{ allTypes ? "全不选" : "全选" }}</span>
      </button>
      <div class="group">
        <button
          v-for="t in POI_TYPES"
          :key="t.value"
          type="button"
          class="chk"
          :class="{ on: types.includes(t.value) }"
          @click="$emit('toggle-type', t.value)"
        >
          <span class="box">
            <svg viewBox="0 0 24 24">
              <path d="m5 12 5 5L20 7" />
            </svg>
          </span>
          {{ t.label }}
        </button>
      </div>

      <p class="group-title group-title--plain">辅助筛选</p>
      <div class="group">
        <button
          type="button"
          class="chk"
          :class="{ on: favoriteOnly }"
          @click="$emit('toggle-favorite-only')"
        >
          <span class="box">
            <svg viewBox="0 0 24 24">
              <path d="m5 12 5 5L20 7" />
            </svg>
          </span>
          只看收藏（{{ favoriteCount }}）
        </button>
        <button
          type="button"
          class="chk"
          :class="{ on: hideVisited }"
          @click="$emit('toggle-hide-visited')"
        >
          <span class="box">
            <svg viewBox="0 0 24 24">
              <path d="m5 12 5 5L20 7" />
            </svg>
          </span>
          隐藏已打卡
        </button>
      </div>
      <button
        v-if="favoriteOnly && favoriteCount"
        type="button"
        class="fav-add"
        @click="$emit('add-favorites')"
      >
        收藏点位全部加入待选清单
      </button>
    </div>
  </transition>
</template>

<script setup>
import { computed } from "vue"
import { DISTRICT_NAMES, POI_TYPES } from "../utils/filterOptions"

const props = defineProps({
  open: Boolean,
  types: Array,
  districts: Array,
  favoriteOnly: Boolean,
  hideVisited: Boolean,
  favoriteCount: Number,
})
defineEmits([
  "toggle-type",
  "toggle-district",
  "toggle-all-types",
  "toggle-all-districts",
  "toggle-favorite-only",
  "toggle-hide-visited",
  "add-favorites",
])

const allDistricts = computed(
  () =>
    DISTRICT_NAMES.length > 0 &&
    DISTRICT_NAMES.every((d) => props.districts.includes(d))
)
const allTypes = computed(
  () =>
    POI_TYPES.length > 0 &&
    POI_TYPES.every((t) => props.types.includes(t.value))
)
</script>

<style scoped>
.filter-panel {
  border-radius: var(--r-l);
  padding: 12px 10px 12px 12px;
  flex: 0 1 auto;
  /* 展开后最多占左侧面板高度的一半，剩余空间留给待选点位 */
  max-height: calc(50% - 5px);
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-width: thin;
  scrollbar-color: rgba(60, 60, 67, 0.35) transparent;
  -webkit-overflow-scrolling: touch;
}
.filter-panel::-webkit-scrollbar {
  width: 6px;
}
.filter-panel::-webkit-scrollbar-track {
  background: transparent;
}
.filter-panel::-webkit-scrollbar-thumb {
  background: rgba(60, 60, 67, 0.32);
  border-radius: 999px;
}
.group-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  margin: 2px 0 6px;
  padding: 0 2px;
  text-align: left;
  cursor: pointer;
  border-radius: 8px;
  transition: background 0.18s var(--ease);
}
.group-head:hover .group-action {
  color: #fff;
  background: var(--accent);
  border-color: var(--accent);
}
.group-head:active {
  transform: scale(0.99);
}
.group-title {
  font-size: 12px;
  font-weight: 700;
  color: var(--text);
  letter-spacing: 0.3px;
  opacity: 1;
}
.group-title--plain {
  display: block;
  margin: 2px 2px 6px;
}
.group-action {
  font-size: 11.5px;
  font-weight: 700;
  color: var(--text);
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--glass-inner);
  border: 1px solid var(--line);
  opacity: 1;
  transition: all 0.18s var(--ease);
}
.group {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 9px;
}
.group:last-child {
  margin-bottom: 2px;
}
.chk {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12.5px;
  color: var(--text-2);
  padding: 5px 8px 5px 6px;
  border-radius: 18px;
  background: var(--glass-inner);
  border: 1px solid transparent;
  transition: all 0.18s var(--ease);
  min-height: 30px;
}
.box {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 1.5px solid var(--text-3);
  display: grid;
  place-items: center;
  transition: all 0.18s var(--ease);
}
.box svg {
  width: 10px;
  height: 10px;
  stroke: #fff;
  stroke-width: 2.4;
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: 0;
}
.chk.on {
  color: var(--accent);
  border-color: var(--accent);
}
.chk.on .box {
  background: var(--accent);
  border-color: var(--accent);
}
.chk.on .box svg {
  opacity: 1;
}
.fav-add {
  width: 100%;
  height: 34px;
  margin-top: 2px;
  border-radius: 10px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 12.5px;
  font-weight: 600;
  transition: background 0.2s var(--ease);
}
.fav-add:hover {
  background: var(--accent);
  color: #fff;
}
.pop-enter-active,
.pop-leave-active {
  transition: 0.24s var(--spring);
}
.pop-enter-from,
.pop-leave-to {
  opacity: 0;
  transform: scale(0.94);
}
</style>