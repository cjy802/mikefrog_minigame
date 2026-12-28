<script setup>
import { ref, computed, watch, watchEffect } from 'vue'
import { openApp, openNode, showMenu, closeWindow } from '../desktop/store'
import {
  ROOT,
  byId,
  childrenOf,
  pathChain,
  TYPE_NAMES,
  iconOf,
  formatSize,
  formatTime,
  recycle,
  restoreNode,
  emptyRecycle,
  addFolder,
  removeNode,
  SPECIAL,
} from '../desktop/vfs'
import AppIcon from '../components/AppIcon.vue'
import NavBtn from '../components/NavBtn.vue'

const props = defineProps({ win: Object })

const loc = ref(props.win.props.loc ?? SPECIAL.user.id) // 节点 id，或 'computer' / 'recycle' / 'network'
const back = ref([])
const fwd = ref([])
const selected = ref(null)
const sort = ref({ key: 'name', dir: 1 })
const q = ref('')
const closed = ref(new Set())
const refreshing = ref(false)
const userView = ref(null) // null 表示按 Win7 默认：计算机用平铺(带容量条)，普通文件夹用详细信息
const showNav = ref(true)
const showDetails = ref(true)

const node = computed(() => (typeof loc.value === 'number' ? byId.get(loc.value) : null))
const isComputer = computed(() => loc.value === 'computer')
const isRecycle = computed(() => loc.value === 'recycle')
const isNetwork = computed(() => loc.value === 'network')
const isFolder = computed(() => !isComputer.value && !isRecycle.value && !isNetwork.value)
const view = computed(() => userView.value ?? (isComputer.value ? 'tiles' : 'details'))
const crumbs = computed(() => (node.value ? pathChain(node.value) : []))
const where = computed(() => (isComputer.value ? '计算机' : isRecycle.value ? '回收站' : isNetwork.value ? '网络' : node.value.name))
const curIcon = computed(() =>
  isComputer.value ? 'computer' : isRecycle.value ? (recycle.items.length ? 'recycle-full' : 'recycle') : isNetwork.value ? 'network' : iconOf(node.value)
)

watchEffect(() => {
  props.win.title = where.value
  props.win.icon = curIcon.value
})
watch(loc, () => {
  selected.value = null
  q.value = ''
})

const isDir = (n) => n.type === 'folder' || n.type === 'drive'

const items = computed(() => {
  let list = isComputer.value ? ROOT.children : isRecycle.value ? recycle.items.map((e) => e.node) : childrenOf(loc.value)
  const k = q.value.trim().toLowerCase()
  if (k) list = list.filter((n) => n.name.toLowerCase().includes(k))
  const { key, dir } = sort.value
  const val = (n) =>
    key === 'mtime'
      ? n.mtime
      : key === 'size'
        ? n.size
        : key === 'type'
          ? TYPE_NAMES[n.type]
          : key === 'total' || key === 'free'
            ? parseFloat(n[key])
            : n.name
  return [...list].sort((a, b) => {
    if (isDir(a) !== isDir(b)) return isDir(a) ? -1 : 1
    const va = val(a)
    const vb = val(b)
    return (typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb), 'zh')) * dir
  })
})
const selectedNode = computed(() => items.value.find((n) => n.id === selected.value))

const cols = computed(() =>
  isComputer.value
    ? [
        { key: 'name', label: '名称' },
        { key: 'type', label: '类型' },
        { key: 'total', label: '总大小' },
        { key: 'free', label: '可用空间' },
      ]
    : [
        { key: 'name', label: '名称' },
        { key: 'mtime', label: '修改日期' },
        { key: 'type', label: '类型' },
        { key: 'size', label: '大小' },
      ]
)
const cellsOf = (n) =>
  isComputer.value
    ? [TYPE_NAMES.drive, n.total, n.free]
    : [formatTime(n.mtime), TYPE_NAMES[n.type], n.type === 'folder' ? '' : formatSize(n.size)]

function sortBy(key) {
  sort.value = sort.value.key === key ? { key, dir: -sort.value.dir } : { key, dir: 1 }
}

