<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import {
  desk,
  stage,
  taskbarButtons,
  openApp,
  activateWindow,
  minimizeWindow,
  closeWindow,
  showDesktop,
  closeChrome,
  showMenu,
  clamp,
} from '../desktop/store'
import { APPS } from '../desktop/apps'
import { gameTimeStr } from '../game/engine'
import orb from '../assets/orb.png'
import AppIcon from './AppIcon.vue'
import TrayPopup from './TrayPopup.vue'

const hover = ref(null) // 正在显示缩略图的程序
let enterTimer = null
let leaveTimer = null

const buttons = taskbarButtons
const hoverWins = computed(() => buttons.value.find((g) => g.appId === hover.value)?.wins ?? [])

// 缩略图弹层：中心对准对应的任务栏按钮，但不跑出屏幕
const THUMB_W = 192
const THUMB_GAP = 8
const THUMB_PAD = 10
const thumbStyle = computed(() => {
  if (!hover.value) return {}
  const el = document.querySelector(`[data-tb="${hover.value}"]`)
  const btn = el ? el.getBoundingClientRect() : { left: 0, width: 0 }
  const left = btn.left / stage.scale
  const bw = btn.width / stage.scale
  const n = hoverWins.value.length
  const width = n * THUMB_W + (n - 1) * THUMB_GAP + THUMB_PAD * 2
  return { left: `${clamp(Math.round(left + bw / 2 - width / 2), 6, Math.max(6, stage.w - width - 6))}px` }
})

function btnClick(g) {
  if (!g.wins.length) return openApp(g.appId)
  if (g.wins.length === 1) {
    const w = g.wins[0]
    hover.value = null
    if (desk.activeId === w.id && (w.state === 'normal' || w.state === 'maximized')) minimizeWindow(w.id)
    else activateWindow(w.id)
    return
  }
  hover.value = hover.value === g.appId ? null : g.appId
}
function btnEnter(g) {
  clearTimeout(enterTimer)
  clearTimeout(leaveTimer)
  if (g.wins.length) enterTimer = setTimeout(() => (hover.value = g.appId), 320)
}
function btnLeave() {
  clearTimeout(enterTimer)
  leaveTimer = setTimeout(() => (hover.value = null), 260)
}
function flyEnter() {
  clearTimeout(leaveTimer)
}
function btnMenu(e, g) {
  const items = [
    ...g.wins.map((w) => ({ label: w.title, icon: w.icon, action: () => activateWindow(w.id) })),
    ...(g.wins.length ? [{ divider: true }] : []),
    { label: APPS[g.appId].name, icon: APPS[g.appId].icon, action: () => openApp(g.appId) },
    ...(g.wins.length
      ? [{ label: g.wins.length > 1 ? '关闭所有窗口' : '关闭窗口', action: () => g.wins.forEach((w) => closeWindow(w.id)) }]
      : []),
  ]
  showMenu(e.clientX, e.clientY - 6, items, true)
}

function toggleStart() {
  desk.popup = null
  desk.menu = null
  desk.startOpen = !desk.startOpen
}
function togglePopup(name) {
  const same = desk.popup === name
  closeChrome()
  desk.popup = same ? null : name
}

const now = ref(new Date())
let tick
onMounted(() => (tick = setInterval(() => (now.value = new Date()), 1000)))
onBeforeUnmount(() => clearInterval(tick))
const p = (n) => String(n).padStart(2, '0')
const DAYS = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
const time = computed(() => gameTimeStr.value)
const date = computed(() => `${now.value.getFullYear()}/${now.value.getMonth() + 1}/${now.value.getDate()}`)
const clockTip = computed(
  () => `上班时间 ${gameTimeStr.value}（18:00 下班）\n${now.value.getFullYear()}年${now.value.getMonth() + 1}月${now.value.getDate()}日 ${DAYS[now.value.getDay()]}`
)
</script>

