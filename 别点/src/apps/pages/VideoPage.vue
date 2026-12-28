<script setup>
import { ref, onBeforeUnmount } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap, completeVideoCode, game } from '../../game/engine'
import { playDodge } from '../../game/sound'
import { AD_IMG } from '../../game/adAssets'

defineProps({ go: Function })

const playing = ref(false)
const sec = ref(0)
const midAd = ref(false)
const midAdShown = ref(false)
const finished = ref(game.tasks[3].detail.gotCode)
const codeBannerShown = ref(false)
const codeBannerFlip = Math.random() < 0.5
const midFlip = Math.random() < 0.5
const ctrlTrapShown = ref(false)
let ctrlTrapTimer = null
let timer = null

function onHoverCtrl() {
  if (ctrlTrapShown.value || playing.value || finished.value) return
  clearTimeout(ctrlTrapTimer)
  ctrlTrapTimer = setTimeout(() => (ctrlTrapShown.value = true), 140)
}

const SLIDES = [
  '第 1 步：删掉花哨艺术字，每页最多保留 3 个核心结论',
  '第 2 步：严守网格对齐，表格统一使用浅灰细边框',
  '第 3 步：结论置顶先行，用加粗数字突出关键业绩',
  '教程完毕 · 本周周报模板暗号：WIN7-2026',
]

const UP_NEXT = [
  { title: '深夜直播：同城美女主播在线连麦互动', meta: 'LIVE · 2.4万人在看', img: AD_IMG.datingCosplay, top: true, trap: 'popup_macau_click' },
  { title: '一刀 99999 满屏光柱实机演示视频', meta: '03:24 · 89万播放', img: AD_IMG.yidaoGoldDragon, trap: 'popup_yidao_click' },
  { title: 'Win7 电脑看视频卡顿？10 秒提速教程', meta: '02:11 · 推广', img: AD_IMG.cleanerHdd, trap: 'popup_cleaner_click' },
  { title: '实拍重庆老火锅深夜排长队，神秘嘉宾现身', meta: '04:08 · 41万播放', img: AD_IMG.newsHotpot, trap: 'popup_mininews_click' },
]

function startRealPlay() {
  if (finished.value) return
  if (playing.value) {
    playing.value = false
    clearInterval(timer)
    midAd.value = true
    return
  }
  playing.value = true
  midAd.value = false
  timer = setInterval(() => {
    sec.value++
    if (sec.value === 3 && !midAdShown.value) {
      midAdShown.value = true
      midAd.value = true
      playing.value = false
      clearInterval(timer)
      return
    }
    if (sec.value >= 6) {
      playing.value = false
      finished.value = true
      clearInterval(timer)
      // 教程结束亮出暗号的瞬间，广告条精准盖住 WIN7-2026，必须干净关闭才能读出暗号！
      codeBannerShown.value = true
    }
  }, 1000)
}

function closeCodeBanner() {
  codeBannerShown.value = false
  game.dodged++
  playDodge()
  completeVideoCode()
}

function closeMidAd() {
  midAd.value = false
  game.dodged++
  playDodge()
  startRealPlay()
}

onBeforeUnmount(() => {
  clearInterval(timer)
  clearTimeout(ctrlTrapTimer)
})
</script>

