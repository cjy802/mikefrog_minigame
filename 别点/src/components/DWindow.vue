<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { APPS } from '../desktop/apps'
import {
  desk,
  stage,
  toStage,
  activateWindow,
  minimizeWindow,
  toggleMaximize,
  closeWindow,
  TASKBAR_H,
  wait,
  clamp,
} from '../desktop/store'
import AppIcon from './AppIcon.vue'
import TabStrip from './TabStrip.vue'

const props = defineProps({ win: { type: Object, required: true } })
const DIRS = ['n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw']

const app = computed(() => APPS[props.win.appId])
const isActive = computed(() => desk.activeId === props.win.id)
const isMax = computed(() => props.win.state === 'maximized')
const shrink = ref(false)
const fresh = ref(true)
const origin = ref('50% 100%')

onMounted(() => setTimeout(() => (fresh.value = false), 260))

const frameStyle = computed(() => {
  const w = props.win
  const s = { zIndex: w.z + (w.appId === 'dialog' ? 1000 : 0), transformOrigin: origin.value }
  if (isMax.value) {
    Object.assign(s, { left: '0px', top: '0px', width: `${stage.w}px`, height: `${stage.h - TASKBAR_H}px` })
  } else {
    Object.assign(s, { left: `${w.x}px`, top: `${w.y}px`, width: `${w.w}px`, height: w.h == null ? 'auto' : `${w.h}px` })
  }
  return s
})

// 缩到任务栏按钮的方向，最小化动画从这个点收拢。
function taskbarOrigin() {
  const btn = document.querySelector(`[data-tb="${props.win.appId}"]`)
  const cx = btn ? btn.getBoundingClientRect().left / stage.scale + btn.offsetWidth / 2 : stage.w / 2
  return `${clamp(cx, props.win.x, props.win.x + props.win.w) - props.win.x}px 100%`
}

watch(
  () => props.win.state,
  async (s) => {
    const w = props.win
    if (s === 'minimizing') {
      origin.value = taskbarOrigin()
      shrink.value = true
      await wait(240)
      if (w.state === 'minimizing') w.state = 'minimized'
    } else if (s === 'restoring') {
      origin.value = taskbarOrigin()
      shrink.value = true
      // 等缩小状态先画到屏幕上，再展开；不靠 requestAnimationFrame，窗口在后台被限速时也能还原
      await nextTick()
      await wait(20)
      if (w.state !== 'restoring') return
      shrink.value = false
      await wait(240)
      if (w.state === 'restoring') w.state = 'normal'
    }
  }
)

// ---------- 拖动标题栏 + 贴边（Aero Snap） ----------
function onTitleDown(e) {
  if (e.button !== 0) return
  if (e.target.closest('.title-bar-controls, .ie-tab, .ie-tab-new')) return
  e.preventDefault()
  const w = props.win
  const pt0 = toStage(e)
  const drag = { sx: pt0.x, sy: pt0.y, ox: 0, oy: 0, moved: false }
  const onMove = (ev) => {
    const pt = toStage(ev)
    const dx = pt.x - drag.sx
    const dy = pt.y - drag.sy
    if (!drag.moved) {
      if (Math.abs(dx) < 4 && Math.abs(dy) < 4) return
      drag.moved = true
      if (isMax.value) {
        const rw = w.saved?.w ?? w.w
        const rh = w.saved?.h ?? Math.min(560, stage.h - TASKBAR_H - 20)
        Object.assign(w, { x: pt.x - Math.round((rw * pt.x) / stage.w), y: pt.y - 12, w: rw, h: rh, state: 'normal' })
      }
      drag.ox = pt.x - w.x
      drag.oy = pt.y - w.y
    }
    w.x = clamp(pt.x - drag.ox, -Math.max(120, w.w - 140), stage.w - 80)
    w.y = clamp(pt.y - drag.oy, 0, Math.max(0, stage.h - TASKBAR_H - 30))
    const vw = stage.w
    const vh = stage.h - TASKBAR_H
    const half = Math.floor(vw / 2)
    desk.snapHint =
      pt.y <= 2
        ? { x: 0, y: 0, w: vw, h: vh, mode: 'max' }
        : pt.x <= 2
          ? { x: 0, y: 0, w: half, h: vh, mode: 'left' }
          : pt.x >= vw - 2
            ? { x: vw - half, y: 0, w: half, h: vh, mode: 'right' }
            : null
  }
  const onUp = () => {
    window.removeEventListener('pointermove', onMove)
    window.removeEventListener('pointerup', onUp)
    window.removeEventListener('pointercancel', onUp)
    if (!drag.moved) return
    const hint = desk.snapHint
    desk.snapHint = null
    if (!hint) return
    if (hint.mode === 'max') toggleMaximize(props.win.id)
    else Object.assign(props.win, { x: hint.x, y: hint.y, w: hint.w, h: hint.h })
  }
  window.addEventListener('pointermove', onMove)
  window.addEventListener('pointerup', onUp)
  window.addEventListener('pointercancel', onUp)
}
function onDbl(e) {
  if (e.target.closest('.title-bar-controls, .ie-tab, .ie-tab-new')) return
  if (!app.value.fixed) toggleMaximize(props.win.id)
}

