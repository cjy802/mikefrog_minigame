<script setup>
import { ref, computed } from 'vue'
import { desk } from '../desktop/store'
import { game, DIFFICULTY_CFG, startGameFromTitle } from '../game/engine'
import { playDing, playError } from '../game/sound'
import logon from '../assets/logon.jpg'
import AppIcon from './AppIcon.vue'

const difficulty = ref(game.difficulty || 'normal')
const skipBoot = ref(false)
const gagCount = ref(0)
const gagShake = ref(false)

const DIFF_META = {
  chill: { title: '轻松摸鱼', desc: '弹窗间隔更舒缓，同屏上限 4 个，污染增速更低，适合安心体验全套梗。' },
  normal: { title: '标准班次', desc: '20 分钟完整上班节奏，48 种流氓弹窗与全套暗黑交互坑位均衡出击。' },
  hell: { title: '地狱加班', desc: '高频弹窗与切页埋伏，污染增速提升，极度考验眼力与任务管理器手速！' },
}

const gagTip = computed(() => {
  if (gagCount.value === 1) return '还没上班呢就中招了！这绿色大按钮一看就是高速下载器广告，请点右侧正经的「开机上班」。'
  if (gagCount.value === 2) return '都提醒你了还点？电脑还没开机呢，IT 小哥已经提着重装 U 盘在路上了！'
  if (gagCount.value >= 3) return `手速这么快，进桌面后千万管住食指！（开机前热身踩坑 ×${gagCount.value}）`
  return ''
})

function onFakeStart() {
  gagCount.value++
  gagShake.value = false
  requestAnimationFrame(() => (gagShake.value = true))
  playError()
}

function onRealStart() {
  playDing()
  startGameFromTitle({ difficulty: difficulty.value, skipBoot: skipBoot.value })
}

function toggleMute() {
  desk.muted = !desk.muted
  if (!desk.muted) playDing()
}
</script>