// ---------- 导航 ----------
function go(to) {
  if (to === loc.value) return
  back.value.push(loc.value)
  fwd.value = []
  loc.value = to
}
function goBack() {
  const t = back.value.pop()
  if (t != null) {
    fwd.value.push(loc.value)
    loc.value = t
  }
}
function goFwd() {
  const t = fwd.value.pop()
  if (t != null) {
    back.value.push(loc.value)
    loc.value = t
  }
}
function refresh() {
  refreshing.value = true
  setTimeout(() => (refreshing.value = false), 130)
}

function open(n) {
  if (isRecycle.value) return
  if (isDir(n)) return go(n.id)
  openNode(n)
}
function onKey(e) {
  const n = selectedNode.value
  if (!n) return
  if (e.key === 'Enter') open(n)
  else if (e.key === 'Delete' && !isRecycle.value && !isComputer.value) {
    removeNode(n.id)
    selected.value = null
  }
}

// ---------- 导航窗格 ----------
const nav = computed(() => [
  {
    title: '收藏夹',
    icon: 'favorites',
    items: [
      { name: '桌面', icon: 'folder-desktop', to: SPECIAL.desktop.id },
      { name: '下载', icon: 'folder-downloads', to: SPECIAL.downloads.id },
    ],
  },
  {
    title: '库',
    icon: 'explorer',
    items: [
      { name: '文档', icon: 'lib-documents', to: SPECIAL.documents.id },
      { name: '图片', icon: 'lib-pictures', to: SPECIAL.pictures.id },
      { name: '音乐', icon: 'lib-music', to: SPECIAL.music.id },
    ],
  },
  {
    title: '计算机',
    icon: 'computer',
    to: 'computer',
    items: [
      ...ROOT.children.map((d) => ({ name: d.name, icon: iconOf(d), to: d.id })),
      { name: '回收站', icon: recycle.items.length ? 'recycle-full' : 'recycle', to: 'recycle' },
    ],
  },
])
function toggle(title) {
  const s = new Set(closed.value)
  s.has(title) ? s.delete(title) : s.add(title)
  closed.value = s
}

// ---------- 命令栏 ----------
function cmdMenu(e, menuItems) {
  const r = e.currentTarget.getBoundingClientRect()
  showMenu(r.left, r.bottom + 1, menuItems)
}
const orgItems = () => [
  { label: '剪切', hint: 'Ctrl+X', disabled: true },
  { label: '复制', hint: 'Ctrl+C', disabled: true },
  { label: '粘贴', hint: 'Ctrl+V', disabled: true },
  { label: '撤消', hint: 'Ctrl+Z', disabled: true },
  { divider: true },
  {
    label: '布局',
    children: [
      { label: '菜单栏', disabled: true },
      { label: '导航窗格', checked: showNav.value, action: () => (showNav.value = !showNav.value) },
      { label: '详细信息窗格', checked: showDetails.value, action: () => (showDetails.value = !showDetails.value) },
      { label: '预览窗格', disabled: true },
    ],
  },
  { divider: true },
  { label: '新建窗口', action: () => openApp('explorer', { loc: loc.value }) },
  { label: '关闭', action: () => closeWindow(props.win.id) },
]
const viewItems = () => [
  { label: '大图标', checked: view.value === 'icons', action: () => (userView.value = 'icons') },
  { label: '平铺', checked: view.value === 'tiles', action: () => (userView.value = 'tiles') },
  { label: '列表', checked: view.value === 'list', action: () => (userView.value = 'list') },
  { label: '详细信息', checked: view.value === 'details', action: () => (userView.value = 'details') },
]

function newFolder() {
  selected.value = addFolder(loc.value).id
}
function rowMenu(e, n) {
  selected.value = n.id
  showMenu(
    e.clientX,
    e.clientY,
    [
      { label: '打开(O)', icon: iconOf(n), bold: true, action: () => open(n), disabled: isRecycle.value },
      isRecycle.value ? { label: '还原(R)', action: () => restoreSel() } : null,
      !isRecycle.value && !isComputer.value ? { label: '删除(D)', action: () => removeNode(n.id) } : null,
      { divider: true },
      { label: '属性(R)', disabled: true },
    ].filter(Boolean)
  )
}
function restoreSel() {
  const entry = recycle.items.find((e) => e.node.id === selected.value)
  if (entry) restoreNode(entry)
  selected.value = null
}

