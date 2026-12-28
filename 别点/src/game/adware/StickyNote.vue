<script setup>
import { ref, computed } from 'vue'
import { openApp, stage, toStage } from '../../desktop/store'
import { game, gameTimeStr, remainMinStr, pollution, completedCount, restartGame } from '../engine'

const collapsed = ref(false)
const pos = ref({ x: null, y: 30 })
let drag = null

const noteStyle = computed(() =>
  pos.value.x == null ? { right: '16px', top: `${pos.value.y}px` } : { left: `${pos.value.x}px`, top: `${pos.value.y}px` }
)

const activeTask = computed(() => game.tasks.find((t) => !t.done) || null)
const pollColor = computed(() => (pollution.value >= 75 ? '#d92818' : pollution.value >= 40 ? '#e07b10' : '#2a9c3f'))

function onDown(e) {
  if (e.target.closest('button')) return
  const r = e.currentTarget.closest('.sticky-note').getBoundingClientRect()
  const pt0 = toStage(e)
  pos.value.x = r.left / stage.scale
  pos.value.y = r.top / stage.scale
  drag = { ox: pt0.x - pos.value.x, oy: pt0.y - pos.value.y }
  const move = (ev) => {
    const pt = toStage(ev)
    pos.value.x = Math.max(4, Math.min(stage.w - 242, pt.x - drag.ox))
    pos.value.y = Math.max(4, Math.min(stage.h - 90, pt.y - drag.oy))
  }
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
    drag = null
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}
</script>

<template>
  <div class="sticky-note" :class="{ collapsed, danger: pollution >= 70 }" :style="noteStyle" @contextmenu.prevent>
    <div class="sn-bar" @pointerdown="onDown">
      <span class="sn-title">今日待办 {{ completedCount }}/5</span>
      <span class="sn-clock">{{ gameTimeStr }}</span>
      <button type="button" class="sn-btn" :title="collapsed ? '展开便笺' : '收起便笺'" @click="collapsed = !collapsed">
        {{ collapsed ? '+' : '−' }}
      </button>
    </div>

    <div v-if="!collapsed" class="sn-body">
      <div class="sn-time-row">
        <span>距 18:00 下班：<b>{{ remainMinStr }}</b></span>
        <button type="button" class="sn-mini-link" title="重新开始今天" @click="restartGame">重开</button>
      </div>

      <ol class="sn-list">
        <li v-for="t in game.tasks" :key="t.id" :class="{ done: t.done, cur: activeTask && activeTask.id === t.id }">
          <span class="sn-chk">{{ t.done ? '✔' : t.act }}</span>
          <span class="sn-txt">{{ t.title }}</span>
        </li>
      </ol>

      <div v-if="activeTask" class="sn-hint">
        <b>当前提示：</b>{{ activeTask.hint }}
      </div>
      <div v-else class="sn-hint ok">
        <b>全部完成！</b>点击左下角「开始 → 关机」准点下班。
      </div>

      <div class="sn-meter-wrap">
        <div class="sn-meter-head">
          <span>系统污染度</span>
          <b :style="{ color: pollColor }">{{ pollution }}%</b>
        </div>
        <div class="sn-bar-bg">
          <div class="sn-bar-fill" :style="{ width: `${pollution}%`, background: pollColor }"></div>
        </div>
        <div class="sn-stats">
          <span>已躲避 <b>{{ game.dodged }}</b></span>
          <span>误点 <b :class="{ bad: game.hits.length }">{{ game.hits.length }}</b></span>
          <span>强杀 <b>{{ game.killedProcs }}</b></span>
        </div>
        <button v-if="pollution >= 15" type="button" class="sn-rescue" @click="openApp('taskmgr')">
          ⚠ 打开任务管理器查杀流氓进程
        </button>
      </div>
    </div>
  </div>
</template>