<template>
  <div class="ts-screen win7" tabindex="0" @keydown.enter.prevent="onRealStart" @contextmenu.prevent>
    <img class="ts-bg" :src="logon" alt="" draggable="false" />
    <div class="ts-vignette"></div>

    <!-- Win7 Aero 玻璃主面板 -->
    <div class="ts-aero-frame">
      <div class="ts-aero-bar">
        <AppIcon name="computer" :size="16" />
        <span class="ts-aero-title">Windows 7 办公工位 · 《别点！》开机引导</span>
        <div class="ts-aero-caps" aria-hidden="true">
          <span>−</span>
          <span>□</span>
          <span class="x">×</span>
        </div>
      </div>

      <div class="ts-client">
        <!-- 顶部主视觉横幅 -->
        <header class="ts-hero">
          <div class="ts-emblem" aria-hidden="true">
            <svg width="46" height="46" viewBox="0 0 48 48">
              <circle cx="24" cy="24" r="21" fill="rgba(255,255,255,0.12)" stroke="#ff6654" stroke-width="3" />
              <path d="M18 12 L18 33 L23 28 L27 36 L30.5 34.4 L26.5 26.4 L33 26.4 Z" fill="#ffffff" stroke="#162b46" stroke-width="1.4" stroke-linejoin="round" />
              <line x1="9.5" y1="9.5" x2="38.5" y2="38.5" stroke="#ff4e3a" stroke-width="3.2" stroke-linecap="round" />
            </svg>
          </div>
          <div class="ts-hero-main">
            <div class="ts-title-row">
              <h1>别点！</h1>
              <span class="ts-ver">DON'T CLICK · WIN7 旗舰版</span>
            </div>
            <p class="ts-tagline">在满屏流氓弹窗与暗黑套路的 2010s 办公电脑上，平安做完一整天的工作并准点下班</p>
          </div>
          <div class="ts-shift-card">
            <div class="ts-shift-time">09:00 – 18:00</div>
            <div class="ts-shift-sub">工位 07 · 5 幕办公任务</div>
          </div>
        </header>

        <!-- 中部双栏说明：5 幕任务 + 防坑守则 -->
        <div class="ts-grid">
          <section class="ts-panel">
            <div class="ts-panel-h">今日 5 项工作待办</div>
            <ol class="ts-tasks">
              <li><b>安装 Voom</b>：从快搜 / 下载吧获取原版 5.2.1 并纯净安装</li>
              <li><b>核对 Q4 报表</b>：去星空云盘下载财务报表并记下最终总报价</li>
              <li><b>采购与报价</b>：淘集市按 ¥99 预算买打印纸，再上邮箱回复报价</li>
              <li><b>教程与周报</b>：看五六七视频拿模板暗号，用记事本保存周报</li>
              <li><b>安全下班</b>：邮箱提交周报，18:00 前通过「开始 → 关机」离开</li>
            </ol>
          </section>

          <section class="ts-panel">
            <div class="ts-panel-h">工位防坑生存守则</div>
            <ul class="ts-rules">
              <li><b>警惕一切诱饵</b>：大绿高速按钮、假关闭「×」、角落假灰字、假蓝屏、搜狗候选词与空白点击劫持均会触发陷阱。</li>
              <li><b>守住安装向导</b>：误点广告后将弹出真实流氓软件安装框，及时点「暂不安装」并在挽留窗里选真退出。</li>
              <li><b>任务管理器反杀</b>：若不慎中招被 360 / 小鸟壁纸 / 2345 占领桌面，打开「任务管理器」强杀进程（先杀守护，留意伪装系统进程）。</li>
              <li><b>蓝屏红线</b>：系统污染度达到 <b>100%</b> 将立刻蓝屏死机，今日工作直接报废。</li>
            </ul>
          </section>
        </div>

        <!-- 班次难度与开关配置条 -->
        <div class="ts-config">
          <div class="ts-diff-row">
            <span class="ts-cfg-lbl">班次难度：</span>
            <div class="ts-diff-tabs">
              <button
                v-for="(cfg, key) in DIFFICULTY_CFG"
                :key="key"
                type="button"
                class="ts-diff-btn"
                :class="{ active: difficulty === key }"
                @click="difficulty = key"
              >
                {{ cfg.label }}
              </button>
            </div>
            <span class="ts-diff-desc">{{ DIFF_META[difficulty].desc }}</span>
          </div>

          <div class="ts-toggles">
            <button type="button" class="ts-snd-btn" @click="toggleMute">
              <svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">
                <path d="M2 6h3l4-3v10l-4-3H2z" fill="#2c4a6b" />
                <template v-if="!desk.muted">
                  <path d="M11 5.2c1.1 1.4 1.1 4.2 0 5.6" fill="none" stroke="#1b72cc" stroke-width="1.5" stroke-linecap="round" />
                  <path d="M13 3.4c2 2.4 2 6.8 0 9.2" fill="none" stroke="#1b72cc" stroke-width="1.4" stroke-linecap="round" opacity="0.7" />
                </template>
                <path v-else d="M11 5.5L15 10.5M15 5.5L11 10.5" fill="none" stroke="#c82818" stroke-width="1.6" stroke-linecap="round" />
              </svg>
              <span>复古音效：{{ desk.muted ? '已静音' : '开启' }}</span>
            </button>
            <label class="ts-skip-chk">
              <input v-model="skipBoot" type="checkbox" />
              <span>跳过 Win7 开机动画（直接进桌面）</span>
            </label>
          </div>
        </div>

        <!-- 开机前彩蛋中招提示条 -->
        <div v-if="gagTip" class="ts-gag-alert" :class="{ shake: gagShake }" @animationend="gagShake = false">
          {{ gagTip }}
        </div>

        <!-- 底部启动栏：左侧缺德假大绿按钮彩蛋 + 右侧正经 Win7 蓝键开机上班 -->
        <footer class="ts-foot">
          <button type="button" class="ts-fake-start" :class="{ shake: gagShake }" @click="onFakeStart">
            <span class="ts-fs-main">高速通道一键极速开始</span>
            <span class="ts-fs-sub">免费送 VIP 加速与精选壁纸</span>
            <em class="ts-fs-ad">推广</em>
          </button>

          <div class="ts-real-area">
            <span class="ts-enter-hint">按 Enter 键亦可直接开机</span>
            <button type="button" class="ts-real-start" @click="onRealStart">
              <AppIcon name="power" :size="18" />
              <span>开机上班</span>
            </button>
          </div>
        </footer>
      </div>
    </div>

    <!-- 经典 Windows 7 登录界面底部水印与状态 -->
    <div class="ts-bottom-brand" aria-hidden="true">
      <svg width="26" height="22" viewBox="0 0 36 32">
        <path d="M2 6.5C7 3.5 12 2.8 16.5 4.2v10.2C12 13 7 13.8 2 16.8z" fill="#f35325" />
        <path d="M18.5 4.7C23 6.2 28 6.8 33 4.2v10.2c-5 2.6-10 2-14.5.5z" fill="#81bc06" />
        <path d="M2 18.8C7 15.8 12 15.2 16.5 16.6v10.2C12 25.4 7 26.2 2 29.2z" fill="#05a6f0" />
        <path d="M18.5 17.1c4.5 1.5 9.5 2.1 14.5-.5v10.2c-5 2.6-10 2-14.5.5z" fill="#ffba08" />
      </svg>
      <span>Windows <b>7</b><sub>旗舰版</sub></span>
    </div>
    <div class="ts-bottom-meta">2026/12/10 · 09:00 · 办公内网已连接</div>
  </div>
