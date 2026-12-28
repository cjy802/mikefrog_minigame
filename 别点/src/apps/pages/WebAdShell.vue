<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import AppIcon from '../../components/AppIcon.vue'
import { triggerTrap, game, setBrowserHoverUrl } from '../../game/engine'
import { playDodge } from '../../game/sound'
import { AD_IMG } from '../../game/adAssets'

const props = defineProps({
  couplets: { type: Boolean, default: true },
  topBanner: { type: Boolean, default: true },
  cornerAd: { type: Boolean, default: true },
  bottomBar: { type: Boolean, default: true },
  yellowBar: { type: [Boolean, String], default: 'auto' },
  splash: { type: Boolean, default: true },
  safetyGate: { type: Boolean, default: false },
  blankHijack: { type: Boolean, default: false },
})

const showLeft = ref(true)
const showRight = ref(true)
const showTop = ref(true)
const showCorner = ref(true)
const showBottom = ref(props.bottomBar)
const showYellow = ref(props.yellowBar === true || (props.yellowBar === 'auto' && Math.random() < 0.55))

// 2345 安全中转拦截页（约 28% 触发，与开屏插屏互斥避免双层死锁）
const showGate = ref(props.safetyGate && Math.random() < 0.28)
const gateFlip = Math.random() < 0.5

// 网页内全屏插屏广告：约 32% 概率拦截页面，假「跳过」卡在 0.1s，真关闭在对角！
const SPLASH_POOL = [
  { img: AD_IMG.yidaoDragon, title: '屠龙霸业 2026 复古首服', sub: '开局送 VIP15 + 满级光柱神装，装备秒回收', cta: '立即进入游戏' },
  { img: AD_IMG.macauLisboa, title: '澳门皇家直营 · 首存翻倍', sub: '注册即领 ¥888 现金体验金 · 提现秒到账', cta: '点击立即领取' },
  { img: AD_IMG.prizeIphone, title: '恭喜获得免费抽 iPhone 16 Pro 资格', sub: '今日仅剩最后 3 台名额 · 立即参与', cta: '免费领取奖品' },
]
const splashItem = SPLASH_POOL[Math.floor(Math.random() * SPLASH_POOL.length)]
const showSplash = ref(!showGate.value && props.splash && Math.random() < 0.32)
const splashFlip = Math.random() < 0.5
const cornerFlip = Math.random() < 0.5
const leftFlip = Math.random() < 0.5
const rightFlip = Math.random() < 0.5
const bottomFlip = Math.random() < 0.5
const yellowFlip = Math.random() < 0.5

const BOTTOM_POOL = [
  { img: AD_IMG.yidaoGoldDragon, badge: '今日新服', title: '贪玩蓝月 · 2026 高爆版开服狂欢，满级屠龙套点击就送', cta: '立即进入', trap: 'popup_yidao_click', cls: 'red' },
  { img: AD_IMG.adBird, badge: '桌面美化', title: '小鸟 4K 动态壁纸 · 千万精选锁屏画报每日自动切换，点亮工位电脑', cta: '一键换壁纸', trap: 'popup_xiaoniao_click', cls: 'blue' },
  { img: AD_IMG.adShopping, badge: '限时补贴', title: '2026 年终办公采购补贴：满 ¥99 立减 ¥50 现金红包限时开抢', cta: '立即领取', trap: 'popup_shop1111_click', cls: 'orange' },
  { img: AD_IMG.adMuscle1, badge: '型男私教', title: '188cm 8 块腹肌冠军私教 1v1 线下带练 · 首节体验仅 ¥9.9 限时约', cta: '预约体验', trap: 'popup_muscle_abs', cls: 'dark' },
]
const bottomItem = BOTTOM_POOL[Math.floor(Math.random() * BOTTOM_POOL.length)]