<template>
  <div class="taskbar" @contextmenu.prevent>
    <button class="orb" :class="{ on: desk.startOpen }" title="开始" @click="toggleStart">
      <span class="orb-glow"></span>
      <img class="orb-img" :src="orb" width="38" height="38" alt="" draggable="false" />
    </button>

    <div class="tb-btns">
      <div
        v-for="g in buttons"
        :key="g.appId"
        class="tb-btn"
        :class="{
          running: g.wins.length,
          multi: g.wins.length > 1,
          active: g.wins.some((w) => w.id === desk.activeId && w.state !== 'minimized'),
          open: hover === g.appId,
        }"
        :data-tb="g.appId"
        :title="APPS[g.appId].name"
        @click="btnClick(g)"
        @mouseenter="btnEnter(g)"
        @mouseleave="btnLeave"
        @contextmenu.prevent.stop="btnMenu($event, g)"
      >
        <AppIcon :name="APPS[g.appId].icon" :size="32" />
      </div>
    </div>

    <div
      v-if="hover && hoverWins.length"
      class="tb-thumb"
      :style="thumbStyle"
      @mouseenter="flyEnter"
      @mouseleave="btnLeave"
      @contextmenu.prevent
    >
      <!-- Win7 Aero Peek 缩略图预览卡片 -->
      <div
        v-for="w in hoverWins"
        :key="w.id"
        class="thumb"
        :class="{ on: desk.activeId === w.id && w.state !== 'minimized' }"
        :title="w.title"
        @click="activateWindow(w.id), (hover = null)"
      >
        <div class="thumb-head">
          <AppIcon :name="w.icon" :size="16" />
          <span class="thumb-label">{{ w.title }}</span>
          <button type="button" class="thumb-x" title="关闭" @click.stop="closeWindow(w.id)"></button>
        </div>
        <div class="thumb-stage" :class="'stage-' + w.appId">
          <template v-if="w.appId === 'explorer'">
            <div class="st-exp-top"><i></i><i></i><span></span></div>
            <div class="st-exp-cmd"></div>
            <div class="st-exp-body">
              <div class="st-exp-nav"><b></b><b></b><b></b><b></b></div>
              <div class="st-exp-list">
                <AppIcon :name="w.icon" :size="28" />
                <div><b></b><b></b><b></b></div>
              </div>
            </div>
          </template>
          <template v-else-if="w.appId === 'browser'">
            <div class="st-ie-top"><i></i><i></i><span></span></div>
            <div class="st-ie-page">
              <div class="st-ie-tiles"><b></b><b></b><b></b><b></b></div>
            </div>
          </template>
          <template v-else-if="w.appId === 'notepad'">
            <div class="st-np-menu"></div>
            <div class="st-np-lines"><b></b><b></b><b></b><b></b></div>
          </template>
          <template v-else-if="w.appId === 'taskmgr'">
            <div class="st-tm-menu"></div>
            <div class="st-tm-grid">
              <div class="st-tm-bar"></div>
              <div class="st-tm-crt"></div>
            </div>
          </template>
          <template v-else>
            <div class="st-generic"><AppIcon :name="w.icon" :size="36" /></div>
          </template>
        </div>
      </div>
    </div>

    <TrayPopup v-if="desk.popup" :kind="desk.popup" />

    <div class="tray">
      <button class="tray-btn tray-chev" title="显示隐藏的图标" @click="closeChrome()">
        <AppIcon name="chevron" :size="14" />
      </button>
      <button class="tray-btn" title="操作中心: 未检测到任何问题" @click="togglePopup('action')">
        <AppIcon name="tray-flag" :size="16" />
      </button>
      <button class="tray-btn" title="本地连接 - Internet 访问" @click="togglePopup('network')">
        <AppIcon name="tray-network" :size="16" />
      </button>
      <button
        class="tray-btn"
        :title="`扬声器: ${desk.muted ? '已静音' : desk.volume + '%'}`"
        @click="togglePopup('volume')"
      >
        <AppIcon :name="desk.muted ? 'volume-muted' : 'volume'" :size="16" />
      </button>
      <button class="tray-btn clock" :title="clockTip" @click="togglePopup('clock')">
        <span>{{ time }}</span>
        <span>{{ date }}</span>
      </button>
    </div>
    <button class="show-desk" title="显示桌面" @click="showDesktop()"></button>
  </div>
</template>
