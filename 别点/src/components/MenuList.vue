<script setup>
// 递归渲染的菜单：主菜单、子菜单、记事本的菜单都靠它。
import { closeChrome } from '../desktop/store'
import AppIcon from './AppIcon.vue'

defineProps({ items: { type: Array, required: true } })

function run(it) {
  if (it.disabled) return
  closeChrome()
  it.action?.()
}
</script>

<template>
  <ul role="menu" class="can-hover menu-list">
    <template v-for="(it, i) in items" :key="i">
      <li v-if="it.divider" role="menuitem" class="has-divider"></li>
      <li
        v-else-if="it.children"
        role="menuitem"
        aria-haspopup="true"
        :aria-disabled="it.disabled ? 'true' : undefined"
        @click="it.disabled || run(it)"
      >
        <span class="mi-text">{{ it.label }}</span>
        <MenuList :items="it.children" />
      </li>
      <li v-else role="menuitem" :aria-disabled="it.disabled ? 'true' : undefined">
        <button type="button" @click.stop="run(it)">
          <AppIcon v-if="it.icon" :name="it.icon" :size="16" class="mi-icon" />
          <span v-if="it.checked !== undefined" class="mi-check">{{ it.checked ? '✔' : '' }}</span>
          <span class="mi-text" :class="{ bold: it.bold }">{{ it.label }}</span>
          <span v-if="it.hint" class="mi-hint">{{ it.hint }}</span>
        </button>
      </li>
    </template>
  </ul>
</template>
