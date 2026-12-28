<script setup>
import { ref, computed } from 'vue'
import { desk, stage, toStage, deskIcons, iconCell, deleteIcon, showMenu, closeChrome, ICON_GRID, TASKBAR_H, clamp } from '../desktop/store'
import { addFolder, addFile, uniqueName, SPECIAL } from '../desktop/vfs'
import AppIcon from './AppIcon.vue'
import { currentWallpaper } from '../game/engine'

const { w: CELL_W, h: CELL_H, x: PAD_X, y: PAD_Y } = ICON_GRID

const selected = ref(new Set())
const marquee = ref(null) // 框选矩形
const ghost = ref(null) // 拖动中的图标位置 { key, x, y }
const refreshing = ref(false)

const icons = computed(() => deskIcons.value.map((it) => ({ ...it, pos: iconCell(it.key) })))
const boxOf = (it) => ({ x: PAD_X + it.pos.col * CELL_W, y: PAD_Y + it.pos.row * CELL_H, w: CELL_W, h: CELL_H })
const hit = (a, m) => a.x < m.x + m.w && a.x + a.w > m.x && a.y < m.y + m.h && a.y + a.h > m.y

function styleOf(it) {
  const b = boxOf(it)
  const g = ghost.value && ghost.value.key === it.key ? ghost.value : null
  return { left: `${b.x}px`, top: `${b.y}px`, transform: g ? `translate(${g.x - b.x}px, ${g.y - b.y}px)` : '' }
}

function track(e, move, up) {
  const onUp = (ev) => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', onUp)
    window.removeEventListener('pointercancel', onUp)
    up?.(ev)
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', onUp)
  window.addEventListener('pointercancel', onUp)
}

// 图标：单击选中，拖动换位置，双击打开
function onIconDown(e, it) {
  if (e.button !== 0) return
  closeChrome()
  const multi = e.ctrlKey || e.metaKey
  if (!multi && !selected.value.has(it.key)) selected.value = new Set([it.key])
  const pt0 = toStage(e)
  const sx = pt0.x
  const sy = pt0.y
  const b = boxOf(it)
  let moved = false
  track(
    e,
    (ev) => {
      const pt = toStage(ev)
      if (!moved && Math.abs(pt.x - sx) < 5 && Math.abs(pt.y - sy) < 5) return
      moved = true
      ghost.value = { key: it.key, x: b.x + pt.x - sx, y: b.y + pt.y - sy }
    },
    () => {
      if (!moved) {
        if (multi) toggleSelect(it.key)
        return
      }
      // 落到最近的格子；格子被别的图标占着就交换
      const g = ghost.value
      ghost.value = null
      const cols = Math.max(1, Math.floor((stage.w - PAD_X) / CELL_W))
      const rows = Math.max(1, Math.floor((stage.h - TASKBAR_H - PAD_Y) / CELL_H))
      const col = clamp(Math.round((g.x - PAD_X) / CELL_W), 0, cols - 1)
      const row = clamp(Math.round((g.y - PAD_Y) / CELL_H), 0, rows - 1)
      const other = icons.value.find((o) => o.key !== it.key && o.pos.col === col && o.pos.row === row)
      const old = { ...it.pos }
      desk.iconPos[it.key] = { col, row }
      if (other) desk.iconPos[other.key] = old
    }
  )
}
function toggleSelect(key) {
  const s = new Set(selected.value)
  s.has(key) ? s.delete(key) : s.add(key)
  selected.value = s
}

// 空白处：框选
function onBgDown(e) {
  if (e.button !== 0) return
  closeChrome()
  selected.value = new Set()
  const pt0 = toStage(e)
  const sx = pt0.x
  const sy = pt0.y
  let on = false
  track(
    e,
    (ev) => {
      const pt = toStage(ev)
      if (!on && Math.abs(pt.x - sx) < 4 && Math.abs(pt.y - sy) < 4) return
      on = true
      marquee.value = { x: Math.min(sx, pt.x), y: Math.min(sy, pt.y), w: Math.abs(pt.x - sx), h: Math.abs(pt.y - sy) }
      selected.value = new Set(icons.value.filter((it) => hit(boxOf(it), marquee.value)).map((it) => it.key))
    },
    () => (marquee.value = null)
  )
}

