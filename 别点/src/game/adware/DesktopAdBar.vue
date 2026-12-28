<script setup>
import { game, triggerTrap, dismissDesktopBar } from '../engine'

const HOT_WORDS = [
  { label: '贪玩蓝月', trap: 'popup_yidao_click', hot: true },
  { label: '小鸟壁纸4K', trap: 'popup_xiaoniao_click' },
  { label: '2345好压', trap: 'popup_haozip_click' },
  { label: '金山毒霸', trap: 'popup_duba_click' },
  { label: '暴风大片', trap: 'popup_baofeng_click' },
  { label: 'WPS模板', trap: 'popup_wps_click' },
]
</script>

<template>
  <div v-if="game.desktopBar" class="desk-adbar" @contextmenu.prevent>
    <div class="dab-brand" @click="triggerTrap('desktop_top_bar')">23456 桌面搜索</div>
    <div class="dab-inp" @click="triggerTrap('desktop_top_bar')">
      <span>2026年底全员福利补贴领取入口</span>
      <b>搜索</b>
    </div>
    <div class="dab-links">
      <span v-for="w in HOT_WORDS" :key="w.label" @click="triggerTrap(w.trap)">
        <em v-if="w.hot" class="dab-hot">热</em>{{ w.label }}
      </span>
    </div>
    <span class="dab-close" @click.stop="dismissDesktopBar">×</span>
  </div>
</template>

<style>
.desk-adbar {
  position: fixed;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  z-index: 75;
  height: 28px;
  padding: 0 8px 0 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(180deg, rgba(245, 250, 255, 0.96), rgba(224, 236, 248, 0.96));
  border: 1px solid #7aa2cc;
  border-top: 0;
  border-radius: 0 0 6px 6px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
  font-size: 8pt;
  color: #243850;
  white-space: nowrap;
  user-select: none;
  animation: fly-in 0.16s ease-out;
}
.dab-brand {
  font-weight: 800;
  color: #1668d6;
}
.dab-inp {
  display: flex;
  align-items: center;
  border: 1px solid #4892e0;
  border-radius: 2px;
  background: #fff;
  overflow: hidden;
}
.dab-inp span {
  padding: 2px 8px;
  color: #667;
  font-size: 7.5pt;
}
.dab-inp b {
  padding: 2px 8px;
  background: #1b78e8;
  color: #fff;
  font-size: 7.5pt;
}
.dab-links {
  display: flex;
  gap: 8px;
  color: #3a4f66;
}
.dab-links span:first-child {
  color: #c82214;
  font-weight: 700;
}
.dab-hot {
  display: inline-block;
  margin-right: 3px;
  padding: 0 3px;
  border-radius: 2px;
  background: #d82416;
  color: #fff;
  font-style: normal;
  font-size: 10px;
  line-height: 13px;
}
.dab-links span:hover {
  color: #1668d6;
  text-decoration: underline;
}
.dab-close {
  margin-left: 2px;
  padding: 0 4px;
  color: #9aa6b4;
  font-size: 10pt;
}
.dab-close:hover {
  color: #222;
}
</style>
