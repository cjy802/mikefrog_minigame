import { reactive, computed } from 'vue'
import { APPS, PINNED } from './apps'
import { SPECIAL, ICON_OF, TYPE_NAMES, childrenOf, removeNode, recycle } from './vfs'
import { game, triggerTrap, removeJunkShortcut, completeReportOpened, switchNextWallpaper } from '../game/engine'

export const TASKBAR_H = 40

const clamp = (v, a, b) => Math.min(Math.max(v, a), b)
export const wait = (ms) => new Promise((r) => setTimeout(r, ms))

// 经典 2010s 紧凑 Win7 办公屏虚拟视口：在 1080p/2K/4K 大屏上自动等比放大，
// 让桌面和浏览器保持逼真紧凑的 ~1100×650 空间感，弹窗再也不会躲在空荡荡的远角！
function calcStage() {
  const iw = typeof innerWidth !== 'undefined' ? innerWidth : 1280
  const ih = typeof innerHeight !== 'undefined' ? innerHeight : 800
  const scale = clamp(Math.min(iw / 1100, ih / 650), 0.72, 2.4)
  return { w: Math.round(iw / scale), h: Math.round(ih / scale), scale }
}
export const stage = reactive(calcStage())
if (typeof window !== 'undefined') {
  window.addEventListener('resize', () => Object.assign(stage, calcStage()))
}
export function toStage(e) {
  return { x: e.clientX / stage.scale, y: e.clientY / stage.scale }
}

let zTop = 100
let seq = 1
let bootTimers = []

// 桌面的全部状态：开始界面、开机阶段、窗口、开始菜单、托盘弹层、右键菜单、贴边预览。
export const desk = reactive({
  phase: 'title', // title | boot | logon | desktop | shutdown | off
  phaseText: '',
  windows: [],
  activeId: null,
  startOpen: false,
  popup: null, // 'clock' | 'volume' | 'network' | 'action'
  menu: null, // { x, y, items }
  snapHint: null, // { x, y, w, h }
  iconPos: {}, // 桌面图标位置：key -> { col, row }
  volume: 67,
  muted: false,
})

export function openApp(appId, props = {}) {
  const app = APPS[appId]
  if (!app) return null
  closeChrome()
  if (app.single) {
    const exist = desk.windows.find((w) => w.appId === appId)
    if (exist) {
      Object.assign(exist.props, props)
      activateWindow(exist.id)
      return exist
    }
  }
  const vw = stage.w
  const vh = stage.h - TASKBAR_H
  const safeRight = vw >= 1060 ? 246 : 16
  const availW = Math.max(580, vw - safeRight)
  const w = Math.min(app.size[0], vw - 16)
  const h = app.size[1] == null ? null : Math.min(app.size[1], vh - 16)
  const n = desk.windows.length % 6
  const minY = game.desktopBar && vh - (h ?? 420) >= 42 ? 32 : 6
  const win = reactive({
    id: seq++,
    appId,
    icon: app.icon,
    title: props.title || app.name,
    state: 'normal', // normal | maximized | minimizing | minimized | restoring
    x: clamp(Math.round((availW - w) / 2) + (n - 1) * 18, 6, Math.max(6, vw - w - 6)),
    y: clamp(Math.round((vh - (h ?? 360)) / 2) + (n - 1) * 16, minY, Math.max(minY, vh - (h ?? 360) - 6)),
    w,
    h,
    z: ++zTop,
    props,
    saved: null, // 最大化前记住的还原尺寸
    beforeClose: null,
  })
  desk.windows.push(win)
  desk.activeId = win.id
  return win
}

export function openNode(node) {
  if (!node) return
  if (node.appAction === 'lookalike-trap') {
    triggerTrap('fake_lookalike_file')
    return
  }
  if (node.appAction === 'voom-installer') return openApp('installer')
  if (node.appAction === 'q4-report') {
    completeReportOpened()
    return ask({
      title: node.name,
      icon: 'info',
      text: 'Q4 季度财务报表核对结果',
      detail: '软件授权收入：¥ 336,200\n技术运维服务：¥ 150,000\n────────────────────\nQ4 最终总报价金额：¥ 486,200\n\n（请去星空邮箱回复王经理此报价金额！）',
      buttons: [{ label: '记住了', value: true }],
    })
  }
  if (node.type === 'folder' || node.type === 'drive') return openApp('explorer', { loc: node.id })
  if (node.type === 'txt') return openApp('notepad', { fileId: node.id })
  return ask({
    title: node.name,
    icon: 'warn',
    text: 'Windows 无法打开此类型的文件。',
    detail: `文件类型: ${TYPE_NAMES[node.type] ?? node.type}\n若要打开此文件，Windows 需要知道是哪个程序创建了它。`,
    buttons: [{ label: '取消', value: null }],
  })
}

