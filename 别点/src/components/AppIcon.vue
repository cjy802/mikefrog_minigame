<script setup>
import { computed } from 'vue'
import { ICONS } from '../desktop/icons'

const props = defineProps({
  name: { type: String, default: 'folder' },
  size: { type: [Number, String], default: 48 },
})
const icon = computed(() => ICONS[props.name] ?? ICONS.file)

// PNG 图标带几种尺寸：srcset 让浏览器按屏幕清晰度挑，src 给一个兜底
const srcset = computed(() => {
  const img = icon.value.img
  return img && Object.entries(img).map(([w, url]) => `${url} ${w}w`).join(', ')
})
const fallback = computed(() => {
  const img = icon.value.img
  if (!img) return ''
  const sizes = Object.keys(img).map(Number).sort((a, b) => a - b)
  return img[sizes.find((s) => s >= props.size) ?? sizes[sizes.length - 1]]
})
</script>

<template>
  <img
    v-if="icon.img"
    class="app-icon"
    :width="size"
    :height="size"
    :src="fallback"
    :srcset="srcset"
    :sizes="`${size}px`"
    alt=""
    draggable="false"
    decoding="async"
  />
  <svg v-else class="app-icon" :width="size" :height="size" :viewBox="icon.vb" aria-hidden="true" focusable="false" v-html="icon.svg" />
</template>

<style>
.app-icon {
  display: inline-block;
  flex: none;
  vertical-align: middle;
  object-fit: contain;
}
</style>