</template>

<style>
.ts-screen {
  position: fixed;
  inset: 0;
  z-index: 220000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px 24px 44px;
  box-sizing: border-box;
  overflow: hidden;
  user-select: none;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.ts-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 0;
}
.ts-vignette {
  position: absolute;
  inset: 0;
  z-index: 1;
  background:
    radial-gradient(ellipse at 50% 35%, rgba(28, 96, 174, 0.24), rgba(6, 20, 44, 0.72) 82%),
    linear-gradient(180deg, rgba(8, 28, 58, 0.28) 0%, rgba(4, 16, 36, 0.62) 100%);
}

/* Win7 Aero 玻璃外框 */
.ts-aero-frame {
  position: relative;
  z-index: 2;
  width: 836px;
  max-width: 100%;
  padding: 0 7px 7px;
  border-radius: 7px;
  border: 1px solid rgba(20, 50, 86, 0.85);
  background: linear-gradient(
    180deg,
    rgba(190, 224, 252, 0.56) 0%,
    rgba(118, 176, 224, 0.44) 32px,
    rgba(146, 198, 240, 0.42) 100%
  );
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.88),
    inset 0 0 0 1px rgba(255, 255, 255, 0.34),
    0 22px 58px rgba(0, 0, 0, 0.68);
}
.ts-aero-bar {
  height: 30px;
  padding: 0 2px 0 6px;
  display: flex;
  align-items: center;
  gap: 7px;
  color: #0e1e32;
  font-size: 12px;
  font-weight: 600;
  text-shadow: 0 0 8px rgba(255, 255, 255, 0.92), 0 0 14px rgba(255, 255, 255, 0.7);
}
.ts-aero-title {
  flex: 1;
}
.ts-aero-caps {
  display: flex;
  align-self: flex-start;
  border: 1px solid rgba(30, 56, 86, 0.55);
  border-top: 0;
  border-radius: 0 0 4px 4px;
  overflow: hidden;
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.45);
}
.ts-aero-caps span {
  width: 27px;
  height: 18px;
  display: grid;
  place-items: center;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.52), rgba(196, 222, 244, 0.36) 50%, rgba(154, 194, 228, 0.44));
  border-right: 1px solid rgba(30, 56, 86, 0.35);
  color: #243850;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 12px;
  text-shadow: none;
}
.ts-aero-caps span.x {
  width: 42px;
  border-right: 0;
  background: linear-gradient(180deg, #e79d8f, #d3503b 50%, #bc321e);
  color: #fff;
}

.ts-client {
  border: 1px solid rgba(28, 56, 88, 0.72);
  border-radius: 2px;
  background: #f5f8fc;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.48);
  overflow: hidden;
  color: #182636;
}

/* 顶部主视觉横幅 */
.ts-hero {
  padding: 16px 22px;
  display: flex;
  align-items: center;
  gap: 16px;
  background: linear-gradient(115deg, #0d3a70 0%, #175da6 55%, #12498a 100%);
  border-bottom: 2px solid #2b82d6;
  color: #fff;
}
.ts-emblem {
  width: 54px;
  height: 54px;
  border-radius: 6px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.16), rgba(0, 0, 0, 0.22));
  border: 1px solid rgba(255, 255, 255, 0.3);
  display: grid;
  place-items: center;
  flex: none;
}
.ts-hero-main {
  flex: 1;
  min-width: 0;
}
.ts-title-row {
  display: flex;
  align-items: baseline;
  gap: 12px;
}
.ts-title-row h1 {
  margin: 0;
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 28px;
  font-weight: 900;
  letter-spacing: 2px;
  color: #ffffff;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.45);
}
.ts-ver {
  padding: 2px 8px;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.28);
  font-size: 11px;
  color: #d6ecff;
  letter-spacing: 0.6px;
}
.ts-tagline {
  margin: 5px 0 0;
  font-size: 12.5px;
  color: #dbeeff;
}
.ts-shift-card {
  flex: none;
  padding: 8px 14px;
  border-radius: 3px;
  background: rgba(6, 22, 46, 0.42);
  border: 1px solid rgba(154, 210, 255, 0.38);
  text-align: right;
}
.ts-shift-time {
  font-family: Consolas, 'Segoe UI', monospace;
  font-size: 15px;
  font-weight: 700;
  color: #ffe88a;
}
.ts-shift-sub {
  margin-top: 2px;
  font-size: 11px;
  color: #bfdcf8;
}