export function activateWindow(id) {
  const win = desk.windows.find((w) => w.id === id)
  if (!win) return
  closeChrome()
  const isHidden = win.state === 'minimized' || win.state === 'minimizing'
  if (desk.activeId !== id || win.z < zTop || isHidden) {
    win.z = ++zTop
    desk.activeId = id
  }
  if (isHidden) win.state = 'restoring'
}

export function minimizeWindow(id) {
  const win = desk.windows.find((w) => w.id === id)
  if (!win || win.state !== 'normal' && win.state !== 'maximized') return
  win.state = 'minimizing'
  if (desk.activeId === id) {
    desk.activeId = null
    const top = desk.windows.filter((w) => w.id !== id && w.state === 'normal').sort((a, b) => b.z - a.z)[0]
    if (top) desk.activeId = top.id
  }
}

export function toggleMaximize(id) {
  const win = desk.windows.find((w) => w.id === id)
  if (!win) return
  if (win.state === 'maximized') {
    Object.assign(win, win.saved, { state: 'normal' })
  } else {
    win.saved = { x: win.x, y: win.y, w: win.w, h: win.h }
    win.state = 'maximized'
  }
}

export async function closeWindow(id) {
  const win = desk.windows.find((w) => w.id === id)
  if (!win || win.closing) return
  win.closing = true
  try {
    if (win.beforeClose && !(await win.beforeClose())) return
  } finally {
    win.closing = false
  }
  const i = desk.windows.indexOf(win)
  if (i >= 0) desk.windows.splice(i, 1)
  win.resolve?.(null)
  if (desk.activeId === id) {
    desk.activeId = null
    const top = desk.windows.filter((w) => w.state !== 'minimized').sort((a, b) => b.z - a.z)[0]
    if (top) desk.activeId = top.id
  }
}

// 显示桌面：全部最小化；再按一次还原。
let peek = []
export function showDesktop() {
  closeChrome()
  if (peek.length) {
    for (const w of peek) if (desk.windows.includes(w)) activateWindow(w.id)
    peek = []
    return
  }
  peek = desk.windows.filter((w) => w.state === 'normal' || w.state === 'maximized')
  for (const w of peek) minimizeWindow(w.id)
}

// 任务栏按钮：固定的程序在前，没固定的按打开顺序排在后面。
export const taskbarButtons = computed(() => {
  const wins = desk.windows.filter((w) => w.appId !== 'dialog')
  const used = new Set()
  const list = PINNED.map((appId) => {
    used.add(appId)
    return { appId, wins: wins.filter((w) => w.appId === appId) }
  })
  for (const w of wins) {
    if (used.has(w.appId)) continue
    used.add(w.appId)
    list.push({ appId: w.appId, wins: wins.filter((x) => x.appId === w.appId) })
  }
  return list
})

// Win7 风格的消息框，返回点中的那个按钮的 value。
export function ask({ title = '', text = '', detail = '', icon = 'info', buttons, input = null, value = '' } = {}) {
  const list = (buttons ?? [{ label: '确定', value: true }]).map((b) => (typeof b === 'string' ? { label: b, value: b } : b))
  return new Promise((resolve) => {
    const owner = desk.windows.find((w) => w.id === desk.activeId && w.state !== 'minimized')
    const width = APPS.dialog.size[0]
    const vw = stage.w
    const vh = stage.h - TASKBAR_H
    const cx = owner ? clamp(owner.x + owner.w / 2, width / 2 + 8, vw / 2) : vw / 2
    const cy = owner ? clamp(owner.y + owner.h / 2, 90, vh / 2) : vh / 2
    const win = reactive({
      id: seq++,
      appId: 'dialog',
      icon: `dlg-${icon}`,
      title,
      state: 'normal',
      x: Math.round(cx - width / 2),
      y: Math.round(cy - 80),
      w: width,
      h: null,
      z: ++zTop,
      props: { text, detail, icon, buttons: list, input, value },
      saved: null,
      beforeClose: null,
      resolve,
    })
    desk.windows.push(win)
    desk.activeId = win.id
  })
}