function onIconMenu(e, it) {
  selected.value = new Set([it.key])
  const items = [
    { label: '打开(O)', icon: it.icon, bold: true, action: it.open },
    { divider: true },
  ]
  if (it.node || it.junk) {
    items.push({ label: '剪切(T)', disabled: true })
    items.push({ label: '复制(C)', disabled: true })
    items.push({ divider: true })
    items.push({ label: '删除(D)', action: () => deleteIcon(it) })
    items.push({ label: '重命名(M)', disabled: true })
    items.push({ divider: true })
  }
  items.push({ label: '属性(R)', disabled: true })
  showMenu(e.clientX, e.clientY, items)
}

// 键盘：Enter 打开选中的图标，Delete 把选中的文件移进回收站
function onKey(e) {
  const picked = icons.value.filter((it) => selected.value.has(it.key))
  if (e.key === 'Enter') return picked.forEach((it) => it.open())
  if (e.key !== 'Delete') return
  for (const it of picked) if (it.node || it.junk) deleteIcon(it)
  selected.value = new Set()
}

function doRefresh() {
  refreshing.value = true
  setTimeout(() => (refreshing.value = false), 140)
}

function onBgMenu(e) {
  selected.value = new Set()
  const desktopId = SPECIAL.desktop.id
  showMenu(e.clientX, e.clientY, [
    {
      label: '查看(V)',
      children: [
        { label: '大图标(R)', disabled: true },
        { label: '中等图标(M)', checked: true, disabled: true },
        { label: '小图标(N)', disabled: true },
        { divider: true },
        { label: '自动排列图标(A)', disabled: true },
        { label: '将图标与网格对齐(I)', checked: true, disabled: true },
      ],
    },
    {
      label: '排序方式(O)',
      children: [
        { label: '名称', disabled: true },
        { label: '大小', disabled: true },
        { label: '项目类型', disabled: true },
        { label: '修改日期', disabled: true },
      ],
    },
    { label: '刷新(E)', action: doRefresh },
    { divider: true },
    { label: '粘贴(P)', disabled: true },
    { label: '粘贴快捷方式(S)', disabled: true },
    { divider: true },
    {
      label: '新建(W)',
      children: [
        { label: '文件夹(F)', icon: 'folder', action: () => addFolder(desktopId) },
        { label: '快捷方式(S)', disabled: true },
        { divider: true },
        { label: '文本文档', icon: 'txt', action: () => addFile(desktopId, uniqueName(desktopId, '新建文本文档', '.txt'), 'txt', '') },
      ],
    },
    { divider: true },
    { label: '屏幕分辨率(C)', disabled: true },
    { label: '小工具(G)', disabled: true },
    { label: '个性化(R)', icon: 'control', disabled: true },
  ])
}
</script>

<template>
  <div
    class="desktop"
    :class="{ refreshing }"
    tabindex="0"
    @pointerdown="onBgDown"
    @keydown="onKey"
    @contextmenu.prevent="onBgMenu"
  >
    <div class="wallpaper" :style="{ backgroundImage: `url(${currentWallpaper.img})` }"></div>

    <div
      v-for="it in icons"
      :key="it.key"
      class="dicon"
      :class="{ sel: selected.has(it.key), drag: ghost && ghost.key === it.key }"
      :style="styleOf(it)"
      @pointerdown.stop="onIconDown($event, it)"
      @dblclick="it.open()"
      @contextmenu.prevent.stop="onIconMenu($event, it)"
    >
      <div class="dicon-img"><AppIcon :name="it.icon" :size="48" /></div>
      <div class="dicon-name">{{ it.name }}</div>
    </div>

    <div
      v-if="marquee"
      class="marquee"
      :style="{ left: `${marquee.x}px`, top: `${marquee.y}px`, width: `${marquee.w}px`, height: `${marquee.h}px` }"
    />
  </div>
</template>