<template>
  <WebAdShell blank-hijack safety-gate :yellow-bar="true">
    <div class="vd-shell">
      <!-- 经典 2010s 视频门户顶栏 -->
      <header class="vd-head">
        <div class="vd-logo">▶ <b>五六七视频</b></div>
        <nav class="vd-nav">
          <span @click="go('http://www.xingkong.cn/')">首页</span>
          <span @click="triggerTrap('popup_mininews_click')">电视剧</span>
          <span @click="triggerTrap('popup_mininews_click')">电影</span>
          <span @click="triggerTrap('popup_macau_click')">直播</span>
          <span class="on">职场教程</span>
          <span @click="triggerTrap('popup_yidao_click')">游戏</span>
        </nav>
        <span class="vd-vip-pill" @click="triggerTrap('video_midroll_ad')">VIP 开通会员免广告</span>
      </header>

      <div class="vd-crumb">职场教程 &gt; Office 办公技能 &gt; <b>3 分钟学会做一个像样的 PPT · 2026 年终周报模板课</b></div>

      <!-- 经典左播放器 + 右播放列表两栏 -->
      <div class="vd-cols">
        <main class="vd-main">
          <div class="vd-player">
            <div class="vd-screen">
              <template v-if="finished">
                <div class="vd-code-box">
                  <div class="vd-done-tag">✔ 教程播放完毕</div>
                  <div class="vd-slide-txt">本周周报模板暗号：</div>
                  <div class="vd-secret">WIN7-2026</div>
                  <div class="vd-tip">请将暗号写进周报并用记事本保存后发给主管</div>
                </div>
                <!-- 精准盖住暗号 WIN7-2026 的悬浮礼包广告条 -->
                <div v-if="codeBannerShown" class="vd-code-banner" @click.stop="triggerTrap('video_code_banner')">
                  <span class="vd-cb-fx" @click.stop="triggerTrap('fake_close_btn')">×</span>
                  <div class="vd-cb-h">恭喜看完教程！免费领取 2026 职场 PPT 大礼包</div>
                  <div class="vd-cb-cta">立即免费领取</div>
                  <div class="vd-cb-foot" :class="{ flip: codeBannerFlip }">
                    <span class="vd-cb-lnk" @click.stop="closeCodeBanner">关闭</span>
                    <span class="vd-cb-lnk" @click.stop="triggerTrap('video_code_banner')">领礼包并关闭</span>
                  </div>
                </div>
              </template>

              <template v-else-if="playing">
                <div class="vd-playing">
                  <div class="vd-slide-num">PPT 排版速成教程 · 00:0{{ sec }} / 00:06</div>
                  <div class="vd-slide-txt">{{ SLIDES[Math.min(2, Math.floor(sec / 2))] }}</div>
                </div>
              </template>

              <!-- 屏幕中央大绿假播放键 -->
              <template v-else-if="!midAd">
                <div class="vd-fake-overlay" @click="triggerTrap('video_fake_play')">
                  <div class="vd-fake-play-btn">▶ 立即高清免费播放</div>
                  <small>1080P 蓝光极速播放通道</small>
                </div>
              </template>

              <!-- 中插贴片广告（克制关闭按钮） -->
              <div
                v-if="midAd"
                class="vd-mid-ad"
                :style="{ backgroundImage: `linear-gradient(180deg, rgba(46,6,4,0.45), rgba(84,8,4,0.84)), url(${AD_IMG.yidaoDragon})` }"
                @click="triggerTrap('video_midroll_ad')"
              >
                <span class="vd-ad-fakex" @click.stop="triggerTrap('fake_close_btn')">×</span>
                <div class="vd-ad-title">屠龙宝刀 · 暂停也要砍一刀</div>
                <div class="vd-ad-cta">开通 VIP 立即跳过广告</div>
                <div class="vd-ad-foot" :class="{ flip: midFlip }">
                  <span class="vd-ad-realx" @click.stop="closeMidAd">关闭</span>
                  <span class="vd-ad-realx" @click.stop="triggerTrap('fake_corner_close')">关闭并领会员</span>
                </div>
              </div>
            </div>

            <!-- 真正的底部原生视频控制条（鼠标移近时上方突然冒出悬浮会员条拦截！） -->
            <div class="vd-controls-wrap" @mouseenter="onHoverCtrl">
              <div v-if="ctrlTrapShown && !playing && !finished" class="vd-ctrl-ambush" @click="triggerTrap('video_midroll_ad')">
                <span>VIP 免费试用极速画质加速通道 · 跳过 99 秒片头广告</span>
                <em @click.stop="ctrlTrapShown = false">×</em>
              </div>
              <div class="vd-controls">
                <button type="button" class="vd-ctrl-play" @click="startRealPlay">
                  {{ playing ? '❚❚ 暂停' : '▶ 播放' }}
                </button>
                <div class="vd-bar">
                  <div class="vd-bar-fill" :style="{ width: `${Math.min(100, (sec / 6) * 100)}%` }"></div>
                </div>
                <span class="vd-time">00:0{{ sec }} / 00:06</span>
              </div>
            </div>
          </div>

          <!-- 播放页下方互动栏 -->
          <div class="vd-actions">
            <h1>3 分钟学会做一个像样的 PPT · 2026 年终周报模板课</h1>
            <div class="vd-act-row">
              <span>▶ 12.8万次播放</span>
              <span>👍 1.2万</span>
              <span>⭐ 收藏</span>
              <span>↗ 分享</span>
              <span class="vd-dl-app" @click="triggerTrap('xiazai_fake_btn')">⬇ 极速客户端缓存</span>
            </div>
          </div>

          <!-- 相关推荐 -->
          <div class="vd-rec">
            <div class="vd-rec-title">相关推荐</div>
            <div class="vd-rec-grid">
              <div class="vd-rec-card" @click="triggerTrap('popup_macau_click')">
                <div class="vd-rec-thumb">
                  <img :src="AD_IMG.datingCosplay" alt="" class="top-crop" />
                  <span class="vd-rec-badge live">LIVE</span>
                </div>
                <div class="vd-rec-cap">深夜热播：美女主播在线互动</div>
              </div>
              <div class="vd-rec-card" @click="triggerTrap('popup_yidao_click')">
                <div class="vd-rec-thumb">
                  <img :src="AD_IMG.yidaoGoldDragon" alt="" />
                  <span class="vd-rec-badge">HD 03:24</span>
                </div>
                <div class="vd-rec-cap">一刀 999 满屏光柱实机演示</div>
              </div>
              <div class="vd-rec-card" @click="triggerTrap('popup_cleaner_click')">
                <div class="vd-rec-thumb">
                  <img :src="AD_IMG.cleanerHdd" alt="" />
                  <span class="vd-rec-badge">推广</span>
                </div>
                <div class="vd-rec-cap">看视频卡顿？一键加速清理</div>
              </div>
            </div>
          </div>
        </main>

        <!-- 右侧播放列表栏 -->
        <aside class="vd-side">
          <div class="vd-side-h">接下来播放</div>
          <div class="vd-up-list">
            <div v-for="u in UP_NEXT" :key="u.title" class="vd-up-item" @click="triggerTrap(u.trap)">
              <img :src="u.img" alt="" :class="{ top: u.top }" />
              <div>
                <div class="vd-up-t">{{ u.title }}</div>
                <div class="vd-up-m">{{ u.meta }}</div>
              </div>
            </div>
          </div>
          <div class="vd-side-banner" @click="triggerTrap('popup_macau_click')">
            <img :src="AD_IMG.macauLisboa" alt="" />
            <div>澳门直营首存翻倍 · 秒到账</div>
          </div>
        </aside>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.vd-shell {
  background: #f5f6f8;
  color: #222;
  padding-bottom: 28px;
}
.vd-head {
  padding: 8px 14px;
  display: flex;
  align-items: center;
  gap: 18px;
  background: #22252c;
  color: #fff;
}
.vd-logo {
  font-size: 12.5pt;
  color: #ff4a9e;
}
.vd-logo b {
  color: #fff;
  margin-left: 3px;
}
.vd-nav {
  display: flex;
  gap: 14px;
  font-size: 8.5pt;
  color: #cbd2dc;
}
.vd-nav span.on {
  color: #ff66b2;
  font-weight: 700;
}
.vd-nav span:hover {
  color: #fff;
}
.vd-vip-pill {
  margin-left: auto;
  padding: 2px 10px;
  border-radius: 12px;
  background: linear-gradient(90deg, #ffe270, #f2a824);
  color: #5c1a00;
  font-weight: 800;
  font-size: 8pt;
}

.vd-crumb {
  padding: 7px 14px;
  font-size: 8pt;
  color: #778;
}
.vd-crumb b {
  color: #333;
  font-weight: 400;
}

.vd-cols {
  display: flex;
  gap: 12px;
  padding: 0 12px;
  align-items: flex-start;
}
.vd-main {
  flex: 1;
  min-width: 0;
}
.vd-player {
  border: 1px solid #1e2228;
  background: #0e1218;
  overflow: hidden;
}
.vd-screen {
  position: relative;
  height: 256px;
  display: grid;
  place-items: center;
  background: radial-gradient(circle at 50% 45%, #243448, #0e151f);
  color: #fff;
}
.vd-fake-overlay {
  text-align: center;
  padding: 20px;
}
.vd-fake-play-btn {
  display: inline-block;
  padding: 13px 30px;
  border-radius: 8px;
  border: 2px solid #96ff9e;
  background: linear-gradient(180deg, #52e664, #1ea632);
  color: #fff;
  font-size: 13.5pt;
  font-weight: 800;
  box-shadow: 0 0 24px rgba(60, 224, 80, 0.5);
  margin-bottom: 10px;
}
.vd-fake-overlay small {
  display: block;
  font-size: 8pt;
  color: rgba(255, 255, 255, 0.55);
}
.vd-playing,
.vd-code-box {
  text-align: center;
  padding: 20px 24px;
}
.vd-slide-num {
  font-size: 8.5pt;
  color: #82c8ff;
  margin-bottom: 10px;
}
.vd-slide-txt {
  font-size: 13pt;
  font-weight: 700;
  color: #fff;
}
.vd-done-tag {
  color: #5ee678;
  font-weight: 700;
  margin-bottom: 6px;
}
.vd-secret {
  margin: 8px auto;
  display: inline-block;
  padding: 5px 22px;
  border-radius: 4px;
  background: #ffe052;
  color: #3d1800;
  font-size: 17pt;
  font-weight: 900;
  letter-spacing: 2px;
}
.vd-tip {
  font-size: 8.5pt;
  color: #c8ddf2;
  margin-top: 4px;
}
.vd-mid-ad {
  position: absolute;
  inset: 14px 36px;
  border: 2px solid #ffd440;
  border-radius: 5px;
  background-color: #3a0404;
  background-size: cover;
  background-position: center;
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
}
.vd-ad-fakex {
  position: absolute;
  right: 7px;
  top: 7px;
  width: 20px;
  height: 20px;
  background: #e02010;
  color: #fff;
  font-weight: 700;
  display: grid;
  place-items: center;
}
.vd-ad-title {
  font-size: 13.5pt;
  font-weight: 900;
  color: #ffe866;
  text-shadow: 0 2px 6px #000;
}
.vd-ad-cta {
  padding: 7px 20px;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffe266, #eb8c08);
  color: #4a0a00;
  font-weight: 800;
  font-size: 9.5pt;
}
.vd-ad-foot {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 7px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.vd-ad-foot.flip {
  flex-direction: row-reverse;
}
.vd-ad-realx {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.52);
}
.vd-ad-realx:hover {
  color: #fff;
  text-decoration: underline;
}

.vd-controls-wrap {
  position: relative;
}
.vd-ctrl-ambush {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 32px;
  padding: 6px 10px;
  background: linear-gradient(90deg, rgba(230, 128, 12, 0.95), rgba(216, 48, 36, 0.95));
  color: #fff;
  font-size: 8pt;
  font-weight: 700;
  display: flex;
  justify-content: space-between;
  align-items: center;
  animation: fly-in 0.12s ease-out;
}
.vd-ctrl-ambush em {
  font-style: normal;
  padding: 0 5px;
  opacity: 0.72;
}
.vd-controls {
  height: 32px;
  padding: 0 10px;
  background: linear-gradient(180deg, #323840, #1e2228);
  display: flex;
  align-items: center;
  gap: 10px;
  color: #ddd;
}
.win7 button.vd-ctrl-play {
  min-width: 60px;
  height: 22px;
  min-height: 0;
  padding: 0 8px;
  background: #46505c;
  border: 1px solid #667280;
  color: #fff;
  font-size: 8.5pt;
}
.win7 button.vd-ctrl-play::before,
.win7 button.vd-ctrl-play::after {
  content: none;
}
.vd-bar {
  flex: 1;
  height: 6px;
  border-radius: 3px;
  background: #4a525c;
  overflow: hidden;
}
.vd-bar-fill {
  height: 100%;
  background: #3aa0f2;
  transition: width 0.3s;
}
.vd-time {
  font-size: 8pt;
  color: #aaa;
}

.vd-actions {
  padding: 10px 12px;
  background: #fff;
  border: 1px solid #e2e7ee;
  border-top: 0;
  margin-bottom: 10px;
}
.vd-actions h1 {
  margin: 0 0 6px;
  font-size: 11.5pt;
  color: #162436;
}
.vd-act-row {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 8pt;
  color: #667;
}
.vd-dl-app {
  margin-left: auto;
  padding: 2px 8px;
  border-radius: 3px;
  background: #fff0f6;
  border: 1px solid #f0b8d2;
  color: #c22868;
  font-weight: 700;
}

.vd-rec {
  padding: 10px 12px;
  background: #fff;
  border: 1px solid #e2e7ee;
}
.vd-rec-title {
  font-weight: 700;
  font-size: 9pt;
  margin-bottom: 8px;
  color: #222;
}
.vd-rec-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.vd-rec-card {
  border-radius: 3px;
  border: 1px solid #e6e9ef;
  background: #fff;
  color: #222;
  font-size: 8pt;
  overflow: hidden;
}
.vd-rec-thumb {
  position: relative;
  height: 76px;
  background: #141820;
}
.vd-rec-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.vd-rec-thumb img.top-crop {
  object-position: center 15%;
}
.vd-rec-badge {
  position: absolute;
  right: 4px;
  bottom: 4px;
  padding: 1px 4px;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.72);
  color: #fff;
  font-size: 7pt;
  font-weight: 700;
}
.vd-rec-badge.live {
  background: #e5204c;
}
.vd-rec-cap {
  padding: 5px 7px;
}

.vd-side {
  flex: none;
  width: 210px;
  background: #fff;
  border: 1px solid #e2e7ee;
  padding: 10px;
}
.vd-side-h {
  font-size: 9pt;
  font-weight: 700;
  padding-bottom: 6px;
  margin-bottom: 8px;
  border-bottom: 1px solid #eef1f5;
}
.vd-up-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 10px;
}
.vd-up-item {
  display: flex;
  gap: 7px;
  align-items: flex-start;
}
.vd-up-item img {
  width: 72px;
  height: 46px;
  object-fit: cover;
  border-radius: 2px;
  flex: none;
}
.vd-up-item img.top {
  object-position: center 15%;
}
.vd-up-t {
  font-size: 8pt;
  color: #222;
  line-height: 14px;
}
.vd-up-m {
  font-size: 7pt;
  color: #88929e;
  margin-top: 2px;
}
.vd-side-banner {
  border: 1px solid #e6c478;
  overflow: hidden;
  background: #240c36;
  color: #ffe278;
  font-size: 8pt;
  font-weight: 700;
  text-align: center;
}
.vd-side-banner img {
  width: 100%;
  height: 76px;
  object-fit: cover;
  display: block;
}
.vd-side-banner div {
  padding: 5px;
}
.vd-nav span,
.vd-vip-pill,
.vd-fake-overlay,
.vd-mid-ad,
.vd-ad-fakex,
.vd-ad-realx,
.vd-ctrl-ambush,
.win7 button.vd-ctrl-play,
.vd-dl-app,
.vd-rec-card,
.vd-up-item,
.vd-side-banner,
.vd-code-banner,
.vd-cb-fx,
.vd-cb-lnk {
  cursor: pointer;
}
.vd-code-banner {
  position: absolute;
  left: 14px;
  right: 14px;
  top: 50%;
  transform: translateY(-50%);
  padding: 14px 26px 24px;
  border: 2px solid #ffd448;
  border-radius: 3px;
  background: linear-gradient(90deg, #b81610, #e64616 55%, #b81610);
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.78);
  text-align: center;
  z-index: 6;
  animation: fly-in 0.16s ease-out;
}
.vd-cb-fx {
  position: absolute;
  right: 6px;
  top: 5px;
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  background: rgba(0, 0, 0, 0.36);
  color: #fff;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
}
.vd-cb-h {
  font-size: 13.5px;
  font-weight: 700;
  color: #fff498;
  margin-bottom: 8px;
}
.vd-cb-cta {
  display: inline-block;
  padding: 4px 20px;
  border-radius: 2px;
  background: linear-gradient(180deg, #ffe266, #eb8c08);
  color: #460a00;
  font-size: 12px;
  font-weight: 700;
}
.vd-cb-foot {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 3px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.vd-cb-foot.flip {
  flex-direction: row-reverse;
}
.vd-cb-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: rgba(255, 240, 210, 0.62);
}
.vd-cb-lnk:hover {
  color: #fff;
  text-decoration: underline;
}
</style>
