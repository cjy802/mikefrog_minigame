import { markRaw } from 'vue'
import Explorer from '../apps/Explorer.vue'
import Notepad from '../apps/Notepad.vue'
import Browser from '../apps/Browser.vue'
import TaskManager from '../apps/TaskManager.vue'
import Dialog from '../apps/Dialog.vue'
import Installer from '../apps/Installer.vue'

// 可启动的程序。size 是初始尺寸，min 是最小尺寸；glassTop 表示地址栏那几行画在玻璃边框上（资源管理器、IE）。
export const APPS = {
  explorer: { id: 'explorer', name: '资源管理器', icon: 'explorer', size: [780, 520], min: [520, 340], glassTop: true, hideTitle: true, component: markRaw(Explorer) },
  browser: { id: 'browser', name: 'Internet Explorer', icon: 'ie', size: [854, 598], min: [560, 340], tabs: true, glassTop: true, component: markRaw(Browser) },
  notepad: { id: 'notepad', name: '记事本', icon: 'notepad', size: [600, 440], min: [380, 240], component: markRaw(Notepad) },
  taskmgr: { id: 'taskmgr', name: 'Windows 任务管理器', icon: 'taskmgr', size: [490, 500], min: [440, 420], single: true, component: markRaw(TaskManager) },
  installer: { id: 'installer', name: 'Voom 5.2.1 安装向导', icon: 'exe', size: [520, 460], min: [480, 400], single: true, fixed: true, component: markRaw(Installer) },
  dialog: { id: 'dialog', name: '', icon: 'dlg-info', size: [410, null], min: [380, 0], fixed: true, component: markRaw(Dialog) },
}

// 任务栏固定的程序，以及开始菜单里的程序。
export const PINNED = ['explorer', 'browser', 'notepad']
export const START_ITEMS = ['browser', 'explorer', 'notepad', 'taskmgr']
