<script setup>
import { ref } from 'vue'
import { stage, toStage } from '../../desktop/store'
import { hasXiaoniao, currentWallpaper, switchNextWallpaper, hideXiaoniaoWidget, triggerTrap } from '../engine'
import { AD_IMG } from '../adAssets'

const pos = ref({ x: 18, y: 472 })
const flip = Math.random() < 0.5
let drag = null

function onDown(e) {
  if (e.button !== 0 || e.target.closest('button, .xn-act, .xn-fakex, .xn-sub-link')) return
  const pt0 = toStage(e)
  const sx = pt0.x
  const sy = pt0.y
  const ox = pos.value.x
  const oy = pos.value.y
  drag = true
  const move = (ev) => {
    const pt = toStage(ev)
    pos.value.x = Math.max(8, Math.min(stage.w - 238, ox + pt.x - sx))
    pos.value.y = Math.max(30, Math.min(stage.h - 146, oy + pt.y - sy))
  }
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
    drag = false
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}
</script>

<template>
  <div
    v-if="hasXiaoniao"
    class="xn-widget"
    :style="{ left: `${pos.x}px`, top: `${pos.y}px` }"
    @pointerdown="onDown"
    @contextmenu.prevent
  >
    <div class="xn-head">
      <img :src="AD_IMG.adBird" alt="" class="xn-logo" />
      <span>小鸟壁纸 · 桌面美化</span>
      <span class="xn-fakex" title="关闭" @click.stop="triggerTrap('fake_close_btn')">×</span>
    </div>

    <div class="xn-body">
      <img :src="currentWallpaper.img" alt="" class="xn-prev" />
      <div class="xn-meta">
        <div class="xn-cur">{{ currentWallpaper.name }}</div>
        <div class="xn-btns">
          <button type="button" class="xn-act switch" @click.stop="switchNextWallpaper(true)">换一张壁纸</button>
          <button type="button" class="xn-act vip" @click.stop="triggerTrap('popup_xiaoniao_click')">动态壁纸</button>
        </div>
      </div>
    </div>

    <div class="xn-foot" :class="{ flip }">
      <span class="xn-sub-link" @click.stop="hideXiaoniaoWidget">隐藏挂件</span>
      <span class="xn-sub-link" @click.stop="triggerTrap('fake_corner_close')">定时自动换图</span>
    </div>
  </div>
</template>

<style>
.xn-widget {
  position: fixed;
  z-index: 94800;
  width: 228px;
  border-radius: 6px;
  border: 1px solid #2b9ad6;
  background: rgba(18, 28, 42, 0.92);
  color: #fff;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48);
  overflow: hidden;
  user-select: none;
  font: var(--w7-font);
  animation: fly-in 0.18s ease-out;
}
.xn-head {
  padding: 5px 8px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(90deg, #1b8ce0, #22b8cf);
  font-size: 8.5pt;
  font-weight: 700;
  cursor: move;
}
.xn-logo {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid rgba(255, 255, 255, 0.8);
}
.xn-fakex {
  margin-left: auto;
  width: 18px;
  height: 16px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.22);
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
  font-weight: 400;
  line-height: 1;
  cursor: pointer;
}
.xn-fakex:hover {
  background: #e03224;
}
.xn-body {
  padding: 8px;
  display: flex;
  gap: 8px;
  align-items: center;
}
.xn-prev {
  width: 68px;
  height: 44px;
  object-fit: cover;
  border-radius: 3px;
  border: 1px solid rgba(255, 255, 255, 0.35);
  flex: none;
}
.xn-meta {
  flex: 1;
  min-width: 0;
}
.xn-cur {
  font-size: 8pt;
  color: #e4f4ff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 5px;
}
.xn-btns {
  display: flex;
  gap: 5px;
}
.xn-act {
  flex: 1;
  padding: 3px 5px;
  border: 0;
  border-radius: 3px;
  font-size: 7.5pt;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.xn-act.switch {
  background: linear-gradient(180deg, #42c2ff, #1685d6);
  color: #fff;
}
.xn-act.switch:hover {
  filter: brightness(1.1);
}
.xn-act.vip {
  background: linear-gradient(180deg, #ffd854, #eb9810);
  color: #421800;
}
.xn-foot {
  padding: 3px 8px 4px;
  background: rgba(255, 255, 255, 0.06);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.xn-foot.flip {
  flex-direction: row-reverse;
}
.xn-sub-link {
  font-size: 7pt;
  color: rgba(210, 232, 248, 0.55);
  cursor: pointer;
}
.xn-sub-link:hover {
  color: #fff;
  text-decoration: underline;
}
</style>