/* 中部双栏说明 */
.ts-grid {
  padding: 14px 18px 12px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.ts-panel {
  padding: 11px 14px;
  border: 1px solid #d4dfec;
  border-radius: 3px;
  background: #ffffff;
}
.ts-panel-h {
  padding-left: 8px;
  border-left: 3px solid #1b72cc;
  font-size: 13px;
  font-weight: 700;
  color: #163252;
  margin-bottom: 8px;
}
.ts-tasks,
.ts-rules {
  margin: 0;
  padding-left: 18px;
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  line-height: 20px;
  color: #324050;
}
.ts-tasks li,
.ts-rules li {
  margin-bottom: 4px;
}
.ts-tasks li:last-child,
.ts-rules li:last-child {
  margin-bottom: 0;
}
.ts-tasks b,
.ts-rules b {
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
  color: #152b44;
}

/* 难度与设置区 */
.ts-config {
  margin: 0 18px 12px;
  padding: 10px 14px;
  border: 1px solid #d4dfec;
  border-radius: 3px;
  background: #eef4fa;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ts-diff-row {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ts-cfg-lbl {
  flex: none;
  font-size: 12px;
  font-weight: 700;
  color: #263e58;
}
.ts-diff-tabs {
  flex: none;
  display: flex;
  gap: 5px;
}
.win7 button.ts-diff-btn {
  min-width: 72px;
  min-height: 0;
  height: 24px;
  padding: 0 10px;
  font-size: 12px;
  cursor: pointer;
}
.win7 button.ts-diff-btn.active {
  border-color: #1a68c4;
  background: linear-gradient(180deg, #4ca2f4, #1b6ed0);
  color: #fff;
  font-weight: 700;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45);
}
.win7 button.ts-diff-btn.active::before,
.win7 button.ts-diff-btn.active::after {
  content: none;
}
.ts-diff-desc {
  flex: 1;
  min-width: 0;
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #4f6276;
}
.ts-toggles {
  display: flex;
  align-items: center;
  gap: 18px;
  padding-top: 6px;
  border-top: 1px dashed #ccd8e6;
}
.win7 button.ts-snd-btn {
  min-width: 0;
  min-height: 0;
  height: 24px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  cursor: pointer;
}
.ts-skip-chk {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #364a60;
  cursor: pointer;
}
.ts-skip-chk input[type='checkbox'] {
  position: static !important;
  opacity: 1 !important;
  appearance: auto !important;
  -webkit-appearance: auto !important;
  width: 13px;
  height: 13px;
  margin: 0;
  cursor: pointer;
}

/* 开机前彩蛋提示条 */
.ts-gag-alert {
  margin: 0 18px 10px;
  padding: 7px 12px;
  border: 1px solid #e4a49c;
  border-radius: 3px;
  background: #fff2f0;
  color: #b41e12;
  font-size: 12px;
  font-weight: 700;
}
.shake {
  animation: ts-shake 0.34s ease-in-out;
}
@keyframes ts-shake {
  0%, 100% { transform: translateX(0); }
  22% { transform: translateX(-6px); }
  50% { transform: translateX(6px); }
  78% { transform: translateX(-3px); }
}

/* 底部操作栏 */
.ts-foot {
  padding: 12px 18px;
  background: #e4edf7;
  border-top: 1px solid #c6d4e4;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.win7 button.ts-fake-start {
  position: relative;
  min-width: 230px;
  height: 44px;
  padding: 4px 28px 4px 14px;
  border: 1px solid #16822a;
  border-radius: 3px;
  background: linear-gradient(180deg, #52df66 0%, #26ad3e 54%, #1a8e2e 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  box-shadow: 0 3px 10px rgba(26, 142, 46, 0.32);
  cursor: pointer;
}
.win7 button.ts-fake-start::before,
.win7 button.ts-fake-start::after {
  content: none;
}
.win7 button.ts-fake-start:hover {
  filter: brightness(1.06);
}
.ts-fs-main {
  font-size: 13.5px;
  font-weight: 800;
  line-height: 17px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.26);
}
.ts-fs-sub {
  font-size: 10.5px;
  color: #e6ffea;
  line-height: 14px;
}
.ts-fs-ad {
  position: absolute;
  right: 5px;
  bottom: 3px;
  font-style: normal;
  font-size: 9.5px;
  color: rgba(255, 255, 255, 0.56);
}

.ts-real-area {
  display: flex;
  align-items: center;
  gap: 12px;
}
.ts-enter-hint {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #5c7086;
}
.win7 button.ts-real-start {
  min-width: 158px;
  height: 44px;
  padding: 0 24px;
  border: 1px solid #1256a4;
  border-radius: 3px;
  background: linear-gradient(180deg, #5eb2ff 0%, #247ee0 48%, #1666c4 52%, #2484e6 100%);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.65),
    0 4px 14px rgba(18, 86, 164, 0.42);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 1px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
  cursor: pointer;
}
.win7 button.ts-real-start::before,
.win7 button.ts-real-start::after {
  content: none;
}
.win7 button.ts-real-start:hover {
  filter: brightness(1.07);
}
.win7 button.ts-real-start:active {
  filter: brightness(0.95);
}

/* 经典底部水印与时间 */
.ts-bottom-brand {
  position: absolute;
  left: 50%;
  bottom: 12px;
  transform: translateX(-50%);
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(255, 255, 255, 0.9);
  font: 300 18px/1 'Segoe UI', 'Microsoft YaHei', sans-serif;
  text-shadow: 0 1px 8px rgba(0, 0, 0, 0.55);
}
.ts-bottom-brand b {
  font-weight: 700;
  margin-left: 2px;
}
.ts-bottom-brand sub {
  font-size: 11px;
  vertical-align: baseline;
  margin-left: 4px;
  opacity: 0.85;
}
.ts-bottom-meta {
  position: absolute;
  right: 18px;
  bottom: 14px;
  z-index: 2;
  font-size: 11.5px;
  color: rgba(226, 240, 255, 0.78);
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.55);
}
</style>
