<script setup>
import { computed } from 'vue'
import { game, computeReport, restartGame, returnToTitle } from '../engine'

const r = computed(() => computeReport())
const realTimeStr = computed(() => {
  const s = r.value.realSeconds
  const m = Math.floor(s / 60)
  const sec = s % 60
  return `${m} 分 ${String(sec).padStart(2, '0')} 秒`
})
const endingBadge = computed(() => {
  if (game.ending === 'victory') return { text: '准点安全下班', cls: 'win' }
  if (game.ending === 'bsod') return { text: '全家桶过载 · 蓝屏死机', cls: 'fail' }
  if (game.ending === 'overtime') return { text: '18:00 超时 · 被迫加班', cls: 'warn' }
  return { text: '工作未完 · 提前关机', cls: 'warn' }
})
</script>

<template>
  <div class="report-mask" @contextmenu.prevent>
    <div class="report-card win7">
      <div class="rc-top">
        <div class="rc-top-info">
          <div class="rc-badge" :class="endingBadge.cls">{{ endingBadge.text }}</div>
          <h1>《别点！》今日下班安全审计报告</h1>
          <p class="rc-summary">{{ r.summary }}</p>
        </div>
        <div class="rc-stamp" :class="'grade-' + r.grade.replace('+', 'plus')">
          <div class="rc-grade">{{ r.grade }}</div>
          <div class="rc-rank">{{ r.rankTitle }}</div>
        </div>
      </div>

      <div class="rc-stats">
        <div class="rc-stat">
          <span>完成任务</span>
          <b>{{ r.done }} / {{ r.totalTasks }}</b>
        </div>
        <div class="rc-stat">
          <span>误点广告</span>
          <b :class="{ red: r.hits > 0 }">{{ r.hits }} 次</b>
        </div>
        <div class="rc-stat">
          <span>成功闪避</span>
          <b class="green">{{ r.dodged }} 次</b>
        </div>
        <div class="rc-stat">
          <span>查杀进程</span>
          <b class="blue">{{ r.killedProcs }} 个</b>
        </div>
        <div class="rc-stat">
          <span>最终污染度</span>
          <b :class="{ red: r.pollution >= 60 }">{{ r.pollution }}%</b>
        </div>
        <div class="rc-stat">
          <span>真实耗时</span>
          <b>{{ realTimeStr }}</b>
        </div>
      </div>

      <div v-if="r.remainingInfs.length" class="rc-infs">
        <b>下班时残留的流氓软件：</b>
        <span v-for="name in r.remainingInfs" :key="name" class="rc-inf-tag">{{ name }}</span>
      </div>

      <div class="rc-section-title">
        <span>暗黑交互模式（Dark Patterns）中招解剖清单</span>
        <span class="rc-sub-note">{{ r.breakdown.length ? `共踩中 ${r.breakdown.length} 类套路` : '零中招 · 完美免疫全部套路' }}</span>
      </div>

      <div class="rc-list has-scrollbar">
        <div v-if="!r.breakdown.length" class="rc-clean">
          今日零误点、零感染，成功识破全部暗黑交互模式与流氓广告陷阱。
        </div>
        <div v-for="item in r.breakdown" :key="item.id" class="rc-item">
          <div class="rc-item-head">
            <span class="rc-pattern">{{ item.pattern }}</span>
            <span class="rc-item-name">{{ item.name }}</span>
            <span class="rc-count">×{{ item.count }}（{{ item.times.join(', ') }}）</span>
          </div>
          <div class="rc-quip"><b>[复盘]</b> {{ item.quip }}</div>
          <div class="rc-lesson"><b>[要点]</b> {{ item.lesson }}</div>
        </div>
      </div>

      <div class="rc-foot">
        <span class="rc-foot-clock">结束时间：{{ r.endClock }}</span>
        <div class="rc-foot-btns">
          <button type="button" class="rc-home" @click="returnToTitle">返回开始界面</button>
          <button type="button" class="default rc-retry" @click="restartGame">再来一天班（重新挑战）</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.report-mask {
  position: fixed;
  inset: 0;
  z-index: 250000;
  background: radial-gradient(circle at 50% 35%, rgba(16, 44, 84, 0.9), rgba(6, 14, 30, 0.96));
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 18px;
  box-sizing: border-box;
}
.report-card {
  width: 780px;
  max-width: 100%;
  height: 100%;
  max-height: 616px;
  display: flex;
  flex-direction: column;
  border-radius: 3px;
  border: 1px solid #6b84a0;
  background: #f4f7fb;
  box-shadow:
    0 18px 48px rgba(0, 0, 0, 0.65),
    inset 0 1px 0 #fff;
  overflow: hidden;
  color: #162436;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.rc-top {
  flex: none;
  padding: 12px 20px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #e9f1fa 100%);
  border-bottom: 1px solid #c6d4e4;
}
.rc-top-info {
  flex: 1;
  min-width: 0;
}
.rc-badge {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 2px;
  font-size: 11px;
  font-weight: 700;
  margin-bottom: 4px;
}
.rc-badge.win {
  background: #dff4e4;
  color: #1a722e;
  border: 1px solid #8ecfa0;
}
.rc-badge.fail {
  background: #fce0dd;
  color: #b41e12;
  border: 1px solid #e4948c;
}
.rc-badge.warn {
  background: #fff0d0;
  color: #965406;
  border: 1px solid #e0ba6c;
}
.rc-top h1 {
  margin: 0 0 4px;
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 18px;
  font-weight: 700;
  color: #0e3260;
}
.rc-summary {
  margin: 0;
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  line-height: 17px;
  color: #36485c;
}
.rc-stamp {
  flex: none;
  width: 86px;
  height: 86px;
  border-radius: 50%;
  border: 3px solid #2b7cd3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transform: rotate(-8deg);
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.14);
}
.rc-stamp.grade-Splus {
  border-color: #c88c0c;
  color: #a87000;
}
.rc-stamp.grade-A {
  border-color: #22923a;
  color: #1a762e;
}
.rc-stamp.grade-B {
  border-color: #2672c8;
  color: #1b589e;
}
.rc-stamp.grade-C,
.rc-stamp.grade-D {
  border-color: #cf6c14;
  color: #a45008;
}
.rc-stamp.grade-F {
  border-color: #c62216;
  color: #b01a10;
}
.rc-grade {
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 30px;
  font-weight: 800;
  line-height: 30px;
}
.rc-rank {
  font-size: 10.5px;
  font-weight: 700;
  text-align: center;
  line-height: 13px;
  padding: 0 4px;
}

