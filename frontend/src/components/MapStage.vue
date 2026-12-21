<template>
  <AmapMap v-if="mode === 'amap'" ref="amapRef" v-bind="$attrs" @fallback="onFallback" />
  <MockMap v-else v-bind="$attrs" />
</template>

<script setup>
import { onMounted, ref } from "vue"
import AmapMap from "./AmapMap.vue"
import MockMap from "./MockMap.vue"
import { showToast } from "../stores/trip"

defineOptions({ inheritAttrs: false })

const hasKey = Boolean(import.meta.env.VITE_AMAP_KEY)
const mode = ref(hasKey ? "amap" : "mock")
const amapRef = ref(null)

function onFallback(err) {
  mode.value = "mock"
  showToast(err?.message || "高德地图不可用，已切换模拟底图")
}

onMounted(() => {
  if (!hasKey) {
    showToast("未配置高德 Key，当前使用模拟底图（配置方式见 README）")
  }
})

defineExpose({
  resetView: () => (mode.value === "amap" ? amapRef.value?.resetView() : false),
  focusPoi: (poi) =>
    mode.value === "amap" ? amapRef.value?.focusPoi(poi) : false,
  fitVisible: () =>
    mode.value === "amap" ? amapRef.value?.fitVisible() : false,
})
</script>
