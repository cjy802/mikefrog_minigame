<script setup>
// 全局只有一个的右键菜单，位置在屏幕内收一下，别跑到任务栏底下。
import { ref, watch, nextTick } from 'vue'
import { desk, stage, TASKBAR_H, clamp } from '../desktop/store'
import MenuList from './MenuList.vue'

const el = ref(null)
const pos = ref({ left: '0px', top: '0px' })

watch(
  () => desk.menu,
  async (m) => {
    if (!m) return
    await nextTick()
    const node = el.value
    if (!node) return
    const w = node.offsetWidth
    const h = node.offsetHeight
    pos.value = {
      left: `${clamp(m.x, 2, Math.max(2, stage.w - w - 4))}px`,
      // up：从贴着任务栏的工具栏往上展开
      top: `${(m.up ? clamp(m.y - h, 2, stage.h - TASKBAR_H - h) : clamp(m.y, 2, Math.max(2, stage.h - TASKBAR_H - h - 4)))}px`,
    }
  },
  { immediate: true }
)
</script>

<template>
  <div v-if="desk.menu" ref="el" class="win7 ctx-menu" :style="pos">
    <MenuList :items="desk.menu.items" />
  </div>
</template>
