import { reactive } from 'vue'
import { closeWindow } from './store'

let seq = 1
const makeTab = (url = 'about:tabs') => ({ id: seq++, url, title: '新选项卡', back: [], fwd: [] })

// 每个浏览器窗口自己的标签页，挂在窗口对象上，标题栏和页面共用。
export function ensureTabs(win) {
  if (win.tabs) return
  win.tabs = [reactive(makeTab())]
  win.activeTab = win.tabs[0].id
}

export function switchTab(win, id) {
  win.activeTab = id
}

export function newTab(win) {
  const t = reactive(makeTab())
  win.tabs.push(t)
  win.activeTab = t.id
}

export function closeTab(win, id) {
  const i = win.tabs.findIndex((t) => t.id === id)
  if (i < 0) return
  win.tabs.splice(i, 1)
  if (!win.tabs.length) return closeWindow(win.id)
  if (win.activeTab === id) win.activeTab = win.tabs[Math.max(0, i - 1)].id
}