// ---------- 详细信息窗格 ----------
const detail = computed(() => {
  if (selectedNode.value) return selectedNode.value
  if (!isComputer.value && !isRecycle.value && !q.value && node.value) return node.value
  return null
})
</script>

<template>
  <div class="exp" tabindex="0" @keydown="onKey" @contextmenu.prevent>
    <!-- 顶部导航/地址/搜索栏：直接透出 Win7 Aero 玻璃框架 -->
    <div class="exp-toolbar">
      <div class="exp-nav-group">
        <NavBtn dir="back" :size="25" :disabled="!back.length" @click="goBack" />
        <NavBtn dir="fwd" :size="25" :disabled="!fwd.length" @click="goFwd" />
        <span class="exp-recent-arrow" title="最近访问的位置"></span>
      </div>

      <div class="exp-addr">
        <AppIcon :name="curIcon" :size="16" class="addr-cur-ico" />
        <span v-if="isFolder" class="crumb" @click="go('computer')">计算机</span>
        <template v-for="(c, i) in crumbs" :key="c.id">
          <span class="crumb-sep"></span>
          <span v-if="i < crumbs.length - 1" class="crumb" @click="go(c.id)">
            <span class="crumb-name">{{ c.name }}</span>
          </span>
          <span v-else class="crumb cur"><span class="crumb-name">{{ c.name }}</span></span>
        </template>
        <span v-if="isComputer" class="crumb cur">计算机</span>
        <span v-if="isRecycle" class="crumb cur">回收站</span>
        <span v-if="isNetwork" class="crumb cur">网络</span>
        <span class="addr-fill"></span>
        <span class="addr-drop" title="以前的位置"></span>
        <span class="addr-sep"></span>
        <button type="button" class="addr-refresh" title="刷新 (F5)" @click="refresh">
          <AppIcon name="refresh" :size="14" />
        </button>
      </div>

      <label class="exp-search-box">
        <input v-model="q" type="text" :placeholder="`搜索 ${where}`" spellcheck="false" />
        <span class="exp-search-ico" aria-hidden="true">
          <svg width="14" height="14" viewBox="0 0 16 16">
            <circle cx="9.6" cy="6.2" r="4.3" fill="none" stroke="#2568a8" stroke-width="1.6" />
            <path d="M6.4 9.5L2.2 13.7" stroke="#2568a8" stroke-width="1.8" stroke-linecap="round" />
          </svg>
        </span>
      </label>
    </div>

    <!-- 客户区（命令栏 + 导航窗格 + 文件列表 + 详细信息窗格） -->
    <div class="exp-client">
      <div class="exp-cmd">
        <button type="button" class="cmd-btn" @click="cmdMenu($event, orgItems())">
          <span>组织</span><span class="cmd-arrow"></span>
        </button>
        <template v-if="isRecycle">
          <button type="button" class="cmd-btn" :disabled="!items.length" @click="emptyRecycle">清空回收站</button>
          <button type="button" class="cmd-btn" :disabled="!selectedNode" @click="restoreSel">还原此项目</button>
        </template>
        <template v-else-if="isComputer">
          <button type="button" class="cmd-btn" disabled>系统属性</button>
          <button type="button" class="cmd-btn" disabled>卸载或更改程序</button>
          <button type="button" class="cmd-btn" disabled>打开控制面板</button>
        </template>
        <template v-else-if="isFolder">
          <button type="button" class="cmd-btn" disabled><span>包含到库中</span><span class="cmd-arrow"></span></button>
          <button type="button" class="cmd-btn" @click="newFolder"><AppIcon name="folder-new" :size="16" /><span>新建文件夹</span></button>
        </template>
        <span class="cmd-fill"></span>
        <button type="button" class="cmd-btn icon-only" title="更改视图" @click="cmdMenu($event, viewItems())">
          <AppIcon name="view" :size="16" /><span class="cmd-arrow"></span>
        </button>
        <button type="button" class="cmd-btn icon-only" title="显示预览窗格" disabled>
          <AppIcon name="preview" :size="16" />
        </button>
        <button type="button" class="cmd-btn icon-only" title="获取帮助" disabled>
          <AppIcon name="help" :size="16" />
        </button>
      </div>

      <div class="exp-main">
        <div v-if="showNav" class="exp-navpane has-scrollbar">
          <template v-for="sec in nav" :key="sec.title">
            <div class="np-head" :class="{ cur: sec.to && sec.to === loc }" @click="sec.to ? go(sec.to) : toggle(sec.title)">
              <span class="np-tri" :class="{ closed: closed.has(sec.title) }" @click.stop="toggle(sec.title)"></span>
              <AppIcon :name="sec.icon" :size="16" />
              <span>{{ sec.title }}</span>
            </div>
            <template v-if="!closed.has(sec.title)">
              <div v-for="it in sec.items" :key="it.to" class="np-item" :class="{ cur: it.to === loc }" @click="go(it.to)">
                <AppIcon :name="it.icon" :size="16" /><span>{{ it.name }}</span>
              </div>
            </template>
          </template>
          <div class="np-head" :class="{ cur: isNetwork }" @click="go('network')">
            <span class="np-tri closed"></span>
            <AppIcon name="network" :size="16" />
            <span>网络</span>
          </div>
        </div>

        <div class="exp-list has-scrollbar" :class="{ dim: refreshing }" @click.self="selected = null">
          <!-- Win7 计算机默认视图：硬盘驱动器分组 + 蓝绿容量进度条 -->
          <div v-if="view === 'tiles' && items.length" class="exp-tiles-wrap">
            <div v-if="isComputer" class="tile-group-head">
              <span class="tile-group-tri"></span>
              <span class="tile-group-title">硬盘驱动器 ({{ items.length }})</span>
              <span class="tile-group-line"></span>
            </div>
            <div class="exp-tiles">
              <div
                v-for="n in items"
                :key="n.id"
                class="tile"
                :class="{ sel: selected === n.id }"
                @click="selected = n.id"
                @dblclick="open(n)"
                @contextmenu.prevent="rowMenu($event, n)"
              >
                <AppIcon :name="iconOf(n)" :size="48" />
                <div class="tile-info">
                  <div class="tile-name">{{ n.name }}</div>
                  <template v-if="n.type === 'drive'">
                    <div class="drive-meter">
                      <div class="drive-fill" :style="{ width: `${n.usedPct ?? 45}%` }"></div>
                    </div>
                    <div class="tile-sub">{{ n.free }} 可用，共 {{ n.total }}</div>
                  </template>
                  <template v-else>
                    <div class="tile-sub">{{ TYPE_NAMES[n.type] }}</div>
                    <div v-if="n.type !== 'folder'" class="tile-sub">{{ formatSize(n.size) }}</div>
                  </template>
                </div>
              </div>
            </div>
          </div>

          <table v-else-if="view === 'details' && items.length">
            <colgroup>
              <col />
              <col style="width: 148px" />
              <col :style="{ width: isComputer ? '120px' : '195px' }" />
              <col :style="{ width: isComputer ? '110px' : '90px' }" />
            </colgroup>
            <thead>
              <tr>
                <th
                  v-for="c in cols"
                  :key="c.key"
                  :class="{ highlighted: sort.key === c.key, indicator: sort.key === c.key, up: sort.key === c.key && sort.dir < 0 }"
                  @click="sortBy(c.key)"
                >
                  {{ c.label }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="n in items"
                :key="n.id"
                :class="{ highlighted: selected === n.id }"
                @click="selected = n.id"
                @dblclick="open(n)"
                @contextmenu.prevent="rowMenu($event, n)"
              >
                <td><AppIcon :name="iconOf(n)" :size="16" class="row-ico" />{{ n.name }}</td>
                <td v-for="(v, i) in cellsOf(n)" :key="i" class="muted-cell">{{ v }}</td>
              </tr>
            </tbody>
          </table>

          <div v-else-if="view === 'icons' && items.length" class="exp-icons">
            <div
              v-for="n in items"
              :key="n.id"
              class="icn"
              :class="{ sel: selected === n.id }"
              @click="selected = n.id"
              @dblclick="open(n)"
              @contextmenu.prevent="rowMenu($event, n)"
            >
              <AppIcon :name="iconOf(n)" :size="48" />
              <span class="icn-name">{{ n.name }}</span>
            </div>
          </div>

          <div v-else-if="view === 'list' && items.length" class="exp-listview">
            <div
              v-for="n in items"
              :key="n.id"
              class="lst"
              :class="{ sel: selected === n.id }"
              @click="selected = n.id"
              @dblclick="open(n)"
              @contextmenu.prevent="rowMenu($event, n)"
            >
              <AppIcon :name="iconOf(n)" :size="16" /><span class="lst-name">{{ n.name }}</span>
            </div>
          </div>

          <div v-else-if="isRecycle" class="exp-empty big">
            <AppIcon name="recycle" :size="88" />
            <span>回收站为空。</span>
          </div>
          <div v-else class="exp-empty">
            {{ q ? '没有与搜索条件匹配的项目。' : isNetwork ? '网络发现已关闭，看不到网络计算机和设备。' : '此文件夹为空。' }}
          </div>
        </div>
      </div>

      <!-- 底部 Win7 标志性淡蓝光泽详细信息窗格 -->
      <div v-if="showDetails" class="exp-details">
        <AppIcon :name="detail ? iconOf(detail) : curIcon" :size="48" class="dt-ico-img" />
        <div class="dt-text">
          <template v-if="detail">
            <div class="dt-name">{{ detail.name }}</div>
            <div class="dt-meta">
              <span><b>类型:</b> {{ TYPE_NAMES[detail.type] }}</span>
              <span v-if="detail.fs"><b>文件系统:</b> {{ detail.fs }}</span>
              <span v-else><b>修改日期:</b> {{ formatTime(detail.mtime) }}</span>
              <span v-if="detail.fs"><b>可用空间:</b> {{ detail.free }}</span>
              <span v-if="detail.fs"><b>总大小:</b> {{ detail.total }}</span>
              <span v-else-if="detail.type !== 'folder'"><b>大小:</b> {{ formatSize(detail.size) }}</span>
            </div>
          </template>
          <template v-else>
            <div class="dt-name">{{ where }}</div>
            <div class="dt-meta">
              <span>{{ items.length }} 个项目</span>
              <span v-if="isComputer"><b>工作组:</b> WORKGROUP</span>
              <span v-if="isComputer"><b>内存:</b> 4.00 GB</span>
            </div>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
/* 资源管理器：顶部导航/地址/搜索栏真正透明，透出 Aero 玻璃边框 */
.exp {
  flex: 1 1 auto;
  min-height: 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: transparent;
  outline: none;
}
.exp-toolbar {
  flex: none;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 2px 7px;
}
.exp-nav-group {
  flex: none;
  display: flex;
  align-items: center;
  gap: 4px;
  padding-right: 2px;
}
.exp-recent-arrow {
  width: 0;
  height: 0;
  margin-left: 1px;
  border: 3.5px solid transparent;
  border-top-color: rgba(24, 48, 76, 0.72);
  margin-top: 4px;
}

/* Win7 玻璃内嵌地址栏（图标 + 面包屑 + 下拉 + 刷新全部一体化） */
.exp-addr {
  flex: 1 1 auto;
  min-width: 0;
  height: 24px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  padding: 0 1px 0 5px;
  position: relative;
  border: 1px solid rgba(30, 56, 86, 0.58);
  border-radius: 2px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(244, 249, 254, 0.86));
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.9),
    0 0 0 1px rgba(255, 255, 255, 0.45);
  overflow: hidden;
}
.addr-cur-ico {
  margin-right: 3px;
}
.crumb {
  display: flex;
  align-items: center;
  min-width: 0;
  height: 20px;
  padding: 0 6px;
  border: 1px solid transparent;
  border-radius: 2px;
  white-space: nowrap;
  overflow: hidden;
  color: #111;
}
.crumb-name {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
}
.crumb:hover {
  background: linear-gradient(180deg, #f3f9ff, #d6ecfe 48%, #c0e0fc 52%, #d8eefe);
  border-color: #7da2ce;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.72);
}
.crumb-sep {
  flex: none;
  width: 0;
  height: 0;
  border: 3.5px solid transparent;
  border-left-color: #465d75;
  margin: 0 1px 0 3px;
}
.addr-fill {
  flex: 1;
}
.addr-drop {
  flex: none;
  width: 16px;
  height: 20px;
  position: relative;
}
.addr-drop::after {
  content: '';
  position: absolute;
  left: 5px;
  top: 8px;
  border: 3.5px solid transparent;
  border-top-color: #3d546b;
}
.addr-sep {
  flex: none;
  width: 1px;
  height: 18px;
  background: #cdd8e4;
}
.win7 .exp-addr button.addr-refresh,
.win7 .exp-addr button.addr-refresh:not(:disabled):not(:hover) {
  flex: none;
  width: 22px;
  height: 20px;
  min-width: 0;
  min-height: 0;
  padding: 0;
  border: 1px solid transparent;
  border-radius: 1px;
  background: none;
  box-shadow: none;
  display: grid;
  place-items: center;
  transition: none;
}
.win7 .addr-refresh::before,
.win7 .addr-refresh::after {
  content: none;
}
.win7 .addr-refresh:hover {
  background: linear-gradient(180deg, #f3f9ff, #d3e9fc 48%, #b9dcf9 52%, #d3ebfd);
  border-color: #7da2ce;
}

/* Win7 玻璃搜索框（无笨重 3D 按钮，简洁蓝色放大镜嵌在右侧） */
.exp-search-box {
  flex: none;
  width: 206px;
  height: 24px;
  box-sizing: border-box;
  position: relative;
  display: flex;
  align-items: center;
  border: 1px solid rgba(30, 56, 86, 0.58);
  border-radius: 2px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(244, 249, 254, 0.86));
  box-shadow:
    inset 0 1px 2px rgba(0, 0, 0, 0.08),
    0 0 0 1px rgba(255, 255, 255, 0.45);
}
.exp-search-box:focus-within {
  background: #fff;
  border-color: #2f72b0;
}
.win7 .exp-search-box input {
  flex: 1;
  min-width: 0;
  height: 100%;
  border: 0;
  outline: 0;
  background: transparent;
  padding: 0 24px 0 7px;
  font: var(--w7-font);
  color: #000;
}
.exp-search-box input::placeholder {
  color: #5b6d80;
  font-style: italic;
}
.exp-search-ico {
  position: absolute;
  right: 6px;
  display: grid;
  place-items: center;
  pointer-events: none;
}

/* 客户区：命令栏 + 导航窗格 + 内容 + 详细信息窗格 */
.exp-client {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(30, 52, 78, 0.62);
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.56);
  background: #fff;
}