.rc-stats {
  flex: none;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 6px;
  padding: 8px 20px;
  background: #edf3fa;
  border-bottom: 1px solid #d2dde9;
}
.rc-stat {
  padding: 6px 4px;
  border-radius: 2px;
  background: #fff;
  border: 1px solid #cdd8e4;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.rc-stat span {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #5a6c80;
}
.rc-stat b {
  font-size: 14px;
  font-weight: 700;
  color: #16283e;
}
.rc-stat b.red {
  color: #c62216;
}
.rc-stat b.green {
  color: #1c8032;
}
.rc-stat b.blue {
  color: #1864bc;
}

.rc-infs {
  flex: none;
  max-height: 56px;
  overflow-y: auto;
  padding: 6px 20px;
  background: #fdf3f0;
  border-bottom: 1px solid #eccac2;
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #882016;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
}
.rc-inf-tag {
  padding: 1px 6px;
  border-radius: 2px;
  background: #ffdfd8;
  border: 1px solid #e0a094;
}

.rc-section-title {
  flex: none;
  padding: 8px 20px 4px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  font-size: 12.5px;
  color: #14365e;
}
.rc-sub-note {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-weight: 400;
  font-size: 11.5px;
  color: #5a6c7e;
}
.rc-list {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  padding: 4px 20px 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.rc-clean {
  padding: 22px 16px;
  text-align: center;
  border-radius: 2px;
  border: 1px dashed #82c292;
  background: #eefaf0;
  color: #1c6c2e;
  font-size: 13px;
  font-weight: 600;
}
.rc-item {
  padding: 8px 11px;
  border-radius: 2px;
  background: #fff;
  border: 1px solid #cfd9e4;
  border-left: 3px solid #ce3e2a;
}
.rc-item-head {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 4px;
}
.rc-pattern {
  padding: 1px 6px;
  border-radius: 2px;
  background: #fde7e2;
  border: 1px solid #efb8ae;
  color: #ae2414;
  font-size: 11px;
  font-weight: 700;
}
.rc-item-name {
  font-weight: 700;
  font-size: 12.5px;
  color: #162636;
}
.rc-count {
  margin-left: auto;
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #667686;
}
.rc-quip {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  line-height: 17px;
  color: #2c3640;
  margin-bottom: 2px;
}
.rc-lesson {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  line-height: 16px;
  color: #245484;
}
.rc-quip b,
.rc-lesson b {
  font-weight: 700;
  margin-right: 2px;
}

.rc-foot {
  flex: none;
  padding: 9px 20px;
  background: #e4ecf5;
  border-top: 1px solid #c4d1e0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.rc-foot-clock {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  color: #42566b;
  font-size: 12px;
}
.rc-foot-btns {
  display: flex;
  align-items: center;
  gap: 8px;
}
.rc-home {
  min-width: 108px;
  height: 27px;
  cursor: pointer;
}
.rc-retry {
  min-width: 152px;
  height: 27px;
  font-weight: 600;
  cursor: pointer;
}
</style>