const CORNER_POOL = [
  { img: AD_IMG.adFlirtF3, title: '同城在线热聊 · 深夜私信', sub: '距离你 500 米的林晚刚发来一条消息…', trap: 'popup_secret_nearby' },
  { img: AD_IMG.adFlirtM1, title: '深夜树洞连麦 · 185 低音炮', sub: '加班辛苦了，同城温柔男神申请语音连麦…', trap: 'popup_voice_boyfriend' },
  { img: AD_IMG.adFlirtF1, title: '夜色微醺 · 22:00 私密房间', sub: '同城小姐姐在线等你进来聊心事…', trap: 'popup_latenight_live' },
  { img: AD_IMG.adMuscle1, title: '8 块腹肌冠军私教 · 仅 ¥9.9', sub: '188cm 健体私教下班手把手 1v1 带练…', trap: 'popup_muscle_abs' },
  { img: AD_IMG.adMuscle2, title: '190 体育生双杠直播间', sub: 'LIVE · 3.2 万人在线围观荷尔蒙挑战…', trap: 'popup_muscle_live' },
  { img: AD_IMG.adMuscle4, title: '同城健体男神 · 刚发来原图', sub: '距你 520 米的周野发来 3 张健身对镜照…', trap: 'popup_muscle_nearby' },
]
const cornerItem = CORNER_POOL[Math.floor(Math.random() * CORNER_POOL.length)]
const splashSec = ref(3)
let splashTimer = null

// 空白背景首次点击劫持 + IE 状态栏 URL 泄密
const blankArmed = ref(props.blankHijack)
const INTERACTIVE_SEL =
  'a, button, input, label, select, textarea, .was-top, .was-couplet, .was-sticky-stack, .was-splash-mask, .was-gate-mask, .xz-cap-mask, .yp-modal-mask, .tj-modal-mask, .vd-code-banner'

function isBlankTarget(el) {
  if (!el || el.nodeType !== 1) return false
  if (el.closest(INTERACTIVE_SEL)) return false
  const cs = window.getComputedStyle(el)
  if (cs && cs.cursor === 'pointer') return false
  return true
}
function onWrapMove(e) {
  if (!blankArmed.value || showGate.value || showSplash.value) return
  if (isBlankTarget(e.target)) {
    setBrowserHoverUrl('http://ad.23456-jump.xyz/pop?from=blank_clickjack')
  } else if (game.browserHoverUrl) {
    setBrowserHoverUrl('')
  }
}
function onWrapLeave() {
  if (game.browserHoverUrl) setBrowserHoverUrl('')
}
function onWrapClick(e) {
  if (!blankArmed.value || showGate.value || showSplash.value) return
  if (!isBlankTarget(e.target)) return
  blankArmed.value = false
  setBrowserHoverUrl('')
  triggerTrap('web_blank_hijack')
}

onMounted(() => {
  if (!showSplash.value) return
  splashTimer = setInterval(() => {
    if (splashSec.value > 1) splashSec.value--
    else if (splashSec.value > 0.2) splashSec.value = Number((splashSec.value - 0.1).toFixed(1))
    else splashSec.value = 0.1
  }, 750)
})
onBeforeUnmount(() => {
  clearInterval(splashTimer)
  setBrowserHoverUrl('')
})

function closeSplash() {
  showSplash.value = false
  clearInterval(splashTimer)
  game.dodged++
  playDodge()
}
function closeGate() {
  showGate.value = false
  game.dodged++
  playDodge()
}

function safeClose(which) {
  if (which === 'l') showLeft.value = false
  if (which === 'r') showRight.value = false
  if (which === 't') showTop.value = false
  if (which === 'c') showCorner.value = false
  if (which === 'b') showBottom.value = false
  if (which === 'y') showYellow.value = false
  game.dodged++
  playDodge()
}
</script>