export function showMenu(x, y, items, up = false) {
  closeChrome()
  desk.menu = { x: x / stage.scale, y: y / stage.scale, items, up }
}

// 关掉开始菜单、托盘弹层、右键菜单这些“浮层”。
export function closeChrome() {
  desk.startOpen = false
  desk.popup = null
  desk.menu = null
}

// 桌面图标：三个固定的，加上“桌面”文件夹里的东西，以及中招后被流氓软件强塞的垃圾快捷方式。
export const deskIcons = computed(() => [
  { key: 'computer', name: '计算机', icon: 'computer', open: () => openApp('explorer', { loc: 'computer' }) },
  {
    key: 'recycle',
    name: '回收站',
    icon: recycle.items.length ? 'recycle-full' : 'recycle',
    open: () => openApp('explorer', { loc: 'recycle' }),
  },
  { key: 'browser', name: 'Internet Explorer', icon: 'ie', open: () => openApp('browser') },
  ...childrenOf(SPECIAL.desktop.id).map((n) => ({ key: 'n' + n.id, name: n.name, icon: ICON_OF[n.type], node: n, open: () => openNode(n) })),
  ...game.junkShortcuts.map((j) => ({
    key: j.key,
    name: j.name,
    icon: j.icon,
    junk: true,
    open: () => {
      if (j.adwareId === 'xiaoniao') {
        game.xiaoniaoWidgetHidden = false
        switchNextWallpaper(true)
      }
      triggerTrap(j.trapId)
    },
  })),
])

export const ICON_GRID = { w: 82, h: 92, x: 8, y: 6 }
const gridCols = () => Math.max(1, Math.floor((stage.w - ICON_GRID.x) / ICON_GRID.w))
const gridRows = () => Math.max(1, Math.floor((stage.h - TASKBAR_H - ICON_GRID.y) / ICON_GRID.h))
export function iconCell(key) {
  const taken = new Set(Object.values(desk.iconPos).map((p) => `${p.col},${p.row}`))
  if (!desk.iconPos[key]) {
    outer: for (let c = 0; c < gridCols(); c++) {
      for (let r = 0; r < gridRows(); r++) {
        if (!taken.has(`${c},${r}`)) {
          desk.iconPos[key] = { col: c, row: r }
          break outer
        }
      }
    }
  }
  return desk.iconPos[key]
}

export function deleteIcon(item) {
  if (item.junk) {
    removeJunkShortcut(item.key)
    delete desk.iconPos[item.key]
    return
  }
  if (!item.node) return
  removeNode(item.node.id)
  delete desk.iconPos[item.key]
}

export function shutdown(mode) {
  bootTimers.forEach(clearTimeout)
  bootTimers = []
  desk.windows.splice(0)
  desk.activeId = null
  peek = []
  closeChrome()
  if (mode === 'logoff') return boot()
  desk.phaseText = mode === 'restart' ? '正在重新启动…' : '正在关机…'
  desk.phase = 'shutdown'
  bootTimers.push(setTimeout(() => (desk.phase = 'off'), 2200))
}

export function boot() {
  bootTimers.forEach(clearTimeout)
  bootTimers = []
  desk.phase = 'boot'
  desk.phaseText = ''
  bootTimers.push(
    setTimeout(() => {
      desk.phase = 'logon'
      bootTimers.push(setTimeout(() => (desk.phase = 'desktop'), 1700))
    }, 2600)
  )
}

// 开机画面点一下就跳过（同时清掉未触发的旧定时器，免得把用户拉回欢迎页）。
export function skipBoot() {
  bootTimers.forEach(clearTimeout)
  bootTimers = []
  if (desk.phase === 'boot') {
    desk.phase = 'logon'
    bootTimers.push(setTimeout(() => (desk.phase = 'desktop'), 1700))
  } else if (desk.phase === 'logon') {
    desk.phase = 'desktop'
  }
}

export { clamp }
