<template>
  <aside class="sidebar" :class="{ expanded: narrow && drawerOpen }">
    <div class="sb-buttons">
      <button
        class="sb-btn"
        :class="{ on: filterOpen }"
        @click="$emit('toggle-filter')"
      >
        <svg viewBox="0 0 24 24">
          <path d="M3 5h18M6 12h12M10 19h4" />
        </svg>
        <span class="label">筛选</span>
      </button>
      <button
        class="sb-btn"
        :class="{ on: markActive }"
        @click="$emit('toggle-mark')"
      >
        <svg viewBox="0 0 24 24">
          <path d="M12 21s-7-5.5-7-11a7 7 0 0 1 14 0c0 5.5-7 11-7 11Z" />
          <circle cx="12" cy="10" r="2.5" />
        </svg>
        <span class="label">标记</span>
      </button>
      <button
        v-if="narrow"
        class="sb-btn sb-list"
        :class="{ on: drawerOpen }"
        @click="$emit('toggle-drawer')"
      >
        <svg viewBox="0 0 24 24">
          <path d="M8 6h13M8 12h13M8 18h13M4 6h.01M4 12h.01M4 18h.01" />
        </svg>
        <span class="label">{{ drawerOpen ? "收起" : "清单" }}</span>
        <span v-if="!drawerOpen && totalCount" class="sb-badge">
          {{ totalCount }}
        </span>
      </button>
    </div>

    <div v-if="!narrow || drawerOpen" class="sb-panels">
      <FilterPanel
        :open="filterOpen"
        :types="types"
        :districts="districts"
        :favorite-only="favoriteOnly"
        :hide-visited="hideVisited"
        :favorite-count="favoriteCount"
        @toggle-type="$emit('toggle-type', $event)"
        @toggle-district="$emit('toggle-district', $event)"
        @toggle-all-types="$emit('toggle-all-types')"
        @toggle-all-districts="$emit('toggle-all-districts')"
        @toggle-favorite-only="$emit('toggle-favorite-only')"
        @toggle-hide-visited="$emit('toggle-hide-visited')"
        @add-favorites="$emit('add-favorites')"
      />

      <SelectedPanel
        :pois="selectedPois"
        :total-count="totalCount"
        :notes="notes"
        :tags="tags"
        @remove="$emit('remove', $event)"
        @clear="$emit('clear')"
        @locate="$emit('locate', $event)"
        @move="$emit('move-selected', $event)"
        @note="$emit('note', $event)"
        @remove-tag-group="$emit('remove-tag-group', $event)"
      />
    </div>
  </aside>
</template>

<script setup>
import FilterPanel from "./FilterPanel.vue"
import SelectedPanel from "./SelectedPanel.vue"

defineProps({
  filterOpen: Boolean,
  markActive: Boolean,
  types: Array,
  districts: Array,
  selectedPois: Array,
  totalCount: Number,
  narrow: Boolean,
  drawerOpen: Boolean,
  favoriteOnly: Boolean,
  hideVisited: Boolean,
  favoriteCount: Number,
  notes: { type: Object, default: () => ({}) },
  tags: { type: Object, default: () => ({}) },
})
defineEmits([
  "toggle-filter",
  "toggle-mark",
  "toggle-type",
  "toggle-district",
  "toggle-all-types",
  "toggle-all-districts",
  "toggle-favorite-only",
  "toggle-hide-visited",
  "add-favorites",
  "toggle-drawer",
  "remove",
  "clear",
  "locate",
  "move-selected",
  "note",
  "remove-tag-group",
])
</script>

<style scoped>
.sidebar {
  position: absolute;
  left: 16px;
  top: 72px;
  bottom: 96px;
  width: 236px;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 10px;
  /* 透明容器不拦截地图点击；仅按钮和实际展开的面板接收事件 */
  pointer-events: none;
}
.sb-buttons {
  display: flex;
  gap: 8px;
  pointer-events: auto;
}
.sb-btn {
  position: relative;
  flex: 1;
  height: 46px;
  border-radius: var(--r-m);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-2);
  background: var(--glass-bg-strong);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-s);
  transition: all 0.2s var(--ease);
}
.sb-btn svg {
  width: 18px;
  height: 18px;
  stroke: currentColor;
  fill: none;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.sb-btn:active {
  transform: scale(0.96);
}
.sb-btn.on {
  background: var(--accent);
  color: #fff;
  border-color: transparent;
  box-shadow: 0 6px 16px rgba(10, 132, 255, 0.35);
}
.sb-badge {
  position: absolute;
  top: -5px;
  right: -4px;
  min-width: 17px;
  height: 17px;
  padding: 0 4px;
  border-radius: 9px;
  background: var(--accent);
  color: #fff;
  font-size: 10.5px;
  line-height: 17px;
  text-align: center;
}
.sb-panels {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
  min-height: 0;
  pointer-events: none;
}
.sb-panels > :deep(*) {
  pointer-events: auto;
}

@media (max-width: 900px) {
  .sidebar {
    left: 12px;
    width: 210px;
  }
}
@media (max-width: 640px) {
  .sidebar {
    left: 10px;
    top: 66px;
    bottom: 92px;
    width: 64px;
    gap: 8px;
  }
  .sb-buttons {
    flex-direction: column;
    gap: 8px;
    flex: none;
  }
  .sb-btn {
    width: 48px;
    height: 48px;
    flex: none;
  }
  .sb-btn .label {
    display: none;
  }
  .sidebar.expanded {
    width: min(260px, calc(100vw - 20px));
  }
  .sidebar.expanded .sb-buttons {
    flex-direction: row;
  }
  .sidebar.expanded .sb-btn {
    width: auto;
    flex: 1;
  }
  .sidebar.expanded .sb-btn .label {
    display: inline;
  }
  .sb-panels {
    overflow-y: auto;
  }
  .sidebar.expanded .sb-panels {
    display: block;
  }
  .sidebar.expanded .sb-panels .selected-panel {
    min-height: 250px;
  }
}
</style>
