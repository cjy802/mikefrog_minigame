<script setup>
import { ref, computed, watch, watchEffect } from 'vue'
import { ensureTabs } from '../desktop/tabs'
import { resolveUrl, pageInfo, HOME_URL, HIJACK_URL } from './sites'
import { game, isHijacked, onBrowserNavigate, setBrowserHoverUrl } from '../game/engine'
import AppIcon from '../components/AppIcon.vue'
import NavBtn from '../components/NavBtn.vue'

const props = defineProps({ win: Object })
ensureTabs(props.win)

const tab = computed(() => props.win.tabs.find((t) => t.id === props.win.activeTab))
const addr = ref('')
const loading = ref(false)
const reloadKey = ref(0)
const status = ref('完成')
let loadTimer

const info = computed(() => pageInfo(tab.value.url))
watchEffect(() => {
  const title = info.value.title
  if (tab.value) tab.value.title = title
  props.win.title = `${title} - Windows Internet Explorer`
})
watch(
  () => tab.value.url,
  (url) => (addr.value = url),
  { immediate: true }
)

function loadingFor(url) {
  clearTimeout(loadTimer)
  loading.value = false
  status.value = `正在等待 ${url}…`
  requestAnimationFrame(() => (loading.value = true))
  loadTimer = setTimeout(() => {
    loading.value = false
    status.value = '完成'
  }, 460)
}

function nav(url) {
  const t = tab.value
  if (url === t.url) return
  setBrowserHoverUrl('')
  t.back.push(t.url)
  t.fwd = []
  t.url = url
  loadingFor(url)
  onBrowserNavigate(url)
}
function refresh() {
  setBrowserHoverUrl('')
  reloadKey.value++
  loadingFor(tab.value.url)
}
function step(d) {
  const t = tab.value
  const from = d < 0 ? t.back : t.fwd
  const url = from.pop()
  if (!url) return
  ;(d < 0 ? t.fwd : t.back).push(t.url)
  t.url = url
  loadingFor(url)
}
const submit = () => nav(resolveUrl(addr.value))
</script>

<template>
  <div class="brw">
    <div class="brw-bar">
      <div class="brw-nav-pill">
        <NavBtn dir="back" :size="27" :disabled="!tab.back.length" @click="step(-1)" />
        <NavBtn dir="fwd" :size="23" :disabled="!tab.fwd.length" @click="step(1)" />
      </div>

      <form class="brw-addr" @submit.prevent="submit">
        <span v-if="info.props.site" class="addr-fav" :style="{ background: info.props.site.color }">
          <AppIcon :name="info.props.site.glyph" :size="11" />
        </span>
        <AppIcon v-else name="ie" :size="15" />
        <input v-model="addr" spellcheck="false" autocomplete="off" :title="tab.url" @focus="$event.target.select()" />
        <span class="brw-addr-sep"></span>
        <button type="button" class="brw-addr-btn" title="刷新 (F5)" @click="refresh">
          <AppIcon name="refresh" :size="14" />
        </button>
      </form>

      <div class="brw-right-tools">
        <button type="button" class="tool-btn" title="主页 (Alt+Home)" @click="nav(isHijacked ? HIJACK_URL : HOME_URL)">
          <AppIcon name="home" :size="16" />
        </button>
        <button type="button" class="tool-btn" title="查看收藏夹、源和历史记录" disabled>
          <AppIcon name="star" :size="16" />
        </button>
        <button type="button" class="tool-btn" title="工具" disabled>
          <AppIcon name="gear" :size="16" />
        </button>
      </div>
      <div class="brw-progress" :class="{ on: loading }"></div>
    </div>

    <div class="brw-client">
      <div class="brw-page has-scrollbar">
        <component :is="info.comp" :key="tab.id + ':' + tab.url + ':' + reloadKey" v-bind="info.props" :go="nav" />
      </div>

      <div class="brw-status">
        <span class="brw-st-msg" :class="{ leak: !!game.browserHoverUrl }">{{ game.browserHoverUrl || status }}</span>
        <span class="brw-st-pane"><AppIcon name="network" :size="14" /> Internet | 保护模式: 启用</span>
        <span class="brw-st-pane zoom">100%</span>
      </div>
    </div>
  </div>