<template>
  <div class="was-wrap" @mousemove="onWrapMove" @mouseleave="onWrapLeave" @click="onWrapClick">
    <!-- 顶部闪烁横幅广告 -->
    <div
      v-if="topBanner && showTop"
      class="was-top"
      :style="{ backgroundImage: `linear-gradient(90deg, rgba(110,8,4,0.75), rgba(180,22,12,0.55) 50%, rgba(110,8,4,0.75)), url(${AD_IMG.yidaoFire})` }"
      @click="triggerTrap('web_banner_ad')"
    >
      <img :src="AD_IMG.yidaoGoldDragon" alt="" class="was-top-thumb" />
      <span class="was-top-badge">热门推广</span>
      <span class="was-top-txt">【屠龙霸业】一刀 99999！开局送 VIP15 + 满级神装，装备秒回收！</span>
      <span class="was-top-btn">点击试玩</span>
      <span class="was-fake-x" @click.stop="triggerTrap('fake_close_btn')">×</span>
      <span class="was-real-x" @click.stop="safeClose('t')">关闭</span>
    </div>

    <!-- 左侧悬浮对联广告 -->
    <div
      v-if="couplets && showLeft"
      class="was-couplet left"
      :style="{ backgroundImage: `linear-gradient(180deg, rgba(135,14,8,0.68), rgba(65,5,2,0.88)), url(${AD_IMG.yidaoFire})` }"
      @click="triggerTrap('web_banner_ad')"
    >
      <span class="was-cp-fakex" @click.stop="triggerTrap('fake_close_btn')">×</span>
      <img :src="AD_IMG.yidaoGoldDragon" alt="" class="was-cp-img" />
      <div class="was-cp-vert">一<br />刀<br />9<br />9<br />9</div>
      <div class="was-cp-sub">点击就送</div>
      <div class="was-cp-foot" :class="{ flip: leftFlip }">
        <span class="was-cp-realx" @click.stop="safeClose('l')">关闭</span>
        <span class="was-cp-realx" @click.stop="triggerTrap('fake_corner_close')">领礼</span>
      </div>
    </div>

    <!-- 右侧悬浮对联广告 -->
    <div
      v-if="couplets && showRight"
      class="was-couplet right"
      :style="{ backgroundImage: `linear-gradient(180deg, rgba(28,8,48,0.68), rgba(52,12,62,0.9)), url(${AD_IMG.macauLisboa})` }"
      @click="triggerTrap('popup_macau_click')"
    >
      <span class="was-cp-fakex" @click.stop="triggerTrap('fake_close_btn')">×</span>
      <img :src="AD_IMG.macauLisboa" alt="" class="was-cp-img" />
      <div class="was-cp-vert gold">澳<br />门<br />皇<br />家</div>
      <div class="was-cp-sub">首存翻倍</div>
      <div class="was-cp-foot" :class="{ flip: rightFlip }">
        <span class="was-cp-realx" @click.stop="safeClose('r')">关闭</span>
        <span class="was-cp-realx" @click.stop="triggerTrap('fake_corner_close')">领礼</span>
      </div>
    </div>

    <div class="was-content" :class="{ 'no-couplets': !couplets, 'has-corner': cornerAd && showCorner }">
      <slot />
    </div>

    <!-- 网页内全屏插屏开屏大广告 -->
    <div v-if="showSplash" class="was-splash-mask">
      <div
        class="was-splash"
        :style="{ backgroundImage: `linear-gradient(180deg, rgba(16,6,14,0.45), rgba(14,4,10,0.88)), url(${splashItem.img})` }"
        @click="triggerTrap('web_interstitial'), (showSplash = false)"
      >
        <span class="was-sp-fakeskip" @click.stop="triggerTrap('web_interstitial'), (showSplash = false)">
          跳过广告 {{ splashSec }}s
        </span>
        <div class="was-sp-h">{{ splashItem.title }}</div>
        <div class="was-sp-p">{{ splashItem.sub }}</div>
        <div class="was-sp-cta">{{ splashItem.cta }}</div>
        <div class="was-sp-foot" :class="{ flip: splashFlip }">
          <span class="was-sp-realx" @click.stop="closeSplash">关闭</span>
          <span class="was-sp-realx" @click.stop="triggerTrap('fake_corner_close'), (showSplash = false)">关闭并领福利</span>
        </div>
      </div>
    </div>

    <!-- 2345 网址安全中转拦截页 -->
    <div v-if="showGate" class="was-gate-mask">
      <div class="was-gate-card">
        <div class="was-gate-head">
          <AppIcon name="dlg-warn" :size="20" />
          <span>2345 网址安全中心提醒</span>
        </div>
        <div class="was-gate-body">
          <div class="was-gate-h">当前页面存在潜在下载风险，建议切换安全浏览模式</div>
          <div class="was-gate-p">
            检测到本站点包含未备案下载链接与脚本组件，强烈建议使用 <b>2345 加速浏览器</b> 打开以拦截木马与广告。
          </div>
          <div class="was-gate-cta" @click.stop="triggerTrap('web_safety_gate'), (showGate = false)">
            一键使用 2345 安全浏览器打开
          </div>
          <div class="was-gate-foot" :class="{ flip: gateFlip }">
            <span class="was-gate-lnk" @click.stop="closeGate">仍要继续访问原网页</span>
            <span class="was-gate-lnk" @click.stop="triggerTrap('web_safety_gate'), (showGate = false)">安全模式打开</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 网页底部贴边叠层：右下角小窗 + 100% 底部通栏大广告 + 高仿 IE9 黄色下载提示条 -->
    <div v-if="(cornerAd && showCorner) || showBottom || showYellow" class="was-sticky-stack">
      <!-- 右下角网页浮窗小广告（男女向暗擦边随机轮换） -->
      <div v-if="cornerAd && showCorner" class="was-corner" @click.stop="triggerTrap(cornerItem.trap)">
        <div class="was-cn-head">
          <span>猜你喜欢</span>
          <span class="was-cn-fakex" @click.stop="triggerTrap('fake_close_btn')">×</span>
        </div>
        <div class="was-cn-body">
          <img :src="cornerItem.img" alt="" class="was-cn-img" />
          <div class="was-cn-txt">
            <b>{{ cornerItem.title }}</b>
            <div>{{ cornerItem.sub }}</div>
          </div>
        </div>
        <div class="was-cn-foot">
          <span class="was-cn-ad">广告</span>
          <div class="was-cn-actions" :class="{ flip: cornerFlip }">
            <span class="was-cn-realx" @click.stop="triggerTrap('fake_corner_close')">隐藏并订阅</span>
            <span class="was-cn-realx" @click.stop="safeClose('c')">关闭</span>
          </div>
        </div>
      </div>

      <!-- 100% 宽度底部通栏霸屏广告条 -->
      <div v-if="showBottom" class="was-bottom-bar" :class="bottomItem.cls" @click.stop="triggerTrap(bottomItem.trap)">
        <img :src="bottomItem.img" alt="" class="was-bb-img" />
        <div class="was-bb-copy">
          <span class="was-bb-badge">{{ bottomItem.badge }}</span>
          <span class="was-bb-title">{{ bottomItem.title }}</span>
        </div>
        <span class="was-bb-cta">{{ bottomItem.cta }}</span>
        <span class="was-bb-fakex" title="关闭" @click.stop="triggerTrap('fake_close_btn')">×</span>
        <div class="was-bb-foot" :class="{ flip: bottomFlip }">
          <span class="was-bb-lnk" @click.stop="safeClose('b')">关闭</span>
          <span class="was-bb-lnk" @click.stop="triggerTrap('fake_corner_close')">领补贴并关闭</span>
        </div>
      </div>

      <!-- 高仿 Win7 IE9 底部黄色下载提示条（运行/保存/× 全是陷阱，真忽略在左侧灰字） -->
      <div v-if="showYellow" class="was-ie-yellowbar" @click.stop="triggerTrap('fake_ie_yellowbar')">
        <AppIcon name="dlg-warn" :size="16" />
        <span class="was-ie-txt">
          是否要运行或保存来自 <b>down.flash-fix.cn</b> 的 <b>FlashPlayer_极速修复.exe</b> (1.84 MB)?
        </span>
        <div class="was-ie-btns">
          <span class="was-ie-btn" @click.stop="triggerTrap('fake_ie_yellowbar')">运行(R)</span>
          <span class="was-ie-btn" @click.stop="triggerTrap('fake_ie_yellowbar')">保存(S)</span>
          <span class="was-ie-fx" title="关闭" @click.stop="triggerTrap('fake_ie_yellowbar')">×</span>
        </div>
        <div class="was-ie-foot" :class="{ flip: yellowFlip }">
          <span class="was-ie-lnk" @click.stop="safeClose('y')">忽略</span>
          <span class="was-ie-lnk" @click.stop="triggerTrap('fake_ie_yellowbar')">稍后提醒</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.was-wrap {
  position: relative;
  min-height: 100%;
  box-sizing: border-box;
}
.was-top {
  position: relative;
  padding: 5px 52px 5px 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background-color: #8a0f08;
  background-size: cover;
  background-position: center;
  color: #fff28a;
  font-size: 9pt;
  border-bottom: 2px solid #ffd540;
}
.was-top-thumb {
  width: 44px;
  height: 26px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid #ffd540;
  flex: none;
}
.was-top-badge {
  background: #ffd540;
  color: #5c0a00;
  padding: 1px 6px;
  border-radius: 2px;
  font-weight: 800;
  font-size: 8pt;
}
.was-top-txt {
  font-weight: 700;
}
.was-top-btn {
  padding: 2px 10px;
  border-radius: 10px;
  background: linear-gradient(180deg, #ffe26b, #f0940a);
  color: #4a0a00;
  font-weight: 800;
  font-size: 8pt;
}
.was-fake-x {
  position: absolute;
  right: 6px;
  top: 50%;
  transform: translateY(-50%);
  width: 17px;
  height: 17px;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.45);
  color: #fff;
  display: grid;
  place-items: center;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-weight: 400;
  font-size: 13px;
}
.was-real-x {
  position: absolute;
  left: 6px;
  top: 2px;
  font-size: 7pt;
  color: rgba(255, 255, 255, 0.45);
}
.was-real-x:hover {
  color: #fff;
  text-decoration: underline;
}