/* 真实 Windows 7 淡蓝光泽命令栏（覆盖 7.css 按钮样式，扁平无框，悬停浮现玻璃胶囊） */
.exp-cmd {
  flex: none;
  height: 31px;
  display: flex;
  align-items: center;
  gap: 2px;
  padding: 0 6px;
  background: linear-gradient(180deg, #f5f8fd 0%, #e7f0fa 46%, #dbe7f6 50%, #e6f0fb 100%);
  border-bottom: 1px solid #c0d0e3;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}
.win7 .exp-cmd button.cmd-btn,
.win7 .exp-cmd button.cmd-btn:not(:disabled):not(:hover),
.win7 .exp-cmd button.cmd-btn:disabled {
  flex: none;
  min-width: 0;
  min-height: 0;
  height: 24px;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: 3px;
  background: none;
  box-shadow: none;
  color: #1e395b;
  font: var(--w7-font);
  display: flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
  transition: none;
}
.win7 .exp-cmd .cmd-btn::before,
.win7 .exp-cmd .cmd-btn::after {
  content: none;
}
.win7 .exp-cmd .cmd-btn.icon-only {
  padding: 0 6px;
}
.win7 .exp-cmd .cmd-btn:not(:disabled):hover {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.85), rgba(215, 236, 254, 0.85) 48%, rgba(188, 222, 251, 0.9) 52%, rgba(216, 238, 255, 0.9));
  border-color: #8ab4dc;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.85);
}
.win7 .exp-cmd .cmd-btn:not(:disabled):active {
  background: linear-gradient(180deg, #d0e7fb, #b2d7f8);
  border-color: #6a99c6;
}
.win7 .exp-cmd .cmd-btn:disabled {
  background: none;
  border-color: transparent;
  color: #7d8fa3;
  opacity: 0.72;
}
.cmd-arrow {
  width: 0;
  height: 0;
  border: 3.5px solid transparent;
  border-top-color: #2b4c70;
  margin-top: 4px;
}
.cmd-fill {
  flex: 1;
}

.exp-main {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
}
.exp-navpane {
  flex: none;
  width: 186px;
  overflow-y: auto;
  padding: 6px 4px;
  background: #fff;
  border-right: 1px solid #d7e0ea;
}
.np-head {
  display: flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding: 0 6px;
  border: 1px solid transparent;
  border-radius: 2px;
  color: #1e395b;
  white-space: nowrap;
}
.np-head:hover {
  background: linear-gradient(180deg, #fafdff, #e8f4fe);
  border-color: #b8d6fb;
}
/* Win7 经典旋转角三角：展开为实心深蓝右下三角，收起为空心向右箭头 */
.np-tri {
  flex: none;
  width: 10px;
  height: 10px;
  position: relative;
}
.np-tri::after {
  content: '';
  position: absolute;
  left: 2px;
  top: 2px;
  width: 0;
  height: 0;
  border: 4px solid transparent;
  border-right-color: #465a6e;
  border-bottom-color: #465a6e;
}
.np-tri.closed::after {
  left: 3px;
  top: 1px;
  border: 4px solid transparent;
  border-left-color: #8b9bae;
}
.np-item {
  display: flex;
  align-items: center;
  gap: 6px;
  height: 22px;
  padding: 0 6px 0 24px;
  border: 1px solid transparent;
  border-radius: 2px;
  white-space: nowrap;
  color: #111;
}
.np-item:hover {
  background: linear-gradient(180deg, #fafdff, #e8f4fe);
  border-color: #b8d6fb;
}
.np-item.cur,
.np-head.cur {
  background: linear-gradient(180deg, #dcebfc, #c1dcfc);
  border-color: #7da2ce;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.55);
}

.exp-list {
  flex: 1 1 auto;
  min-width: 0;
  overflow: auto;
  background: #fff;
  transition: opacity 0.12s;
}
.exp-list.dim {
  opacity: 0.45;
}
.exp-list table {
  width: 100%;
  min-width: 560px;
  border: 0;
}
.exp-list table > thead > tr > * {
  background: linear-gradient(180deg, #ffffff 0%, #f8fafd 48%, #edf2f8 52%, #f4f7fb 100%);
  border-top: 0;
  border-bottom: 1px solid #d5dfe9;
  border-left: 0;
  border-right: 1px solid #e1e8f0;
  color: #4a607a;
  height: 24px;
}
.exp-list table > tbody > tr > td {
  height: 21px;
  padding: 1px 8px;
  border-right: 0;
}
.exp-list table > tbody > tr > td.muted-cell {
  color: #556677;
}
.exp-list tbody tr:not(.highlighted):hover {
  background: linear-gradient(180deg, #fafdff, #ebf5fe);
}
.exp-list tbody tr.highlighted {
  background: linear-gradient(180deg, #dcebfc, #c4e0fc);
  outline: 1px solid #7da2ce;
  outline-offset: -1px;
}
.row-ico {
  margin: 0 6px -3px 0;
}

/* Win7 计算机默认平铺视图（硬盘驱动器分组 + 蓝绿进度条） */
.exp-tiles-wrap {
  padding: 12px 16px;
}
.tile-group-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}
.tile-group-tri {
  width: 0;
  height: 0;
  border: 4px solid transparent;
  border-right-color: #1e395b;
  border-bottom-color: #1e395b;
}
.tile-group-title {
  color: #1e395b;
  font-size: 9.5pt;
  white-space: nowrap;
}
.tile-group-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, #ccd9e8, #e8eff7 85%, transparent);
}
.exp-tiles {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  padding-left: 10px;
}
.tile {
  width: 242px;
  padding: 7px 9px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 10px;
  border: 1px solid transparent;
  border-radius: 3px;
}
.tile:hover:not(.sel) {
  background: linear-gradient(180deg, #fafdff, #e8f4fe);
  border-color: #b8d6fb;
}
.tile.sel {
  background: linear-gradient(180deg, #dcebfc, #c1dcfc);
  border-color: #7da2ce;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.6);
}
.tile-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.tile-name {
  font-size: 9pt;
  color: #111;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.drive-meter {
  height: 14px;
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #b5bcc4;
  border-radius: 2px;
  background: linear-gradient(180deg, #f3f3f3 0%, #eaeaea 48%, #dfdfdf 52%, #e8e8e8 100%);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.72);
  overflow: hidden;
}
.drive-fill {
  height: 100%;
  background: linear-gradient(180deg, #62c2f0 0%, #2aa4df 46%, #1888c4 50%, #249dd9 100%);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.52);
}
.tile-sub {
  font-size: 8.5pt;
  color: #5c6c7c;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.exp-empty {
  padding: 36px 12px;
  text-align: center;
  color: #6b7b8c;
}
.exp-empty.big {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding-top: 84px;
}

/* 大图标视图 */
.exp-icons {
  display: flex;
  flex-wrap: wrap;
  align-content: flex-start;
  padding: 8px;
  gap: 2px;
}
.icn {
  width: 100px;
  height: 92px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding-top: 7px;
  box-sizing: border-box;
  border: 1px solid transparent;
  border-radius: 3px;
}
.icn:hover:not(.sel) {
  background: linear-gradient(180deg, #fafdff, #e8f4fe);
  border-color: #b8d6fb;
}
.icn.sel {
  background: linear-gradient(180deg, #dcebfc, #c1dcfc);
  border-color: #7da2ce;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.65);
}
.icn-name {
  font-size: 9pt;
  line-height: 14px;
  max-height: 28px;
  overflow: hidden;
  padding: 0 4px;
  text-align: center;
  overflow-wrap: anywhere;
}

/* 列表视图 */
.exp-listview {
  columns: 190px;
  column-gap: 0;
  padding: 6px 4px;
}
.lst {
  display: flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding: 0 6px;
  break-inside: avoid;
  border: 1px solid transparent;
  border-radius: 2px;
}
.lst:hover:not(.sel) {
  background: linear-gradient(180deg, #fafdff, #e8f4fe);
  border-color: #b8d6fb;
}
.lst.sel {
  background: linear-gradient(180deg, #dcebfc, #c1dcfc);
  border-color: #7da2ce;
}
.lst-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 底部淡蓝波浪光泽详细信息窗格 */
.exp-details {
  flex: none;
  height: 68px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 8px 16px;
  border-top: 1px solid #b5c7dc;
  background: linear-gradient(180deg, #f3f7fc 0%, #e4edf8 46%, #d8e5f4 50%, #e2ecf7 100%);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}
.dt-ico-img {
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2));
}
.dt-text {
  flex: 1;
  min-width: 0;
}
.dt-name {
  font-size: 11pt;
  color: #162e4b;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.dt-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 26px;
  font-size: 8.5pt;
  color: #1e2d3d;
}
.dt-meta b {
  font-weight: 400;
  color: #5a6d82;
}
</style>
