<script setup>
import { ref, computed, onMounted } from 'vue'
import { closeWindow } from '../desktop/store'
import AppIcon from '../components/AppIcon.vue'

const props = defineProps({ win: Object })
const p = computed(() => props.win.props)
const value = ref(p.value.value ?? '')
const root = ref(null)

function pick(b) {
  const v = b.value
  const result = p.value.input && (v === true || v === 'ok') ? value.value : v
  props.win.resolve?.(result)
  closeWindow(props.win.id)
}

onMounted(() => root.value?.querySelector('input, button')?.focus())
</script>

<template>
  <div ref="root" class="dlg">
    <div class="dlg-body">
      <AppIcon v-if="p.icon !== 'none'" :name="'dlg-' + p.icon" :size="32" class="dlg-ico" />
      <div class="dlg-text">
        <div class="dlg-main" :class="{ primary: !!p.detail }">{{ p.text }}</div>
        <div v-if="p.detail" class="dlg-detail">{{ p.detail }}</div>
        <input
          v-if="p.input"
          v-model="value"
          type="text"
          class="dlg-input"
          spellcheck="false"
          @keydown.enter.stop="pick(p.buttons[0])"
        />
      </div>
    </div>
    <div class="dlg-btns">
      <button v-for="(b, idx) in p.buttons" :key="b.label" type="button" :class="{ default: idx === 0 }" @click="pick(b)">
        {{ b.label }}
      </button>
    </div>
  </div>
</template>

<style>
/* 真实 Windows 7 Task Dialog：洁白内容区 + 深蓝主提示语 + 浅灰底部按钮栏 */
.dlg {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  background: #fff;
}
.dlg-body {
  flex: 1;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 18px 18px 20px;
  background: #fff;
}
.dlg-ico {
  flex: none;
  margin-top: 1px;
}
.dlg-text {
  flex: 1;
  min-width: 0;
}
.dlg-main {
  white-space: pre-wrap;
  line-height: 19px;
  color: #111;
}
.dlg-main.primary {
  font-size: 11.5pt;
  color: #003399;
  margin-bottom: 8px;
}
.dlg-detail {
  white-space: pre-wrap;
  color: #222;
  line-height: 18px;
}
.dlg-input {
  width: 100%;
  margin-top: 8px;
  box-sizing: border-box;
}
.dlg-btns {
  flex: none;
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding: 10px 14px;
  background: #f0f0f0;
  border-top: 1px solid #dfdfdf;
}
.dlg-btns button {
  min-width: 78px;
}
</style>