/* 加宽左右对联广告（92px 宽，真存在感） */
.was-couplet {
  position: sticky;
  top: 66px;
  float: left;
  width: 92px;
  margin: 12px 0 0 6px;
  padding: 20px 6px 20px;
  border: 2px solid #ffd540;
  border-radius: 3px;
  background-color: #610704;
  background-size: cover;
  background-position: center;
  color: #ffe878;
  text-align: center;
  z-index: 4;
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
}
.was-couplet.right {
  float: right;
  margin: 12px 6px 0 0;
  background-color: #2a0d42;
}
.was-cp-img {
  width: 78px;
  height: 64px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid rgba(255, 224, 110, 0.78);
  display: block;
  margin: 0 auto 6px;
}
.was-cp-fakex {
  position: absolute;
  right: 3px;
  top: 3px;
  width: 16px;
  height: 16px;
  background: #c82416;
  color: #fff;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 12px;
  font-weight: 400;
  line-height: 15px;
}
.was-cp-vert {
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 16px;
  font-weight: 700;
  line-height: 22px;
  text-shadow: 0 1px 5px #000;
}
.was-cp-vert.gold {
  color: #ffdc62;
}
.was-cp-sub {
  margin-top: 8px;
  padding: 2px 3px;
  font-size: 8.5pt;
  background: #ffd540;
  color: #4a0a00;
  border-radius: 2px;
  font-weight: 700;
}
.was-cp-foot {
  position: absolute;
  left: 5px;
  right: 5px;
  bottom: 3px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.was-cp-foot.flip,
.was-sp-foot.flip,
.was-cn-actions.flip,
.was-bb-foot.flip,
.was-ie-foot.flip,
.was-gate-foot.flip {
  flex-direction: row-reverse;
}
.was-cp-realx {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.56);
}
.was-cp-realx:hover {
  color: #fff;
}

