<script setup>
// 窗口里的菜单栏（记事本、任务管理器）。下拉部分走全局右键菜单那套，不会被窗口边缘裁掉。
import { ref, watch } from 'vue'
import { desk, showMenu, closeChrome } from '../desktop/store'

const props = defineProps({ menus: { type: Array, required: true } })
const open = ref(null) // 当前展开的菜单 label
watch(
  () => desk.menu,
  (m) => !m && (open.value = null)
)

const isOpen = (m) => open.value === m.label && !!desk.menu

function show(el, m) {
  open.value = m.label
  const r = el.getBoundingClientRect()
  showMenu(r.left - 3, r.bottom + 1, m.items)
}
function press(e, m) {
  isOpen(m) ? closeChrome() : show(e.currentTarget, m)
}
function hover(e, m) {
  // 已有菜单展开时，鼠标移到别的标题上直接切换
  if (open.value && !isOpen(m)) show(e.currentTarget, m)
}
</script>

<template>
  <div class="menu-bar" @contextmenu.prevent>
    <div
      v-for="m in menus"
      :key="m.label"
      class="mb-item"
      :class="{ open: isOpen(m) }"
      @pointerdown.prevent="press($event, m)"
      @mouseenter="hover($event, m)"
    >
      {{ m.label }}
    </div>
  </div>
</template>

<style>
.menu-bar {
  display: flex;
  flex: none;
  gap: 1px;
  padding: 1px 3px;
  background: linear-gradient(180deg, #ffffff 0%, #f3f6fb 32%, #dfe6f4 48%, #d6dff0 52%, #e6ecf8 100%);
  border-bottom: 1px solid #b6bcc6;
  font-size: 9pt;
  position: relative;
  z-index: 3;
}
.mb-item {
  padding: 2px 7px;
  border: 1px solid transparent;
  border-radius: 2px;
  color: #000;
}
.mb-item:hover,
.mb-item.open {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.85), rgba(215, 236, 254, 0.92) 48%, rgba(190, 224, 252, 0.95) 52%, rgba(214, 238, 255, 0.95));
  border-color: #7da2ce;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.72);
}
</style>
