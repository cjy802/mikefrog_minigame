<script setup>
import AppIcon from '../../components/AppIcon.vue'
import { game, dismissBalloon, triggerTrap } from '../engine'

function onBodyClick() {
  const b = game.balloon
  if (!b) return
  if (b.kind === 'trap') {
    const tid = b.trapId || 'tray_fake_balloon'
    dismissBalloon(false)
    triggerTrap(tid)
  } else {
    dismissBalloon(false)
  }
}
</script>

<template>
  <div v-if="game.balloon" class="tray-balloon" :class="game.balloon.kind" @click="onBodyClick" @contextmenu.prevent>
    <div class="tb-bal-head">
      <AppIcon :name="game.balloon.icon || 'dlg-info'" :size="16" />
      <span class="tb-bal-title">{{ game.balloon.title }}</span>
      <button type="button" class="tb-bal-x" title="关闭" @click.stop="dismissBalloon(true)">×</button>
    </div>
    <div class="tb-bal-text">{{ game.balloon.text }}</div>
    <div class="tb-bal-tail"></div>
  </div>
</template>

<style>
/* 经典 Windows 7 右下角托盘气泡提示 */
.tray-balloon {
  position: fixed;
  right: 18px;
  bottom: 52px;
  z-index: 95500;
  width: 288px;
  padding: 9px 11px 10px;
  box-sizing: border-box;
  border: 1px solid #767676;
  border-radius: 5px;
  background: linear-gradient(180deg, #ffffff 0%, #f5f7fb 58%, #e4eaf4 100%);
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.36);
  color: #111;
  font: var(--w7-font);
  animation: fly-in 0.18s ease-out;
}
.tray-balloon.trap {
  border-color: #c77b24;
  background: linear-gradient(180deg, #fffdf4 0%, #fff4d8 100%);
}
.tb-bal-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
}
.tb-bal-title {
  flex: 1;
  font-weight: 700;
  color: #003399;
  font-size: 9pt;
}
.tray-balloon.trap .tb-bal-title {
  color: #9c3a06;
}
.tb-bal-x {
  width: 17px;
  height: 17px;
  border: 1px solid transparent;
  border-radius: 2px;
  background: none;
  color: #666;
  font-size: 13px;
  line-height: 14px;
  padding: 0;
}
.tb-bal-x:hover {
  border-color: #888;
  background: rgba(255, 255, 255, 0.85);
  color: #000;
}
.tb-bal-text {
  font-size: 8.5pt;
  line-height: 16px;
  color: #222;
}
.tb-bal-tail {
  position: absolute;
  right: 48px;
  bottom: -9px;
  width: 0;
  height: 0;
  border-left: 9px solid transparent;
  border-right: 1px solid transparent;
  border-top: 9px solid #767676;
}
.tb-bal-tail::after {
  content: '';
  position: absolute;
  left: -8px;
  top: -10px;
  border-left: 8px solid transparent;
  border-right: 0px solid transparent;
  border-top: 8px solid #e4eaf4;
}
.tray-balloon.trap .tb-bal-tail::after {
  border-top-color: #fff4d8;
}
</style>
