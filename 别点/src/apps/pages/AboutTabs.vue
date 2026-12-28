<script setup>
import AppIcon from '../../components/AppIcon.vue'
import { SITES } from '../sites'

defineProps({ go: Function })
</script>

<template>
  <div class="about-tabs">
    <div class="at-wrap">
      <h1>您最常使用的网站</h1>
      <div class="at-grid">
        <div v-for="(s, host) in SITES" :key="host" class="at-tile" @click="go(`http://${host}/`)">
          <span class="at-bar" :style="{ background: s.color }"></span>
          <div class="at-thumb">
            <span class="at-ico" :style="{ background: s.color }"><AppIcon :name="s.glyph" :size="24" /></span>
          </div>
          <div class="at-meta">
            <span class="at-name">{{ s.name }}</span>
            <span class="at-host">{{ host }}</span>
          </div>
        </div>
      </div>
      <p class="at-tip">在地址栏输入网址或搜索词，按 Enter 即可跳转。</p>
    </div>
  </div>
</template>

<style>
.about-tabs {
  min-height: 100%;
  box-sizing: border-box;
  padding: 34px 46px;
  color: #333;
  background: linear-gradient(180deg, #fafcfe 0%, #ffffff 120px);
}
.at-wrap {
  max-width: 720px;
}
.about-tabs h1 {
  margin: 0 0 22px;
  font-size: 16pt;
  font-weight: 300;
  font-family: var(--w7-light);
  color: #2b4e77;
}
.at-grid {
  display: grid;
  grid-template-columns: repeat(4, 158px);
  gap: 14px;
}
.at-tile {
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid #cfd9e4;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
  transition:
    border-color 0.14s,
    box-shadow 0.14s;
}
.at-tile:hover {
  border-color: #6eaee6;
  box-shadow:
    0 0 0 2px rgba(130, 195, 248, 0.42),
    0 3px 8px rgba(0, 0, 0, 0.12);
}
.at-bar {
  height: 4px;
  width: 100%;
}
.at-thumb {
  height: 76px;
  display: grid;
  place-items: center;
  background: linear-gradient(180deg, #fbfdff, #eef4fa);
  border-bottom: 1px solid #e4ecf4;
}
.at-ico {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.38),
    0 2px 6px rgba(0, 0, 0, 0.15);
}
.at-meta {
  padding: 7px 9px 8px;
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.at-name {
  font-size: 9.5pt;
  color: #1c2d40;
}
.at-host {
  font-size: 8pt;
  color: #6b7b8c;
}
.at-tip {
  margin: 28px 0 0;
  color: #6b7b8c;
  font-size: 9pt;
}
</style>