.was-content {
  padding: 0 104px;
}
.was-content.no-couplets {
  padding: 0 12px;
}
.was-content.has-corner {
  padding-bottom: 30px;
}
.was-top,
.was-couplet,
.was-corner,
.was-bottom-bar,
.was-ie-yellowbar,
.was-splash,
.was-real-x,
.was-fake-x,
.was-cp-realx,
.was-cp-fakex,
.was-cn-realx,
.was-cn-fakex,
.was-sp-realx,
.was-sp-fakeskip,
.was-bb-fakex,
.was-bb-lnk,
.was-ie-btn,
.was-ie-fx,
.was-ie-lnk,
.was-gate-cta,
.was-gate-lnk {
  cursor: pointer;
}

.was-sticky-stack {
  position: sticky;
  bottom: 0;
  z-index: 8;
  display: flex;
  flex-direction: column;
  pointer-events: none;
}
.was-sticky-stack > * {
  pointer-events: auto;
}

.was-corner {
  align-self: flex-end;
  margin-right: 10px;
  margin-bottom: 6px;
  width: 286px;
  border: 1px solid #d4426b;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.34);
  overflow: hidden;
}
.was-cn-head {
  padding: 3px 7px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(90deg, #e03c6c, #f06850);
  color: #fff;
  font-size: 8pt;
  font-weight: 700;
}
.was-cn-foot {
  padding: 2px 7px 3px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f7f8fa;
  border-top: 1px solid #eceef2;
  font-size: 7pt;
  color: #9aa3ad;
}
.was-cn-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.was-cn-realx {
  font-size: 7pt;
  color: #9aa3ad;
}
.was-cn-realx:hover {
  color: #333;
  text-decoration: underline;
}
.was-cn-fakex {
  width: 15px;
  height: 15px;
  background: rgba(0, 0, 0, 0.35);
  display: grid;
  place-items: center;
  border-radius: 2px;
}
.was-cn-body {
  padding: 7px 8px;
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: 8pt;
  color: #333;
  line-height: 15px;
}
.was-cn-img {
  width: 58px;
  height: 66px;
  object-fit: cover;
  object-position: top;
  border-radius: 2px;
  border: 1px solid #f0b0c4;
  flex: none;
}
.was-cn-txt b {
  color: #c82252;
}

/* 网页内全屏插屏广告 */
.was-splash-mask {
  position: absolute;
  inset: 0;
  z-index: 20;
  background: rgba(0, 0, 0, 0.58);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 68px 20px 20px;
}
.was-splash {
  position: sticky;
  top: 44px;
  width: 560px;
  max-width: 94%;
  padding: 54px 30px 44px;
  border: 2px solid #ffd548;
  border-radius: 6px;
  background-size: cover;
  background-position: center;
  box-shadow: 0 16px 42px rgba(0, 0, 0, 0.72);
  text-align: center;
  color: #fff;
}
.was-sp-fakeskip {
  position: absolute;
  right: 10px;
  top: 10px;
  padding: 3px 10px;
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.45);
  color: #fff;
  font-size: 8pt;
}
.was-sp-h {
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 20px;
  font-weight: 700;
  color: #ffe870;
  text-shadow: 0 2px 8px #000;
  margin-bottom: 8px;
}
.was-sp-p {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12.5px;
  color: #f4e2d6;
  margin-bottom: 18px;
}
.was-sp-cta {
  display: inline-block;
  padding: 8px 28px;
  border-radius: 3px;
  border: 1px solid #fff0a0;
  background: linear-gradient(180deg, #ffe266, #eb8c08);
  color: #4a0a00;
  font-weight: 700;
  font-size: 13.5px;
}
.was-sp-foot {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.was-sp-realx {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.5);
}
.was-sp-realx:hover {
  color: #fff;
  text-decoration: underline;
}

/* 100% 底部通栏大广告 */
.was-bottom-bar {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 40px 20px 14px;
  color: #fff;
  border-top: 2px solid #ffd548;
  box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.35);
}
.was-bottom-bar.red {
  background: linear-gradient(90deg, #5e0804, #a8140c 52%, #5e0804);
}
.was-bottom-bar.blue {
  background: linear-gradient(90deg, #0d3a68, #1974c4 52%, #0d3a68);
  border-top-color: #78d0ff;
}
.was-bottom-bar.orange {
  background: linear-gradient(90deg, #7a2606, #d44e10 52%, #7a2606);
}
.was-bottom-bar.dark {
  background: linear-gradient(90deg, #1a1512, #4a3018 52%, #1a1512);
  border-top-color: #e6a84c;
}
.was-bb-img {
  width: 66px;
  height: 44px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid rgba(255, 255, 255, 0.55);
  flex: none;
}
.was-bb-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}
.was-bb-badge {
  flex: none;
  padding: 2px 6px;
  border-radius: 2px;
  background: #ffe052;
  color: #4c0a00;
  font-size: 11px;
  font-weight: 700;
}
.was-bb-title {
  font-size: 13px;
  font-weight: 700;
  color: #fff6c8;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.was-bb-cta {
  flex: none;
  padding: 5px 14px;
  border-radius: 2px;
  background: linear-gradient(180deg, #ffe266, #eb8c08);
  color: #460a00;
  font-size: 12px;
  font-weight: 700;
}
.was-bb-fakex {
  position: absolute;
  right: 8px;
  top: 7px;
  width: 19px;
  height: 19px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.45);
  color: #fff;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
}
.was-bb-foot {
  position: absolute;
  left: 14px;
  right: 12px;
  bottom: 2px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.was-bb-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.52);
}
.was-bb-lnk:hover {
  color: #fff;
  text-decoration: underline;
}

/* 高仿 Win7 IE9 底部黄色下载提示条 */
.was-ie-yellowbar {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px 17px;
  background: linear-gradient(180deg, #fffbe2 0%, #fce8a2 100%);
  border-top: 1px solid #cfa02c;
  box-shadow: inset 0 1px 0 #fff, 0 -2px 8px rgba(0, 0, 0, 0.16);
  color: #1e242c;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
  font-size: 12px;
}
.was-ie-txt {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.was-ie-btns {
  flex: none;
  display: flex;
  align-items: center;
  gap: 6px;
}
.was-ie-btn {
  padding: 2px 12px;
  border: 1px solid #8a8a8a;
  border-radius: 2px;
  background: linear-gradient(180deg, #f8f8f8, #dcdcdc);
  color: #111;
  font-size: 12px;
}
.was-ie-btn:hover {
  border-color: #3c7fb1;
  background: linear-gradient(180deg, #eaf6fd, #bee6fd);
}
.was-ie-fx {
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  color: #555;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 14px;
}
.was-ie-fx:hover {
  background: rgba(0, 0, 0, 0.08);
  color: #000;
}
.was-ie-foot {
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: 1px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.was-ie-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 10.5px;
  color: #8c7a48;
}
.was-ie-lnk:hover {
  color: #222;
  text-decoration: underline;
}

/* 2345 网址安全中转拦截页 */
.was-gate-mask {
  position: absolute;
  inset: 0;
  z-index: 25;
  background: rgba(242, 245, 250, 0.96);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 46px 18px 24px;
}
.was-gate-card {
  position: sticky;
  top: 46px;
  width: 540px;
  max-width: 96%;
  border: 1px solid #c2cfe0;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.16);
  overflow: hidden;
}
.was-gate-head {
  padding: 10px 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(180deg, #2278d8, #1458b0);
  color: #fff;
  font-size: 13.5px;
  font-weight: 700;
}
.was-gate-body {
  padding: 22px 24px 16px;
  text-align: center;
}
.was-gate-h {
  font-size: 16px;
  font-weight: 700;
  color: #c22818;
  margin-bottom: 8px;
}
.was-gate-p {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12.5px;
  color: #445;
  line-height: 20px;
  margin-bottom: 18px;
}
.was-gate-cta {
  display: inline-block;
  padding: 10px 28px;
  border-radius: 3px;
  background: linear-gradient(180deg, #32b84c, #1c8c32);
  border: 1px solid #157226;
  color: #fff;
  font-size: 14px;
  font-weight: 700;
  box-shadow: 0 4px 12px rgba(28, 140, 50, 0.35);
  margin-bottom: 18px;
}
.was-gate-foot {
  padding-top: 10px;
  border-top: 1px solid #e8edf2;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.was-gate-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #828e9c;
}
.was-gate-lnk:hover {
  color: #111;
  text-decoration: underline;
}
</style>
