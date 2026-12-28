<script setup>
import { watch, computed, onMounted, onBeforeUnmount } from 'vue'
import { desk, stage, toStage, closeChrome } from './desktop/store'
import { DEFS } from './desktop/icons'
import { game, startGameLoop, updateMouse } from './game/engine'
import { playStartup } from './game/sound'
import StartScreen from './components/StartScreen.vue'
import BootScreen from './components/BootScreen.vue'
import Desktop from './components/Desktop.vue'
import DWindow from './components/DWindow.vue'
import Taskbar from './components/Taskbar.vue'
import StartMenu from './components/StartMenu.vue'
import ContextMenu from './components/ContextMenu.vue'
import StickyNote from './game/adware/StickyNote.vue'
import SpeedBall from './game/adware/SpeedBall.vue'
import XiaoniaoWidget from './game/adware/XiaoniaoWidget.vue'
import DesktopAdBar from './game/adware/DesktopAdBar.vue'
import AdPopup from './game/adware/AdPopup.vue'
import RogueInstaller from './game/adware/RogueInstaller.vue'
import TrayBalloon from './game/adware/TrayBalloon.vue'
import BsodScreen from './game/adware/BsodScreen.vue'
import ReportCard from './game/adware/ReportCard.vue'

const stageStyle = computed(() => ({
  width: `${stage.w}px`,
  height: `${stage.h}px`,
  transform: `scale(${stage.scale})`,
}))

function onMove(e) {
  const pt = toStage(e)
  updateMouse(pt.x, pt.y)
}

// 点到浮层外面就收起来；Esc 收起全部浮层。
function onDown(e) {
  if (desk.phase !== 'desktop') return
  const t = e.target
  if (desk.startOpen && !t.closest('.start-menu, .orb')) desk.startOpen = false
  if (desk.popup && !t.closest('.flyout, .tray-btn')) desk.popup = null
  if (desk.menu && !t.closest('.ctx-menu, .menu-bar')) desk.menu = null
}
function onKey(e) {
  if (e.key === 'Escape') closeChrome()
}

watch(
  () => desk.phase,
  (p, prev) => {
    if (p === 'desktop') {
      if (prev && prev !== 'desktop') playStartup()
      startGameLoop()
    }
  }
)

onMounted(() => {
  // 开发时在网址后面加 ?fast 可以直接跳过开始界面与开机画面
  if (import.meta.env.DEV && location.search.includes('fast')) {
    desk.phase = 'desktop'
    startGameLoop()
  } else {
    desk.phase = 'title'
  }
  window.addEventListener('pointerdown', onDown)
  window.addEventListener('pointermove', onMove, { passive: true })
  window.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => {
  window.removeEventListener('pointerdown', onDown)
  window.removeEventListener('pointermove', onMove)
  window.removeEventListener('keydown', onKey)
})
</script>

<template>
  <!-- 图标共用的渐变，整页只放一份 -->
  <svg class="icon-defs" width="0" height="0" aria-hidden="true" focusable="false" v-html="DEFS"></svg>

  <div class="win7-stage" :style="stageStyle">
    <BsodScreen v-if="game.bsodActive" />
    <ReportCard v-else-if="game.ended" />
    <StartScreen v-else-if="desk.phase === 'title'" />
    <BootScreen v-else-if="desk.phase !== 'desktop'" />

    <template v-else>
      <Desktop />
      <DesktopAdBar />
      <StickyNote />
      <DWindow v-for="w in desk.windows" :key="w.id" :win="w" />
      <div
        v-if="desk.snapHint"
        class="snap-hint"
        :style="{ left: `${desk.snapHint.x}px`, top: `${desk.snapHint.y}px`, width: `${desk.snapHint.w}px`, height: `${desk.snapHint.h}px` }"
      />
      <SpeedBall />
      <XiaoniaoWidget />
      <AdPopup />
      <RogueInstaller />
      <TrayBalloon />
      <div v-if="game.hitFlash" class="hit-flash"></div>
      <Taskbar />
      <StartMenu v-if="desk.startOpen" />
      <ContextMenu />
    </template>
  </div>
</template>

<style>
.win7-stage {
  position: fixed;
  left: 0;
  top: 0;
  transform-origin: 0 0;
  overflow: hidden;
}
.hit-flash {
  position: fixed;
  inset: 0;
  z-index: 119000;
  pointer-events: none;
  box-shadow: inset 0 0 60px 18px rgba(235, 32, 18, 0.55);
}
</style>