// ---------- 八个方向的缩放 ----------
function onResizeDown(e, dir) {
  if (e.button !== 0) return
  e.preventDefault()
  e.stopPropagation()
  const w = props.win
  const [minW, minH] = app.value.min
  const pt0 = toStage(e)
  const s = { x: w.x, y: w.y, w: w.w, h: w.h, cx: pt0.x, cy: pt0.y }
  e.currentTarget.setPointerCapture?.(e.pointerId)
  const move = (ev) => {
    const pt = toStage(ev)
    const dx = pt.x - s.cx
    const dy = pt.y - s.cy
    let { x, y } = s
    let ww = s.w
    let hh = s.h
    if (dir.includes('e')) ww = Math.max(minW, s.w + dx)
    if (dir.includes('s')) hh = Math.max(minH, s.h + dy)
    if (dir.includes('w')) {
      ww = Math.max(minW, s.w - dx)
      x = s.x + s.w - ww
    }
    if (dir.includes('n')) {
      const bottom = s.y + s.h
      y = clamp(s.y + dy, 0, bottom - minH)
      hh = Math.max(minH, bottom - y)
      y = bottom - hh
    }
    Object.assign(w, { x, y, w: ww, h: hh })
  }
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}
</script>

<template>
  <div
    v-show="win.state !== 'minimized'"
    class="w7-win win7"
    :class="{
      'is-max': isMax,
      'is-shrink': shrink,
      'is-fresh': fresh,
      'is-dialog': win.appId === 'dialog',
      'glass-top': app.glassTop,
      'hide-title': app.hideTitle,
      'has-tabs': app.tabs,
    }"
    :style="frameStyle"
    @pointerdown.capture="activateWindow(win.id)"
    @contextmenu.prevent
  >
    <div class="window glass" :class="{ active: isActive }">
      <div
        class="title-bar"
        @pointerdown="onTitleDown"
        @dblclick="onDbl"
      >
        <TabStrip v-if="app.tabs" :win="win" />
        <div v-else-if="app.hideTitle" class="tb-left"></div>
        <div v-else class="tb-left">
          <AppIcon :name="win.icon" :size="16" />
          <div class="title-bar-text">{{ win.title }}</div>
        </div>
        <div class="title-bar-controls">
          <template v-if="win.appId !== 'dialog'">
            <button aria-label="Minimize" @click="minimizeWindow(win.id)"></button>
            <button :aria-label="isMax ? 'Restore' : 'Maximize'" :disabled="app.fixed" @click="toggleMaximize(win.id)"></button>
          </template>
          <button aria-label="Close" @click="closeWindow(win.id)"></button>
        </div>
      </div>
      <div class="window-body">
        <component :is="app.component" :win="win" />
      </div>
    </div>
    <template v-if="!app.fixed">
      <div v-for="d in DIRS" :key="d" class="rz" :class="'rz-' + d" @pointerdown="onResizeDown($event, d)"></div>
    </template>
  </div>
</template>
