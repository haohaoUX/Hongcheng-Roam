<template>
  <transition name="fade">
    <section class="nearby-panel glass">
      <div class="np-head">
        <div>
          <p class="np-kicker">周边点位</p>
          <h3 class="np-title">{{ origin?.name }}</h3>
        </div>
        <button class="np-close" title="关闭周边列表" @click="$emit('close')">
          <svg viewBox="0 0 24 24">
            <path d="M6 6l12 12M18 6l-12 12" />
          </svg>
        </button>
      </div>

      <div class="np-chips">
        <button
          v-for="t in TYPES"
          :key="t.value"
          class="np-chip"
          :class="{ on: type === t.value }"
          @click="$emit('change-type', t.value)"
        >
          {{ t.label }}
        </button>
      </div>

      <div class="np-list">
        <p v-if="loading" class="np-empty">正在查找周边点位…</p>
        <p v-else-if="!items.length" class="np-empty">
          1 公里内暂无其他{{ typeLabel(type) }}点位
        </p>
        <template v-else>
          <button
            v-for="it in items"
            :key="it.poi_id"
            class="np-item"
            @click="$emit('select', it.poi_id)"
          >
            <span class="np-dot" :class="it.type" />
            <span class="np-meta">
              <span class="np-name">{{ it.name }}</span>
              <span class="np-sub">
                {{ typeLabel(it.type) }} · {{ it.district }} ·
                {{ it.distance }} 米
              </span>
            </span>
            <span class="np-arrow">›</span>
          </button>
        </template>
      </div>
      <p class="np-foot">范围：当前点位 1 公里内</p>
    </section>
  </transition>
</template>

<script setup>
const TYPES = [
  { value: "", label: "全部" },
  { value: "spot", label: "景点" },
  { value: "food", label: "正餐" },
  { value: "leisure", label: "休闲" },
  { value: "facility", label: "配套" },
]
const TYPE_LABELS = {
  spot: "景点",
  food: "正餐美食",
  leisure: "休闲市集小店",
  facility: "配套服务",
}
defineProps({
  origin: Object,
  items: { type: Array, default: () => [] },
  type: String,
  loading: Boolean,
})
defineEmits(["close", "change-type", "select"])
const typeLabel = (t) => (t ? TYPE_LABELS[t] || "相关" : "其他")
</script>

<style scoped>
.nearby-panel {
  position: absolute;
  right: 22px;
  top: 50%;
  transform: translateY(-50%);
  width: 330px;
  max-height: calc(100% - 190px);
  border-radius: var(--r-xl);
  z-index: 26;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.np-head {
  padding: 16px 16px 10px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  flex: none;
}
.np-kicker {
  margin: 0;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.5px;
  color: var(--accent);
}
.np-title {
  margin: 3px 0 0;
  font-size: 17px;
  font-weight: 600;
}
.np-close {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  flex: none;
  background: var(--glass-inner);
}
.np-close svg {
  width: 15px;
  height: 15px;
  stroke: var(--text-2);
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
}
.np-chips {
  display: flex;
  gap: 6px;
  padding: 0 16px 10px;
  overflow-x: auto;
  flex: none;
}
.np-chip {
  font-size: 11.5px;
  color: var(--text-2);
  padding: 4px 10px;
  border-radius: 12px;
  background: var(--glass-inner);
  white-space: nowrap;
}
.np-chip.on {
  background: var(--accent-soft);
  color: var(--accent);
}
.np-list {
  padding: 0 10px 8px;
  overflow-y: auto;
  min-height: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.np-empty {
  margin: 0;
  padding: 32px 12px;
  text-align: center;
  color: var(--text-3);
  font-size: 12.5px;
  line-height: 1.8;
}
.np-item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 9px 10px;
  border-radius: var(--r-m);
  background: var(--glass-inner);
  text-align: left;
}
.np-item:active {
  transform: scale(0.98);
}
.np-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  flex: none;
}
.np-dot.spot { background: var(--c-spot); }
.np-dot.food { background: var(--c-food); }
.np-dot.leisure { background: var(--c-leisure); }
.np-dot.facility { background: var(--c-facility); }
.np-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.np-name {
  font-size: 13px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.np-sub {
  font-size: 11px;
  color: var(--text-2);
}
.np-arrow {
  color: var(--text-3);
  font-size: 18px;
  flex: none;
}
.np-foot {
  margin: 0;
  padding: 8px 16px 12px;
  font-size: 10.5px;
  color: var(--text-3);
  flex: none;
}
.fade-enter-active,
.fade-leave-active {
  transition: 0.25s var(--ease);
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-46%);
}
@media (max-width: 900px) {
  .nearby-panel {
    left: 12px;
    right: 12px;
    top: auto;
    bottom: 96px;
    width: auto;
    transform: translateY(var(--drag-y, 0px));
    max-height: min(62vh, 520px);
    border-radius: 22px;
  }
  .fade-enter-from,
  .fade-leave-to {
    opacity: 0;
    transform: translateY(40px);
  }
}
@media (max-width: 640px) {
  .nearby-panel {
    left: 8px;
    right: 8px;
    bottom: 88px;
    max-height: 60vh;
  }
}
</style>
