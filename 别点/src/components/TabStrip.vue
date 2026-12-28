<script setup>
import AppIcon from './AppIcon.vue'
import { switchTab, closeTab, newTab } from '../desktop/tabs'

defineProps({ win: { type: Object, required: true } })
</script>

<template>
  <div class="tab-strip">
    <div
      v-for="t in win.tabs"
      :key="t.id"
      class="ie-tab"
      :class="{ on: t.id === win.activeTab }"
      :title="t.title"
      @pointerdown.stop
      @dblclick.stop
      @click="switchTab(win, t.id)"
    >
      <AppIcon name="ie" :size="14" class="ie-tab-ico" />
      <span class="ie-tab-t">{{ t.title }}</span>
      <span v-if="win.tabs.length > 1" class="ie-tab-x" title="关闭选项卡" @pointerdown.stop @click.stop="closeTab(win, t.id)"></span>
    </div>
    <div class="ie-tab-new" title="新建选项卡 (Ctrl+T)" @pointerdown.stop @dblclick.stop @click="newTab(win)"></div>
  </div>
</template>

<style>
/* IE9 的选项卡直接画在 Aero 玻璃标题栏上 */
.tab-strip {
  display: flex;
  align-items: flex-end;
  flex: 1 1 auto;
  min-width: 0;
  height: 100%;
  gap: 2px;
  padding-top: 4px;
  box-sizing: border-box;
}
.ie-tab {
  position: relative;
  display: flex;
  align-items: center;
  gap: 6px;
  flex: 0 1 182px;
  min-width: 52px;
  height: 23px;
  padding: 0 22px 0 8px;
  border-radius: 3px 3px 0 0;
  color: #111;
  font-size: 9pt;
  cursor: default;
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 0.52) 0%,
    rgba(222, 238, 252, 0.34) 48%,
    rgba(176, 206, 236, 0.32) 52%,
    rgba(196, 222, 246, 0.38) 100%
  );
  border: 1px solid rgba(30, 56, 86, 0.45);
  border-bottom: 0;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.72);
  text-shadow: 0 0 6px rgba(255, 255, 255, 0.85);
}
.ie-tab:hover:not(.on) {
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 0.76) 0%,
    rgba(232, 244, 255, 0.56) 48%,
    rgba(198, 224, 248, 0.52) 52%,
    rgba(218, 236, 252, 0.58) 100%
  );
  border-color: rgba(30, 56, 86, 0.55);
}
.ie-tab.on {
  height: 25px;
  color: #000;
  background: linear-gradient(180deg, #ffffff 0%, #f5f9fd 48%, #eaf2fa 100%);
  border-color: rgba(32, 58, 88, 0.62);
  box-shadow:
    inset 0 1px 0 #fff,
    0 0 6px rgba(255, 255, 255, 0.65);
  text-shadow: none;
}
.ie-tab-ico {
  flex: none;
}
.ie-tab-t {
  flex: 1 1 auto;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ie-tab-x {
  position: absolute;
  right: 5px;
  top: 50%;
  transform: translateY(-50%);
  width: 14px;
  height: 14px;
  border-radius: 2px;
  border: 1px solid transparent;
}
.ie-tab-x::before,
.ie-tab-x::after {
  content: '';
  position: absolute;
  left: 3px;
  right: 3px;
  top: 6px;
  height: 1.5px;
  background: #5a6d80;
}
.ie-tab-x::before {
  transform: rotate(45deg);
}
.ie-tab-x::after {
  transform: rotate(-45deg);
}
.ie-tab-x:hover {
  background: linear-gradient(180deg, #fba291, #ee6e57 48%, #d42809 52%, #e04628);
  border-color: #8f1d13;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.5);
}
.ie-tab-x:hover::before,
.ie-tab-x:hover::after {
  background: #fff;
}
.ie-tab-new {
  flex: none;
  width: 24px;
  height: 19px;
  margin-bottom: 2px;
  border-radius: 3px 3px 0 0;
  border: 1px solid rgba(30, 56, 86, 0.42);
  border-bottom: 0;
  position: relative;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.48), rgba(200, 224, 248, 0.28));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.65);
}
.ie-tab-new::before,
.ie-tab-new::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  background: #233c58;
  transform: translate(-50%, -50%);
}
.ie-tab-new::before {
  width: 8px;
  height: 1.5px;
}
.ie-tab-new::after {
  width: 1.5px;
  height: 8px;
}
.ie-tab-new:hover {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.8), rgba(215, 236, 254, 0.62));
}
</style>