<style>
/* 经典 Windows 7 黄色桌面便笺（Sticky Notes，始终置顶） */
.sticky-note {
  position: fixed;
  z-index: 98500;
  width: 234px;
  border: 1px solid #d4c46a;
  background: linear-gradient(180deg, #fff8b8 0%, #fef3a0 100%);
  box-shadow:
    0 6px 18px rgba(0, 0, 0, 0.28),
    inset 0 1px 0 rgba(255, 255, 255, 0.7);
  color: #2e2912;
  font: var(--w7-font);
}
.sticky-note.danger {
  border-color: #d94a38;
  box-shadow:
    0 0 12px rgba(235, 65, 45, 0.55),
    0 6px 18px rgba(0, 0, 0, 0.3);
}
.sn-bar {
  height: 24px;
  padding: 0 6px 0 8px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(180deg, #f7e67d, #eed75d);
  border-bottom: 1px solid #dcc864;
  cursor: move;
}
.sn-title {
  flex: 1;
  font-weight: 700;
  color: #4f4212;
  font-size: 8.5pt;
}
.sn-clock {
  font-size: 8.5pt;
  font-weight: 700;
  color: #7c5610;
  background: rgba(255, 255, 255, 0.55);
  padding: 0 5px;
  border-radius: 2px;
}
.sn-btn {
  width: 18px;
  height: 18px;
  border: 0;
  background: transparent;
  color: #5a4c16;
  font-weight: 700;
  line-height: 16px;
  padding: 0;
  border-radius: 2px;
}
.sn-btn:hover {
  background: rgba(0, 0, 0, 0.1);
}
.sn-body {
  padding: 8px 10px 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.sn-time-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 8.5pt;
  color: #5c4e1a;
}
.sn-mini-link {
  border: 0;
  background: none;
  padding: 0 3px;
  color: #7c5610;
  text-decoration: underline;
  font-size: 8pt;
}
.sn-mini-link:hover {
  color: #b03a14;
}
.sn-list {
  margin: 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.sn-list li {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  font-size: 8.5pt;
  line-height: 15px;
  color: #4a4018;
}
.sn-list li.cur {
  color: #1a1400;
  font-weight: 600;
}
.sn-list li.done {
  color: #8b8048;
  text-decoration: line-through;
}
.sn-chk {
  flex: none;
  width: 15px;
  height: 15px;
  border-radius: 2px;
  border: 1px solid #bba950;
  background: rgba(255, 255, 255, 0.65);
  display: grid;
  place-items: center;
  font-size: 8pt;
  font-weight: 700;
  color: #6b5a14;
}
.sn-list li.done .sn-chk {
  background: #48a842;
  border-color: #2f7d2a;
  color: #fff;
  text-decoration: none;
}
.sn-hint {
  padding: 5px 7px;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.52);
  border-left: 3px solid #d4981c;
  font-size: 8pt;
  line-height: 14px;
  color: #4c3d0c;
}
.sn-hint.ok {
  border-left-color: #2c963c;
  color: #1d5d27;
}
.sn-meter-wrap {
  padding-top: 6px;
  border-top: 1px dashed #d6c46a;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.sn-meter-head {
  display: flex;
  justify-content: space-between;
  font-size: 8pt;
  color: #5a4c16;
}
.sn-bar-bg {
  height: 8px;
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.12);
  overflow: hidden;
  border: 1px solid rgba(0, 0, 0, 0.15);
}
.sn-bar-fill {
  height: 100%;
  transition: width 0.25s;
}
.sn-stats {
  display: flex;
  justify-content: space-between;
  font-size: 8pt;
  color: #5c4e1a;
}
.sn-stats b.bad {
  color: #c92616;
}
.sn-rescue {
  margin-top: 2px;
  padding: 4px 6px;
  border: 1px solid #c94630;
  border-radius: 3px;
  background: linear-gradient(180deg, #fff0ec, #ffd5cc);
  color: #a31f0f;
  font-size: 8pt;
  font-weight: 600;
}
.sn-rescue:hover {
  background: linear-gradient(180deg, #ffe2da, #ffc0b3);
}
</style>