</template>

<style>
/* IE9 顶部透明，透出窗口 Aero 玻璃边框（修复之前写死 background: #fff 遮住玻璃的 bug） */
.brw {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: transparent;
}
.brw-bar {
  flex: none;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 2px 7px;
  position: relative;
}
.brw-nav-pill {
  flex: none;
  display: flex;
  align-items: center;
  gap: 3px;
}
.brw-addr {
  flex: 1 1 auto;
  min-width: 0;
  height: 24px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 0 2px 0 6px;
  border: 1px solid rgba(30, 56, 86, 0.58);
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow:
    inset 0 1px 2px rgba(0, 0, 0, 0.1),
    0 0 0 1px rgba(255, 255, 255, 0.48);
}
.brw-addr:focus-within {
  background: #fff;
  border-color: #2f72b0;
}
.addr-fav {
  flex: none;
  width: 15px;
  height: 15px;
  border-radius: 3px;
  display: grid;
  place-items: center;
}
.win7 .brw-addr input {
  flex: 1;
  min-width: 0;
  height: 20px;
  border: 0;
  outline: 0;
  background: transparent;
  color: #000;
  font: 9pt var(--w7-font);
  padding: 0;
}
.brw-addr-sep {
  width: 1px;
  height: 16px;
  background: #cfdbe6;
}
.win7 .brw-addr button.brw-addr-btn,
.win7 .brw-addr button.brw-addr-btn:not(:disabled):not(:hover) {
  flex: none;
  width: 22px;
  height: 20px;
  min-width: 0;
  min-height: 0;
  padding: 0;
  border: 1px solid transparent;
  border-radius: 2px;
  background: none;
  box-shadow: none;
  display: grid;
  place-items: center;
  transition: none;
}
.win7 .brw-addr-btn::before,
.win7 .brw-addr-btn::after {
  content: none;
}
.win7 .brw-addr-btn:hover {
  background: linear-gradient(180deg, #f3f9ff, #d3e9fc 48%, #b9dcf9 52%, #d3ebfd);
  border-color: #7da2ce;
}
.brw-right-tools {
  flex: none;
  display: flex;
  align-items: center;
  gap: 2px;
}
.brw-progress {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 3px;
  background: linear-gradient(90deg, #1fa138, #86e968);
  transform: scaleX(0);
  transform-origin: left;
  z-index: 3;
}
.brw-progress.on {
  animation: brw-load 0.46s linear forwards;
}
@keyframes brw-load {
  to {
    transform: scaleX(1);
  }
}
/* 网页内容与状态栏：与 Aero 玻璃边框分界清晰 */
.brw-client {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(30, 52, 78, 0.62);
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.56);
  background: #fff;
}
.brw-page {
  flex: 1 1 auto;
  min-height: 0;
  overflow: auto;
  background: #fff;
}
.brw-page > * {
  min-height: 100%;
}
.brw-status {
  flex: none;
  height: 22px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  background: linear-gradient(180deg, #f5f7fa, #eaeff5);
  border-top: 1px solid #c9d2dc;
  color: #333;
  font-size: 8.5pt;
}
.brw-st-msg {
  flex: 1;
  min-width: 0;
  padding: 0 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.brw-st-msg.leak {
  color: #4b5563;
  font-family: Consolas, 'Courier New', monospace;
}
.brw-st-pane {
  flex: none;
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 0 10px;
  height: 100%;
  border-left: 1px solid #d0d7e0;
  box-shadow: inset 1px 0 0 #fff;
  color: #334;
}
.brw-st-pane.zoom {
  padding: 0 12px;
}
</style>
