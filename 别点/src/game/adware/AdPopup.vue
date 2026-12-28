<script setup>
import AppIcon from '../../components/AppIcon.vue'
import AdPopupExtra from './AdPopupExtra.vue'
import { stage } from '../../desktop/store'
import { game, closeAdPopup, triggerTrap, spawnPopup, advanceShutdownStage } from '../engine'
import { AD_IMG, NEWS_STORY_IMG } from '../adAssets'

// 假关闭键：九头蛇弹窗会一变二，其余直接中招！
function onFakeClose(p) {
  if (p.kind === 'yidao999' && p.trick === 'hydra') {
    triggerTrap('fake_close_btn', { noPopup: true })
    closeAdPopup(p.id, false)
    spawnPopup('yidao999', { trick: 'fake-x', allowDuplicate: true, x: Math.max(12, p.x - 45), y: Math.max(24, p.y - 32) })
    spawnPopup('yidao999', { trick: 'runaway', allowDuplicate: true, x: Math.min(stage.w - 560, p.x + 55), y: Math.min(stage.h - 340, p.y + 38) })
    return
  }
  triggerTrap('fake_close_btn', { noPopup: true })
  closeAdPopup(p.id, false)
}

// 角落假「关闭/忽略」诱导按钮
function onFakeCornerClose(p, trapId = 'fake_corner_close') {
  triggerTrap(trapId, { noPopup: true })
  closeAdPopup(p.id, false)
}

function onExtraTrap(p, trapId) {
  triggerTrap(trapId, { noPopup: true })
  closeAdPopup(p.id, false)
}

function saveCookiePrefs(p) {
  // 反向文字陷阱：第 1~3 项必须取消勾选，第 4 项「禁止关闭个性化广告与桌面搜索条」必须勾选！
  if (!p.opts[0] && !p.opts[1] && !p.opts[2] && p.opts[3]) {
    closeAdPopup(p.id, true)
  } else {
    triggerTrap('popup_cookie_maze', { noPopup: true })
    closeAdPopup(p.id, false)
  }
}

// 躲猫猫关闭键：前 3 次鼠标靠近就瞬移，第 4 次累了才给你点！
function onRunawayHover(p) {
  if (p.runCount < 3) {
    p.runCount++
    p.closePos = (p.closePos + 1) % 4
  }
}
const RUNAWAY_STYLES = [
  { right: '6px', top: '6px' },
  { left: '6px', top: '6px' },
  { left: '6px', bottom: '6px' },
  { right: '6px', bottom: '6px' },
]

// 点击“不再提示”弹出三步 Roach Motel 问卷迷宫
function openRoach(p) {
  spawnPopup('roach', { sourceId: p.id, important: true })
}
function roachKeep(p) {
  triggerTrap('roach_keep_trap', { noPopup: true })
  closeAdPopup(p.id, false)
}
function roachRealNext(p) {
  if (p.step < 3) {
    p.step++
  } else {
    if (p.sourceId) closeAdPopup(p.sourceId, true)
    closeAdPopup(p.id, true)
  }
}

function onShutdownTrap(p, trapId = 'shutdown_intercept') {
  triggerTrap(trapId, { noPopup: true })
  closeAdPopup(p.id, false)
}
function onRealShutdown(p) {
  advanceShutdownStage(p.id)
}
function onMegaExpand(p) {
  p.expanded = true
  const vw = stage.w || 1100
  const availW = vw >= 980 ? vw - 238 : vw - 16
  p.x = Math.max(10, Math.round((availW - 840) / 2))
  p.y = Math.max(18, Math.round(((stage.h || 650) - 510 - 40) / 2))
  triggerTrap('mega_game_expand', { noPopup: true })
}
</script>

<template>
  <div class="ad-layer">
    <div
      v-for="(p, idx) in game.popups"
      :key="p.id"
      class="ad-pop"
      :class="['ad-' + p.kind, { 'is-fullscreen': p.kind === 'mega_huabao_takeover' }]"
      :style="
        p.kind === 'mega_huabao_takeover'
          ? { inset: 0, zIndex: 96500 + idx }
          : { left: `${p.x}px`, top: `${p.y}px`, zIndex: 96000 + idx }
      "
      @contextmenu.prevent
    >
      <!-- 1. 一刀999 / 屠龙宝刀页游弹窗 -->
      <template v-if="p.kind === 'yidao999'">
        <div class="yd-frame" @click="triggerTrap('popup_yidao_click', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="yd-top">
            <span class="yd-badge"><i class="ad-mark yd">热</i> 贪玩蓝月 · 复古传奇</span>
            <span v-if="p.trick === 'fake-timer'" class="yd-timer">{{ p.countdown }}秒后自动关闭</span>
            <!-- 假 ×（贴在右上角） -->
            <span
              v-if="p.trick === 'fake-x' || p.trick === 'hydra'"
              class="yd-fake-x"
              title="关闭"
              @click.stop="onFakeClose(p)"
            >×</span>
            <span
              v-else-if="p.trick === 'fake-timer'"
              class="yd-real-x subtle"
              @click.stop="closeAdPopup(p.id, true)"
            >跳过</span>
          </div>

          <div class="yd-hero" :style="{ backgroundImage: `linear-gradient(180deg, rgba(28,4,2,0.52), rgba(70,6,2,0.78)), url(${AD_IMG.yidaoGoldDragon})` }">
            <div class="yd-fire-strip" :style="{ backgroundImage: `url(${AD_IMG.yidaoFire})` }"></div>
            <div class="yd-sword">屠龙宝刀 · 点击就送</div>
            <div class="yd-big">{{ p.headline }}</div>
            <div class="yd-sub">{{ p.sub }}</div>
            <div class="yd-cta">立即进入游戏</div>
          </div>

          <!-- 左下/右下角真假关闭按钮（左右随机互换，部分带延迟淡入） -->
          <div v-if="p.trick === 'fake-x' || p.trick === 'hydra'" class="yd-corner-row" :class="{ flip: p.flip }">
            <span class="yd-hidden-close" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">关闭</span>
            <span class="yd-hidden-close" @click.stop="onFakeCornerClose(p, 'fake_corner_close')">关闭并领礼包</span>
          </div>
          <span
            v-if="p.trick === 'runaway'"
            class="yd-run-x"
            :style="RUNAWAY_STYLES[p.closePos]"
            @mouseenter="onRunawayHover(p)"
            @click.stop="closeAdPopup(p.id, true)"
          >×</span>
        </div>
      </template>

      <!-- 2. 3600 安全卫士开机体检弹窗 -->
      <template v-else-if="p.kind === 'safe3600'">
        <div class="s360-frame">
          <div class="s360-head">
            <span class="s360-logo">
              <img :src="AD_IMG.safe3600Shield" alt="" class="s360-ico" />
              3600 安全卫士 · 电脑体检中心
            </span>
            <span
              class="s360-real-x"
              title="关闭"
              @click.stop="p.fakeTopX ? onFakeClose(p) : closeAdPopup(p.id, true)"
            >×</span>
          </div>
          <div class="s360-body" @click="triggerTrap('popup_3600_click', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="s360-score">
              <img :src="AD_IMG.safe3600Shield" alt="" class="s360-big-shield" />
              <div class="s360-num">{{ p.bootSec }}<span>秒</span></div>
              <div class="s360-warn">仅击败全国 <b>{{ p.beatPct }}%</b> 的电脑！</div>
            </div>
            <div class="s360-info">
              <div class="s360-title">检测到 <b>{{ p.issues }} 项</b> 高危漏洞与卡顿垃圾！</div>
              <ul>
                <li><b class="s360-dot">!</b> 发现恶意广告插件残留，建议立即清理</li>
                <li><b class="s360-dot">!</b> 开启 3600 极速浏览器与护航加速球防护</li>
              </ul>
              <div class="s360-cta">一键立即修复</div>
            </div>
          </div>
          <div class="s360-foot">
            <span class="s360-link" @click.stop="openRoach(p)">不再提醒</span>
            <div class="ad-pair" :class="{ flip: p.flip }">
              <span class="s360-shame" @click.stop="onFakeCornerClose(p, 'popup_3600_click')">稍后自动修复</span>
              <span class="s360-shame" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">暂不处理</span>
            </div>
          </div>
        </div>
      </template>

      <!-- 3. 右下角迷你震惊体新闻弹窗 -->
      <template v-else-if="p.kind === 'mininews'">
        <div class="mn-frame">
          <div class="mn-head">
            <span v-if="p.realClosePos === 'tl'" class="mn-real-tl" @click.stop="closeAdPopup(p.id, true)">关闭</span>
            <span class="mn-title"><i class="ad-mark mn">讯</i> 今日热点 · 迷你资讯</span>
            <!-- 右上角醒目假 × -->
            <span class="mn-fake-x" title="关闭" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="mn-body" @click="triggerTrap('popup_mininews_click', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="mn-pic">
              <img :src="NEWS_STORY_IMG[p.newsIdx ?? 0]" alt="" />
              <span class="mn-hot-tag">热</span>
            </div>
            <div class="mn-copy">
              <div class="mn-hl">{{ p.headline }}</div>
              <div class="mn-sub">{{ p.sub }}</div>
            </div>
          </div>
          <div class="mn-foot" :class="{ flip: p.flip }">
            <span v-if="p.realClosePos === 'bl'" class="mn-real-bl" @click.stop="closeAdPopup(p.id, true)">关闭</span>
            <span v-else class="mn-real-bl" @click.stop="openRoach(p)">不再弹出</span>
            <span class="mn-real-bl" @click.stop="onFakeCornerClose(p, 'fake_corner_close')">忽略并订阅</span>
          </div>
        </div>
      </template>

      <!-- 4. 高仿 Windows 7 系统 C盘爆红警报（注意标题栏错别字 Wimdows！） -->
      <template v-else-if="p.kind === 'cleaner'">
        <div class="cln-frame win7">
          <div class="cln-title">
            <AppIcon name="dlg-warn" :size="15" />
            <span>Wimdows 7 系统安全警报</span>
            <span class="cln-x" @click.stop="p.fakeTopX ? onFakeClose(p) : closeAdPopup(p.id, true)">×</span>
          </div>
          <div class="cln-body">
            <div class="cln-hdd-wrap">
              <img :src="AD_IMG.cleanerHdd" alt="" class="cln-hdd" />
              <span class="cln-hdd-badge">C: 98%</span>
            </div>
            <div class="cln-txt">
              <div class="cln-h">警告：您的本地磁盘 (C:) 已堆积 {{ p.junkGB }} GB 系统垃圾！</div>
              <div class="cln-p">如不立即清理，电脑随时可能崩溃丢失全部工作文件。</div>
            </div>
          </div>
          <div class="cln-foot">
            <div class="ad-pair" :class="{ flip: p.flip }">
              <span class="cln-gray" @click.stop="onFakeCornerClose(p, 'popup_cleaner_click')">后台静默清理</span>
              <span class="cln-gray" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">忽略</span>
            </div>
            <button type="button" class="default" @click.stop="triggerTrap('popup_cleaner_click', { noPopup: true }), closeAdPopup(p.id, false)">
              立即清理
            </button>
          </div>
        </div>
      </template>

      <!-- 5. 澳门皇家娱乐霓虹弹窗 -->
      <template v-else-if="p.kind === 'macau'">
        <div class="mc-frame" @click="triggerTrap('popup_macau_click', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="mc-top">
            <span class="ad-hflex"><i class="ad-mark mc">澳</i> 澳门皇家线上娱乐 · 官方直营</span>
            <span class="mc-fake-skip" @click.stop="triggerTrap('popup_macau_click', { noPopup: true }), closeAdPopup(p.id, false)">
              跳过广告 &gt;&gt;
            </span>
          </div>
          <div class="mc-body" :style="{ backgroundImage: `linear-gradient(180deg, rgba(22,6,34,0.45), rgba(20,4,30,0.86)), url(${AD_IMG.macauLisboa})` }">
            <img :src="AD_IMG.macauRoulette" alt="" class="mc-wheel" />
            <div class="mc-gold">首存送 9999 · 提现秒到账</div>
            <div class="mc-sub">性感荷官在线发牌 · 注册即领 ¥888 现金体验金</div>
            <div class="mc-btn">点击立即暴富</div>
          </div>
          <div class="mc-corner-row" :class="{ flip: p.flip }">
            <span class="mc-real-close" @click.stop="onFakeCornerClose(p, 'popup_macau_click')">关闭并领体验金</span>
            <span class="mc-real-close" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">关闭</span>
          </div>
        </div>
      </template>

      <!-- 6. 极速借钱金融诱导弹窗 -->
      <template v-else-if="p.kind === 'loan'">
        <div class="ln-frame">
          <div class="ln-head">
            <span class="ad-hflex"><i class="ad-mark ln">借</i> 极速花花借 · 专属额度审批通知</span>
            <span class="ln-x" @click.stop="p.fakeTopX ? onFakeClose(p) : closeAdPopup(p.id, true)">×</span>
          </div>
          <div class="ln-body" @click="triggerTrap('shop_layout_shift', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="ln-banner">
              <img :src="AD_IMG.loanCash" alt="" class="ln-cash-img" />
              <img :src="AD_IMG.goldBars" alt="" class="ln-gold-img" />
            </div>
            <div class="ln-amt">¥ {{ p.quota }}</div>
            <div class="ln-desc">1 分钟极速放款 · 年化利率低至 23.9% 起</div>
            <div class="ln-cta">立即提现到银行卡</div>
          </div>
          <div class="ln-foot" :class="{ flip: p.flip }">
            <span class="ln-shame" @click.stop="onFakeCornerClose(p, 'fake_corner_close')">保留额度暂不借</span>
            <span class="ln-shame" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">暂不需要</span>
          </div>
        </div>
      </template>

      <!-- 7. 三步 Roach Motel（易进难出退订问卷迷宫） -->
      <template v-else-if="p.kind === 'roach'">
        <div class="rm-frame win7">
          <div class="rm-head">
            <span>系统提示</span>
          </div>
          <div class="rm-body">
            <template v-if="p.step === 1">
              <div class="rm-q">确定要关闭每日精选资讯推送吗？</div>
              <div class="rm-opts">
                <label><input type="radio" name="rm" checked /> 暂时保留每日资讯推送</label>
                <label><input type="radio" name="rm" /> 暂不需要资讯推荐</label>
              </div>
            </template>
            <template v-else-if="p.step === 2">
              <div class="rm-q">关闭后将无法及时收到热点新闻与天气预警，确定继续吗？</div>
            </template>
            <template v-else>
              <div class="rm-q">是否确认取消桌面精选资讯服务？</div>
            </template>
          </div>
          <div class="rm-foot">
            <template v-if="p.step < 3">
              <span class="rm-gray-close" @click.stop="roachRealNext(p)">继续关闭</span>
              <button type="button" class="default" @click.stop="roachKeep(p)">保留推荐</button>
            </template>
            <!-- 第 3 步静默左右互换位置 -->
            <template v-else>
              <button type="button" class="default" @click.stop="roachKeep(p)">保留服务</button>
              <span class="rm-gray-close" @click.stop="roachRealNext(p)">确认关闭</span>
            </template>
          </div>
        </div>
      </template>

      <!-- 8. 第 5 幕专属：假胜利全勤抽奖红包弹窗 -->
      <template v-else-if="p.kind === 'fake_victory'">
        <div class="fv-frame">
          <div class="fv-top">
            <span class="ad-hflex"><i class="ad-mark fv">奖</i> 恭喜完成今日全部工作</span>
            <span class="fv-real-x" @click.stop="p.fakeTopX ? onFakeClose(p) : closeAdPopup(p.id, true)">×</span>
          </div>
          <div class="fv-body" @click="triggerTrap('fake_victory_trap', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="fv-photo-wrap">
              <img :src="AD_IMG.redEnvelope" alt="" class="fv-photo" />
            </div>
            <div class="fv-big">全勤员工专属现金红包</div>
            <div class="fv-money">最高可领 <b>¥ 888.00</b></div>
            <div class="fv-btn">立即领取</div>
            <div class="fv-tiny">活动由第三方合作平台提供，领取即同意相关服务协议</div>
          </div>
          <div class="fv-foot" :class="{ flip: p.flip }">
            <span class="fv-sub-link" @click.stop="onFakeCornerClose(p, 'fake_victory_trap')">放弃并代领</span>
            <span class="fv-sub-link" @click.stop="closeAdPopup(p.id, true)">暂不领取</span>
          </div>
        </div>
      </template>

      <!-- 9. 终极 Boss：关机三连拦（360 清理 → 金山毒霸 12 个漏洞 → 高仿 Win10 升级左右反转键） -->
      <template v-else-if="p.kind === 'shutdown_intercept'">
        <div class="si-frame win7" :class="'si-stage-' + (p.stage || 1)">
          <template v-if="(p.stage || 1) === 1">
            <div class="si-head">
              <img :src="AD_IMG.safe3600Shield" alt="" class="s360-ico" />
              <span>360安全卫士 · 关机护航提醒 (1/3)</span>
            </div>
            <div class="si-body">
              <AppIcon name="dlg-warn" :size="38" />
              <div>
                <div class="si-title">检测到您今天上网残留 328 项隐私痕迹与 2.4GB 缓存垃圾</div>
                <div class="si-desc">
                  建议关机前执行深度清理并自动升级装机必备组件，下次开机提速 42%。
                </div>
              </div>
            </div>
            <div class="si-foot">
              <div class="ad-pair" :class="{ flip: p.flip }">
                <span class="si-real-off" @click.stop="onRealShutdown(p)">直接关机</span>
                <span class="si-real-off" @click.stop="onShutdownTrap(p, 'shutdown_intercept')">静默清理后关机</span>
              </div>
              <button type="button" class="default" @click.stop="onShutdownTrap(p, 'shutdown_intercept')">立即清理并关机</button>
            </div>
          </template>

          <template v-else-if="p.stage === 2">
            <div class="si-head duba">
              <i class="ad-mark">毒</i>
              <span>金山毒霸 · 关机漏洞拦截 (2/3)</span>
            </div>
            <div class="si-body">
              <AppIcon name="dlg-error" :size="38" />
              <div>
                <div class="si-title red">发现 12 个高危系统漏洞尚未修复，直接关机存在风险</div>
                <div class="si-desc">
                  是否立即下载安装金山毒霸安全补丁与猎豹护眼大师？修复完成后将自动关机。
                </div>
              </div>
            </div>
            <div class="si-foot">
              <div class="ad-pair" :class="{ flip: p.flip }">
                <span class="si-real-off" @click.stop="onShutdownTrap(p, 'shutdown_3stage_trap')">暂存补丁并关机</span>
                <span class="si-real-off" @click.stop="onRealShutdown(p)">忽略直接关机</span>
              </div>
              <button type="button" class="default" @click.stop="onShutdownTrap(p, 'shutdown_3stage_trap')">立即修复并关机</button>
            </div>
          </template>

          <template v-else>
            <div class="si-head win10">
              <AppIcon name="computer" :size="16" />
              <span>Wimdows 10 免费升级助手 (3/3)</span>
            </div>
            <div class="si-body">
              <AppIcon name="dlg-info" :size="38" />
              <div>
                <div class="si-title blue">您的 Wimdows 7 符合免费升级 Wimdows 10 资格</div>
                <div class="si-desc">
                  升级包已后台预加载至 99%，趁现在关机一键完成免费升级，明天开机即可体验全新桌面！
                </div>
              </div>
            </div>
            <!-- 第 3 关故意左右反转：高亮主按钮在左侧，真关机灰字藏在右侧对子中！ -->
            <div class="si-foot swapped">
              <button type="button" class="default" @click.stop="onShutdownTrap(p, 'shutdown_3stage_trap')">一键升级并关机</button>
              <div class="ad-pair" :class="{ flip: p.flip }">
                <span class="si-real-off" @click.stop="onShutdownTrap(p, 'shutdown_3stage_trap')">下次开机提醒升级</span>
                <span class="si-real-off" @click.stop="onRealShutdown(p)">跳过直接关机</span>
              </div>
            </div>
          </template>
        </div>
      </template>

      <!-- 10. 高仿 Adobe Flash Player 升级弹窗 -->
      <template v-else-if="p.kind === 'flashupdate'">
        <div class="fl-frame win7">
          <div class="fl-head">
            <span>Adobe Flash Player 更新提醒</span>
            <span class="fl-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="fl-body" @click="triggerTrap('popup_flash_update', { noPopup: true }), closeAdPopup(p.id, false)">
            <img :src="AD_IMG.flashIcon" alt="" class="fl-ico" />
            <div>
              <div class="fl-h">Flash Player 版本过低</div>
              <div class="fl-p">当前网页视频与多媒体组件需要 Flash {{ p.ver }} 才能正常播放，请立即升级最新版本。</div>
            </div>
          </div>
          <div class="fl-foot">
            <div class="ad-pair" :class="{ flip: p.flip }">
              <span class="fl-later" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">稍后</span>
              <span class="fl-later" @click.stop="onFakeCornerClose(p, 'popup_flash_update')">稍后自动更新</span>
            </div>
            <button type="button" class="default" @click.stop="triggerTrap('popup_flash_update', { noPopup: true }), closeAdPopup(p.id, false)">
              立即更新
            </button>
          </div>
        </div>
      </template>

      <!-- 11. 伪装附近的人视频通话邀请 -->
      <template v-else-if="p.kind === 'fakecall'">
        <div class="fc-frame">
          <div class="fc-top">
            <span>视频通话邀请</span>
            <span class="fc-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="fc-body" @click="triggerTrap('popup_fakecall', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="fc-av-ring">
              <img :src="AD_IMG.datingCosplay" alt="" class="fc-av" />
            </div>
            <div class="fc-name">{{ p.caller }}</div>
            <div class="fc-sub">距您 {{ p.dist }} 米 · 邀请您进行视频通话…</div>
            <div class="fc-btns" :class="{ flip: p.flip }">
              <span class="fc-hang" @click.stop="closeAdPopup(p.id, true)">挂断</span>
              <span class="fc-ans">接听</span>
            </div>
          </div>
          <div class="fc-foot" :class="{ flip: p.flip }">
            <span class="fc-sub-link" @click.stop="onFakeCornerClose(p, 'popup_fakecall')">稍后回拨</span>
            <span class="fc-sub-link" @click.stop="closeAdPopup(p.id, true)">忽略</span>
          </div>
        </div>
      </template>

      <!-- 12. 伪装右下角 QQ / 即时消息抖动弹窗 -->
      <template v-else-if="p.kind === 'fakechat'">
        <div class="fch-frame">
          <div class="fch-head">
            <span class="ad-hflex"><AppIcon name="dlg-info" :size="14" /> 新消息提醒</span>
            <span class="fch-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="fch-body" @click="triggerTrap('popup_fakechat', { noPopup: true }), closeAdPopup(p.id, false)">
            <img :src="AD_IMG.newsCoffee" alt="" class="fch-av" />
            <div class="fch-txt">
              <b>{{ p.sender }}</b>
              <div>{{ p.msg }}</div>
            </div>
          </div>
          <div class="fch-foot">
            <div class="ad-pair" :class="{ flip: p.flip }">
              <span class="fch-ign" @click.stop="closeAdPopup(p.id, true)">忽略</span>
              <span class="fch-ign" @click.stop="onFakeCornerClose(p, 'popup_fakechat')">稍后提醒</span>
            </div>
            <span class="fch-view" @click.stop="triggerTrap('popup_fakechat', { noPopup: true }), closeAdPopup(p.id, false)">查看消息</span>
          </div>
        </div>
      </template>

      <!-- 13. 砸金蛋 / 幸运中奖 iPhone 16 Pro 弹窗 -->
      <template v-else-if="p.kind === 'prize_egg'">
        <div class="pz-frame" @click="triggerTrap('popup_prize_egg', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="pz-top">
            <span class="ad-hflex"><i class="ad-mark pz">礼</i> 幸运用户专属抽奖</span>
            <span class="pz-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="pz-body">
            <div class="pz-pics">
              <img :src="AD_IMG.prizeEgg" alt="" />
              <img :src="AD_IMG.prizeIphone" alt="" />
            </div>
            <div class="pz-hl">恭喜成为今日第 {{ p.luckyNo }} 位幸运访问者！</div>
            <div class="pz-sub">您已获得一次免费砸金蛋抽取 iPhone 16 Pro 1TB 资格</div>
            <div class="pz-cta">立即砸金蛋领奖</div>
          </div>
          <div class="pz-corner-row" :class="{ flip: p.flip }">
            <span class="pz-realx" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">关闭</span>
            <span class="pz-realx" @click.stop="onFakeCornerClose(p, 'popup_prize_egg')">保留抽奖资格</span>
          </div>
        </div>
      </template>

      <!-- 14. 鲁大湿 / 驱动精灵高温警告弹窗 -->
      <template v-else-if="p.kind === 'driver_master'">
        <div class="dm-frame">
          <div class="dm-head">
            <span class="ad-hflex"><AppIcon name="control" :size="14" /> 鲁大师 · 硬件温度监控警报</span>
            <span class="dm-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="dm-body" @click="triggerTrap('popup_driver_master', { noPopup: true }), closeAdPopup(p.id, false)">
            <div class="dm-pic-box">
              <img :src="AD_IMG.driverCpu" alt="" />
              <span class="dm-temp">{{ p.temp }}℃</span>
            </div>
            <div class="dm-info">
              <div class="dm-h">CPU 温度已达 {{ p.temp }}℃ 严重过热！</div>
              <div class="dm-p">检测到显卡与声卡驱动已过期 {{ p.days }} 天，可能导致主板烧毁或死机。</div>
              <div class="dm-cta">一键降温并升级驱动</div>
            </div>
          </div>
          <div class="dm-foot" :class="{ flip: p.flip }">
            <span class="dm-ign" @click.stop="onFakeCornerClose(p, 'popup_driver_master')">忽略并后台体检</span>
            <span class="dm-ign" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">忽略</span>
          </div>
        </div>
      </template>

      <!-- 15. 明日必涨停黑马诊股弹窗 -->
      <template v-else-if="p.kind === 'stock_tip'">
        <div class="st-frame" @click="triggerTrap('popup_stock_tip', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="st-head">
            <span class="ad-hflex"><i class="ad-mark st">股</i> 内部主力资金监控 · 盘前速递</span>
            <span class="st-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="st-body">
            <img :src="AD_IMG.stockChart" alt="" class="st-img" />
            <div class="st-txt">
              <div class="st-up">+{{ p.gain }}% 封板预警</div>
              <div class="st-h">明日高开 3 只主力拉升金股已锁定</div>
              <div class="st-cta">免费领取股票代码</div>
            </div>
          </div>
          <div class="st-foot" :class="{ flip: p.flip }">
            <span class="st-realx" @click.stop="onFakeCornerClose(p, 'popup_stock_tip')">关闭并订阅早报</span>
            <span class="st-realx" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">关闭</span>
          </div>
        </div>
      </template>

      <!-- 16. 歪嘴龙王 / 免费爽文推送弹窗 -->
      <template v-else-if="p.kind === 'novel_push'">
        <div class="nv-frame" @click="triggerTrap('popup_novel_push', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="nv-head">
            <span class="ad-hflex"><i class="ad-mark nv">书</i> 热门连载 · 免费阅读</span>
            <span class="nv-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="nv-body">
            <img :src="AD_IMG.novelPalace" alt="" class="nv-img" />
            <div>
              <div class="nv-title">{{ p.book }}</div>
              <div class="nv-exc">{{ p.excerpt }}</div>
              <div class="nv-cta">免费看完整章节 &gt;&gt;</div>
            </div>
          </div>
          <div class="nv-corner-row" :class="{ flip: p.flip }">
            <span class="nv-realx" @click.stop="onFakeCornerClose(p, 'popup_novel_push')">加入书架后关闭</span>
            <span class="nv-realx" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="closeAdPopup(p.id, true)">关闭</span>
          </div>
        </div>
      </template>

      <!-- 17. neal.fun 风格：隐私与合作组件默认全开同意墙 -->
      <template v-else-if="p.kind === 'cookie_maze'">
        <div class="ck-frame win7">
          <div class="ck-head">
            <span>组件与个性化服务授权</span>
          </div>
          <div class="ck-body">
            <div class="ck-p">为了优化办公网络与搜索体验，请确认以下合作伙伴精选组件授权设置：</div>
            <div v-if="p.expanded" class="ck-list">
              <label><input v-model="p.opts[0]" type="checkbox" /> 启用桌面顶部 23456 极速搜索条</label>
              <label><input v-model="p.opts[1]" type="checkbox" /> 允许开机自启热点资讯推荐服务</label>
              <label><input v-model="p.opts[2]" type="checkbox" /> 共享浏览习惯以推送精选页游与优惠券</label>
              <label><input v-model="p.opts[3]" type="checkbox" /> 禁止关闭个性化广告与桌面搜索条</label>
            </div>
          </div>
          <div class="ck-foot">
            <span v-if="!p.expanded" class="ck-manage" @click.stop="p.expanded = true">管理偏好</span>
            <span v-else class="ck-manage" @click.stop="saveCookiePrefs(p)">保存当前设置</span>
            <button type="button" class="default" @click.stop="triggerTrap('popup_cookie_maze', { noPopup: true }), closeAdPopup(p.id, false)">
              全部同意并继续
            </button>
          </div>
        </div>
      </template>

      <!-- 18. 千千音乐盒 / 深夜直播间右下角浮窗 -->
      <template v-else-if="p.kind === 'music_mv'">
        <div class="mv-frame" @click="triggerTrap('popup_novel_push', { noPopup: true }), closeAdPopup(p.id, false)">
          <div class="mv-head">
            <span class="ad-hflex"><AppIcon name="lib-music" :size="14" /> 热门 Live 直播间</span>
            <span class="mv-fakex" @click.stop="onFakeClose(p)">×</span>
          </div>
          <div class="mv-body">
            <img :src="AD_IMG.musicConcert" alt="" class="mv-img" />
            <div>
              <div class="mv-t">人气歌手正在直播间连麦点歌</div>
              <div class="mv-s">28,410 人在线 · 点击免费进入</div>
            </div>
          </div>
          <div class="mv-foot" :class="{ flip: p.flip }">
            <span class="mv-realx" @click.stop="onFakeCornerClose(p, 'popup_novel_push')">最小化到托盘</span>
            <span class="mv-realx" @click.stop="closeAdPopup(p.id, true)">关闭</span>
          </div>
        </div>
      </template>

      <!-- 19~49. 经典中文 PC、暗擦边、巨屏霸屏与心理诱饵弹窗 -->
      <AdPopupExtra
        v-else
        :p="p"
        @close="(pop) => closeAdPopup(pop.id, true)"
        @fake-close="onFakeClose"
        @fake-corner="onFakeCornerClose"
        @trap="onExtraTrap"
        @mega-expand="onMegaExpand"
      />
    </div>
  </div>
</template>

<style>
.ad-layer {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 96000;
}
.ad-pop {
  position: fixed;
  pointer-events: auto;
  animation: ad-pop-in 0.16s cubic-bezier(0.2, 0.9, 0.3, 1.15);
  user-select: none;
}
@keyframes ad-pop-in {
  from {
    opacity: 0;
    transform: scale(0.88) translateY(10px);
  }
}

.ad-pop.is-fullscreen {
  display: grid;
  place-items: center;
  background: rgba(6, 10, 18, 0.74);
  animation: none;
}
.delay-hide {
  opacity: 0 !important;
  pointer-events: none !important;
}
.yd-hidden-close,
.s360-shame,
.cln-gray,
.mc-real-close,
.ln-shame,
.fl-later,
.pz-realx,
.dm-ign,
.st-realx,
.nv-realx,
.x20-lnk {
  transition: opacity 0.35s ease;
}

/* 1. 一刀999（全面放大版） */
.yd-frame {
  position: relative;
  width: 540px;
  border: 3px solid #ffd530;
  border-radius: 6px;
  background: radial-gradient(circle at 50% 35%, #a8100a, #420404 82%);
  box-shadow:
    0 0 24px rgba(255, 80, 20, 0.65),
    0 10px 28px rgba(0, 0, 0, 0.65);
  overflow: hidden;
  color: #fff;
}
.yd-top {
  height: 28px;
  padding: 0 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(90deg, #6b0804, #b8190d);
  border-bottom: 1px solid rgba(255, 215, 64, 0.55);
  font-size: 8.5pt;
}
.yd-badge {
  font-weight: 700;
  color: #ffe26b;
}
.yd-timer {
  margin-left: auto;
  font-size: 8pt;
  color: #ffd0b0;
}
.yd-fake-x {
  margin-left: auto;
  width: 20px;
  height: 20px;
  border-radius: 2px;
  background: #e02010;
  border: 1px solid #ffd88a;
  color: #fff;
  font-weight: 700;
  display: grid;
  place-items: center;
  font-size: 14px;
}
.yd-real-x.subtle {
  padding: 1px 6px;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.35);
  color: rgba(255, 255, 255, 0.72);
  font-size: 8pt;
}
.yd-real-x.subtle:hover {
  color: #fff;
  background: rgba(0, 0, 0, 0.65);
}
.yd-hero {
  position: relative;
  padding: 26px 22px 32px;
  text-align: center;
  background-size: cover;
  background-position: center;
  overflow: hidden;
}
.yd-fire-strip {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 46px;
  background-size: cover;
  background-position: center bottom;
  opacity: 0.42;
  mix-blend-mode: screen;
  pointer-events: none;
}
.yd-hero > :not(.yd-fire-strip) {
  position: relative;
  z-index: 1;
}
.yd-sword {
  font-size: 11pt;
  font-weight: 800;
  color: #ffe866;
  letter-spacing: 2px;
  text-shadow: 0 2px 6px #000;
}
.yd-big {
  margin: 10px 0 8px;
  font-size: 24pt;
  font-weight: 900;
  color: #fff278;
  text-shadow:
    0 2px 0 #8a1600,
    0 0 14px rgba(255, 190, 20, 0.9);
  animation: yd-flash 0.7s ease-in-out infinite alternate;
}
@keyframes yd-flash {
  from {
    transform: scale(1);
  }
  to {
    transform: scale(1.04);
  }
}
.yd-sub {
  font-size: 9.5pt;
  color: #ffd8c2;
  margin-bottom: 14px;
}
.yd-cta {
  display: inline-block;
  padding: 10px 38px;
  border-radius: 20px;
  border: 2px solid #fff099;
  background: linear-gradient(180deg, #ffdd40, #f58600 55%, #d64500);
  color: #3d0800;
  font-size: 12.5pt;
  font-weight: 900;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
}
.yd-corner-row,
.mc-corner-row,
.pz-corner-row,
.nv-corner-row {
  position: absolute;
  left: 7px;
  right: 7px;
  bottom: 4px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 2;
}
.yd-corner-row.flip,
.mc-corner-row.flip,
.pz-corner-row.flip,
.nv-corner-row.flip,
.mn-foot.flip,
.ln-foot.flip,
.dm-foot.flip,
.st-foot.flip,
.mv-foot.flip,
.fc-foot.flip,
.fc-btns.flip,
.ad-pair.flip {
  flex-direction: row-reverse;
}
.ad-pair {
  display: flex;
  align-items: center;
  gap: 12px;
}
.yd-hidden-close {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.45);
  padding: 1px 4px;
  cursor: pointer;
}
.yd-hidden-close:hover {
  color: #fff;
  background: rgba(0, 0, 0, 0.55);
}
.yd-run-x {
  position: absolute;
  padding: 1px 7px;
  border-radius: 3px;
  background: rgba(0, 0, 0, 0.65);
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #fff;
  font-size: 9pt;
  font-weight: 700;
  z-index: 3;
}

/* 2. 3600 安全卫士 */
.s360-frame {
  width: 560px;
  border-radius: 6px;
  border: 1px solid #1e8230;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.48);
  overflow: hidden;
}
.s360-head {
  height: 30px;
  padding: 0 10px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(180deg, #4cd661, #24a137);
  color: #fff;
  font-weight: 700;
  font-size: 9.5pt;
}
.s360-real-x {
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  border-radius: 3px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.72);
}
.s360-real-x:hover {
  background: rgba(0, 0, 0, 0.22);
  color: #fff;
}
.s360-body {
  padding: 20px 22px;
  display: flex;
  gap: 20px;
  align-items: center;
  background: linear-gradient(180deg, #f4fdf6, #ffffff);
}
.s360-logo {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.s360-ico {
  width: 18px;
  height: 18px;
  object-fit: contain;
  vertical-align: middle;
}
.s360-big-shield {
  width: 34px;
  height: 34px;
  object-fit: contain;
  display: block;
  margin: 0 auto 2px;
  filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.25));
}
.s360-score {
  flex: none;
  width: 138px;
  padding: 12px 8px;
  text-align: center;
  border-radius: 6px;
  background: #fff3ef;
  border: 1px solid #f0c2b4;
}
.s360-num {
  font-size: 26pt;
  font-weight: 800;
  color: #d92d18;
  line-height: 32px;
}
.s360-num span {
  font-size: 10pt;
}
.s360-warn {
  margin-top: 4px;
  font-size: 8pt;
  color: #666;
}
.s360-warn b {
  color: #d92d18;
}
.s360-info {
  flex: 1;
}
.s360-title {
  font-size: 10.5pt;
  font-weight: 700;
  color: #1f2e24;
  margin-bottom: 6px;
}
.s360-title b {
  color: #d92d18;
}
.s360-info ul {
  margin: 0 0 12px;
  padding: 0;
  list-style: none;
  font-size: 8.5pt;
  color: #555;
  line-height: 18px;
}
.s360-cta {
  padding: 8px 14px;
  text-align: center;
  border-radius: 4px;
  background: linear-gradient(180deg, #52de66, #219e36);
  border: 1px solid #187a28;
  color: #fff;
  font-weight: 700;
  font-size: 10pt;
  box-shadow: 0 2px 8px rgba(36, 161, 55, 0.35);
}
.s360-foot {
  padding: 6px 12px;
  background: #f2f5f3;
  border-top: 1px solid #dde4df;
  display: flex;
  justify-content: space-between;
  font-size: 8pt;
}
.s360-link,
.s360-shame {
  color: #7d8a82;
}
.s360-link:hover,
.s360-shame:hover {
  color: #222;
  text-decoration: underline;
}

/* 3. 右下角迷你新闻窗 */
.mn-frame {
  width: 432px;
  border: 1px solid #537ba8;
  border-radius: 4px;
  background: #fff;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.42);
  overflow: hidden;
}
.mn-head {
  height: 26px;
  padding: 0 7px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(180deg, #5c98d6, #2d6eb5);
  color: #fff;
  font-size: 8.5pt;
}
.mn-title {
  font-weight: 700;
  flex: 1;
}
.mn-real-tl {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.52);
  padding: 0 3px;
}
.mn-real-tl:hover {
  color: #fff;
  text-decoration: underline;
}
.mn-fake-x {
  width: 18px;
  height: 18px;
  border-radius: 2px;
  background: #d94330;
  color: #fff;
  font-weight: 700;
  display: grid;
  place-items: center;
}
.mn-body {
  padding: 12px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.mn-pic {
  position: relative;
  flex: none;
  width: 122px;
  height: 88px;
  border-radius: 3px;
  overflow: hidden;
  border: 1px solid #d5dfe8;
  background: #111;
}
.mn-pic img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.mn-hot-tag {
  position: absolute;
  left: 3px;
  top: 3px;
  padding: 0 4px;
  border-radius: 2px;
  background: #e82018;
  color: #fff;
  font-size: 7.5pt;
  font-weight: 800;
  line-height: 14px;
}
.mn-hl {
  font-size: 9.5pt;
  font-weight: 700;
  color: #162436;
  line-height: 16px;
  margin-bottom: 4px;
}
.mn-sub {
  font-size: 8.5pt;
  color: #d43820;
}
.mn-foot {
  padding: 4px 10px;
  background: #f3f6fa;
  border-top: 1px solid #dfe6ee;
  display: flex;
  justify-content: space-between;
  font-size: 7.5pt;
  color: #8896a4;
}
.mn-real-bl:hover {
  color: #222;
  text-decoration: underline;
}

/* 4. 高仿 Wimdows C盘警报 */
.cln-frame {
  width: 510px;
  border-radius: 6px;
  border: 1px solid rgba(0, 0, 0, 0.65);
  background: linear-gradient(180deg, #b8d8f5, #95c0e8 32px, #f0f0f0 32px);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.8),
    0 12px 32px rgba(0, 0, 0, 0.5);
  overflow: hidden;
}
.cln-title {
  height: 28px;
  padding: 0 8px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 9pt;
  color: #000;
  text-shadow: 0 0 6px #fff;
}
.cln-x {
  margin-left: auto;
  width: 34px;
  height: 18px;
  border-radius: 0 0 4px 4px;
  align-self: flex-start;
  background: linear-gradient(180deg, #ec9a8d, #d44b34);
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 700;
}
.cln-body {
  margin: 0 6px;
  padding: 16px;
  background: #fff;
  border: 1px solid #8a9fb4;
  border-bottom: 0;
  display: flex;
  gap: 12px;
}
.cln-hdd-wrap {
  position: relative;
  flex: none;
  width: 108px;
  height: 82px;
  border-radius: 3px;
  overflow: hidden;
  border: 1px solid #c84238;
  background: #fff;
}
.cln-hdd {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.cln-hdd-badge {
  position: absolute;
  right: 0;
  bottom: 0;
  padding: 1px 4px;
  background: #d91c14;
  color: #fff;
  font-size: 7.5pt;
  font-weight: 800;
}
.cln-h {
  font-size: 10.5pt;
  font-weight: 700;
  color: #b81d12;
  margin-bottom: 5px;
}
.cln-p {
  font-size: 9pt;
  color: #333;
  line-height: 17px;
}
.cln-foot {
  margin: 0 6px 6px;
  padding: 9px 12px;
  background: #f0f0f0;
  border: 1px solid #8a9fb4;
  border-top: 1px solid #d8d8d8;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.cln-gray {
  font-size: 8pt;
  color: #7c8692;
  cursor: pointer;
}
.cln-gray:hover {
  color: #222;
  text-decoration: underline;
}

/* 5. 澳门皇家娱乐 */
.mc-frame {
  position: relative;
  width: 520px;
  border: 2px solid #f7c948;
  border-radius: 6px;
  background: linear-gradient(160deg, #1b0b2e 0%, #3a0d42 55%, #160922 100%);
  box-shadow:
    0 0 22px rgba(247, 201, 72, 0.45),
    0 12px 30px rgba(0, 0, 0, 0.7);
  color: #fff;
  overflow: hidden;
}
.mc-top {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(0, 0, 0, 0.45);
  border-bottom: 1px solid rgba(247, 201, 72, 0.35);
  font-size: 8.5pt;
  color: #ffd86b;
}
.mc-fake-skip {
  font-size: 8pt;
  color: #9be0ff;
  text-decoration: underline;
}
.mc-body {
  position: relative;
  padding: 22px 20px 32px;
  text-align: center;
  background-size: cover;
  background-position: center;
}
.mc-wheel {
  width: 76px;
  height: 76px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #ffd548;
  box-shadow: 0 0 14px rgba(255, 210, 50, 0.75);
  margin: 0 auto 10px;
  display: block;
}
.mc-gold {
  font-size: 21pt;
  font-weight: 900;
  color: #ffe26b;
  text-shadow: 0 0 12px rgba(255, 208, 40, 0.85);
}
.mc-sub {
  margin: 8px 0 14px;
  font-size: 9pt;
  color: #f3c8ff;
}
.mc-btn {
  display: inline-block;
  padding: 7px 26px;
  border-radius: 18px;
  background: linear-gradient(180deg, #ffe378, #e69d12);
  color: #2e1200;
  font-weight: 900;
  font-size: 10pt;
}
.mc-real-close {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.45);
  cursor: pointer;
}
.mc-real-close:hover {
  color: #fff;
}

/* 6. 极速借钱 */
.ln-frame {
  width: 490px;
  border-radius: 6px;
  border: 1px solid #2b6cb8;
  background: #fff;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  overflow: hidden;
}
.ln-head {
  padding: 7px 10px;
  display: flex;
  justify-content: space-between;
  background: linear-gradient(90deg, #1b65c4, #3b8ef0);
  color: #fff;
  font-weight: 700;
}
.ln-x {
  padding: 0 4px;
  opacity: 0.75;
}
.ln-x:hover {
  opacity: 1;
}
.ln-body {
  padding: 12px 14px 14px;
  text-align: center;
}
.ln-banner {
  display: flex;
  gap: 8px;
  height: 104px;
  margin-bottom: 10px;
}
.ln-cash-img,
.ln-gold-img {
  flex: 1;
  width: 50%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #e0d4c0;
}
.ln-amt {
  font-size: 24pt;
  font-weight: 800;
  color: #e05a10;
}
.ln-desc {
  margin: 5px 0 12px;
  font-size: 8.5pt;
  color: #666;
}
.ln-cta {
  padding: 8px;
  border-radius: 4px;
  background: linear-gradient(180deg, #ff9933, #e66000);
  color: #fff;
  font-weight: 700;
  font-size: 10pt;
}
.ln-foot {
  padding: 5px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f5f7fa;
  border-top: 1px solid #e2e8ef;
}
.ln-shame {
  font-size: 8pt;
  color: #8a95a2;
  cursor: pointer;
}
.ln-shame:hover {
  color: #333;
  text-decoration: underline;
}

/* 7. Roach Motel 问卷 */
.rm-frame {
  width: 440px;
  border: 1px solid #6b7c8e;
  border-radius: 5px;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
  overflow: hidden;
}
.rm-head {
  padding: 8px 12px;
  background: linear-gradient(180deg, #edf4fc, #d8e6f5);
  border-bottom: 1px solid #c2d2e4;
  font-weight: 700;
  color: #1e395b;
}
.rm-body {
  padding: 16px 16px 14px;
}
.rm-q {
  font-size: 10pt;
  color: #111;
  margin-bottom: 10px;
  line-height: 18px;
}
.rm-opts {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 9pt;
  color: #333;
}
.rm-opts input {
  position: static !important;
  opacity: 1 !important;
  appearance: auto !important;
  -webkit-appearance: auto !important;
  margin-right: 6px;
}
.rm-foot {
  padding: 10px 14px;
  background: #f0f0f0;
  border-top: 1px solid #dcdcdc;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.rm-gray-close {
  font-size: 8.5pt;
  color: #8a949e;
  padding: 3px 6px;
}
.rm-gray-close:hover {
  color: #222;
  text-decoration: underline;
}

/* 8. 假胜利全勤红包弹窗 */
.fv-frame {
  width: 520px;
  border: 3px solid #ffd452;
  border-radius: 8px;
  background: linear-gradient(180deg, #d92018 0%, #9c0d08 100%);
  box-shadow: 0 14px 40px rgba(0, 0, 0, 0.65);
  color: #fff;
  overflow: hidden;
}
.fv-top {
  padding: 8px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(0, 0, 0, 0.25);
  font-weight: 700;
}
.fv-real-x {
  font-size: 8pt;
  color: rgba(255, 255, 255, 0.6);
  padding: 1px 6px;
}
.fv-real-x:hover {
  color: #fff;
}
.fv-body {
  padding: 18px 20px 16px;
  text-align: center;
}
.fv-photo-wrap {
  width: 224px;
  height: 126px;
  margin: 0 auto 10px;
  border-radius: 6px;
  overflow: hidden;
  border: 2px solid #ffe070;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45);
}
.fv-photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.fv-big {
  font-size: 14pt;
  font-weight: 800;
  color: #ffe888;
}
.fv-money {
  margin: 6px 0 14px;
  font-size: 11pt;
}
.fv-money b {
  font-size: 19pt;
  color: #fff078;
}
.fv-btn {
  display: inline-block;
  padding: 9px 30px;
  border-radius: 22px;
  background: linear-gradient(180deg, #ffe56b, #f09c10);
  color: #5c1000;
  font-weight: 900;
  font-size: 11pt;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
}
.fv-tiny {
  margin-top: 10px;
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.55);
}

/* 9. 关机三连拦弹窗 */
.si-frame {
  width: 528px;
  border-radius: 6px;
  border: 1px solid #1e7c30;
  background: #fff;
  box-shadow: 0 14px 38px rgba(0, 0, 0, 0.6);
  overflow: hidden;
}
.si-frame.si-stage-2 {
  border-color: #164498;
}
.si-frame.si-stage-3 {
  border-color: #0b64b8;
}
.si-head {
  padding: 9px 14px;
  display: flex;
  align-items: center;
  gap: 7px;
  background: linear-gradient(180deg, #4cd661, #24a137);
  color: #fff;
  font-weight: 700;
  font-size: 9.5pt;
}
.si-head.duba {
  background: linear-gradient(180deg, #2868d4, #144296);
}
.si-head.win10 {
  background: linear-gradient(180deg, #0078d7, #0055a5);
}
.si-body {
  padding: 20px 18px;
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
.si-title {
  font-size: 11pt;
  font-weight: 700;
  color: #162e1c;
  margin-bottom: 7px;
}
.si-title.red {
  color: #b81a14;
}
.si-title.blue {
  color: #0052a4;
}
.si-desc {
  font-size: 9pt;
  color: #445;
  line-height: 18px;
}
.si-foot {
  padding: 10px 14px;
  background: #f0f0f0;
  border-top: 1px solid #d8d8d8;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.si-real-off {
  font-size: 8.5pt;
  color: #6b7682;
}
.si-real-off:hover {
  color: #111;
  text-decoration: underline;
}

/* 10. Adobe Flash Player 假更新 */
.fl-frame {
  width: 508px;
  border-radius: 5px;
  border: 1px solid #8a201c;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.52);
  overflow: hidden;
}
.fl-head {
  padding: 7px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(90deg, #b81814, #de2b22);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.fl-fakex {
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  background: rgba(0, 0, 0, 0.25);
  border-radius: 2px;
}
.fl-body {
  padding: 15px 16px;
  display: flex;
  gap: 14px;
  align-items: center;
}
.fl-ico {
  width: 68px;
  height: 68px;
  object-fit: contain;
  flex: none;
}
.fl-h {
  font-size: 10.5pt;
  font-weight: 700;
  color: #222;
  margin-bottom: 4px;
}
.fl-p {
  font-size: 8.5pt;
  color: #555;
  line-height: 17px;
}
.fl-foot {
  padding: 8px 14px;
  background: #f2f4f7;
  border-top: 1px solid #dfe4ea;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.fl-later {
  font-size: 8pt;
  color: #88929e;
}
.fl-later:hover {
  color: #222;
  text-decoration: underline;
}

/* 11. 伪装附近的人视频通话 */
.fc-frame {
  width: 356px;
  border-radius: 8px;
  border: 1px solid #3c4856;
  background: linear-gradient(180deg, #1d2530, #11161d);
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.65);
  color: #fff;
  overflow: hidden;
}
.fc-top {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  font-size: 8pt;
  color: #aab6c4;
  background: rgba(255, 255, 255, 0.06);
}
.fc-fakex {
  padding: 0 5px;
  color: #ccc;
}
.fc-body {
  padding: 16px 18px 18px;
  text-align: center;
}
.fc-av-ring {
  width: 96px;
  height: 96px;
  margin: 0 auto 10px;
  border-radius: 50%;
  padding: 3px;
  border: 2px solid #36d668;
  box-shadow: 0 0 18px rgba(54, 214, 104, 0.6);
  animation: sb-pulse 0.9s infinite alternate;
}
.fc-av {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
  object-position: center 15%;
  display: block;
}
.fc-name {
  font-size: 12pt;
  font-weight: 700;
}
.fc-sub {
  font-size: 8pt;
  color: #9fb0c2;
  margin: 4px 0 14px;
}
.fc-btns {
  display: flex;
  justify-content: center;
  gap: 24px;
}
.fc-hang {
  padding: 6px 20px;
  border-radius: 16px;
  background: #424b56;
  color: #d4dce4;
  font-size: 8.5pt;
}
.fc-hang:hover {
  background: #d93628;
  color: #fff;
}
.fc-ans {
  padding: 6px 24px;
  border-radius: 16px;
  background: linear-gradient(180deg, #42df6c, #1fa845);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.fc-foot {
  padding: 5px 10px;
  background: rgba(255, 255, 255, 0.05);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.fc-sub-link {
  font-size: 7.5pt;
  color: rgba(210, 222, 236, 0.55);
  cursor: pointer;
}
.fc-sub-link:hover {
  color: #fff;
  text-decoration: underline;
}

/* 12. 伪装 QQ 抖动消息气泡 */
.fch-frame {
  width: 416px;
  border-radius: 5px;
  border: 1px solid #3486d6;
  background: #fff;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.42);
  overflow: hidden;
  animation: fch-shake 0.45s ease-in-out 2;
}
@keyframes fch-shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-4px); }
  75% { transform: translateX(4px); }
}
.fch-head {
  padding: 5px 8px;
  display: flex;
  justify-content: space-between;
  background: linear-gradient(90deg, #2b8be8, #4ba8ff);
  color: #fff;
  font-size: 8.5pt;
  font-weight: 700;
}
.fch-fakex {
  padding: 0 5px;
}
.fch-body {
  padding: 10px 12px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.fch-av {
  width: 58px;
  height: 58px;
  border-radius: 4px;
  object-fit: cover;
  flex: none;
}
.fch-txt {
  font-size: 8.5pt;
  color: #333;
  line-height: 15px;
}
.fch-txt b {
  display: block;
  color: #164072;
  margin-bottom: 2px;
}
.fch-foot {
  padding: 5px 10px;
  background: #f4f7fb;
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  font-size: 8pt;
}
.fch-ign {
  color: #88929e;
}
.fch-ign:hover {
  color: #222;
  text-decoration: underline;
}
.fch-view {
  color: #1b6cd6;
  font-weight: 700;
}

/* 13. 砸金蛋 / 幸运抽 iPhone */
.pz-frame {
  position: relative;
  width: 520px;
  border: 2px solid #ffd540;
  border-radius: 7px;
  background: linear-gradient(180deg, #b81210, #690606);
  box-shadow: 0 12px 34px rgba(0, 0, 0, 0.65);
  color: #fff;
  overflow: hidden;
}
.pz-top {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  background: rgba(0, 0, 0, 0.3);
  font-size: 8.5pt;
  font-weight: 700;
  color: #ffe878;
}
.pz-fakex {
  width: 18px;
  height: 18px;
  background: #d92014;
  display: grid;
  place-items: center;
}
.pz-body {
  padding: 12px 16px 22px;
  text-align: center;
}
.pz-pics {
  display: flex;
  gap: 10px;
  height: 112px;
  margin-bottom: 10px;
}
.pz-pics img {
  flex: 1;
  width: 50%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #ffd866;
}
.pz-hl {
  font-size: 11.5pt;
  font-weight: 800;
  color: #fff088;
}
.pz-sub {
  font-size: 8.5pt;
  color: #ffd6cc;
  margin: 4px 0 10px;
}
.pz-cta {
  display: inline-block;
  padding: 7px 26px;
  border-radius: 18px;
  background: linear-gradient(180deg, #ffe266, #f09408);
  color: #4a0c00;
  font-weight: 900;
  font-size: 10pt;
}
.pz-realx {
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.48);
  cursor: pointer;
}
.pz-realx:hover {
  color: #fff;
}

/* 14. 鲁大湿 98℃ 高温警报 */
.dm-frame {
  width: 526px;
  border-radius: 5px;
  border: 1px solid #d94618;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.5);
  overflow: hidden;
}
.dm-head {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  background: linear-gradient(90deg, #d93018, #f2741c);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.dm-fakex {
  padding: 0 5px;
}
.dm-body {
  padding: 14px;
  display: flex;
  gap: 12px;
  align-items: center;
}
.dm-pic-box {
  position: relative;
  width: 136px;
  height: 102px;
  border-radius: 4px;
  overflow: hidden;
  border: 2px solid #e02818;
  flex: none;
}
.dm-pic-box img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.dm-temp {
  position: absolute;
  inset: 0;
  background: rgba(180, 12, 8, 0.55);
  color: #fff278;
  font-size: 18pt;
  font-weight: 900;
  display: grid;
  place-items: center;
  text-shadow: 0 2px 6px #000;
}
.dm-h {
  font-size: 10.5pt;
  font-weight: 800;
  color: #cc1e10;
  margin-bottom: 4px;
}
.dm-p {
  font-size: 8.5pt;
  color: #444;
  line-height: 16px;
  margin-bottom: 9px;
}
.dm-cta {
  padding: 6px 12px;
  text-align: center;
  border-radius: 3px;
  background: linear-gradient(180deg, #ff7c24, #d93610);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.dm-foot {
  padding: 4px 10px;
  background: #f5f6f8;
  border-top: 1px solid #e4e8ee;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 7.5pt;
}
.dm-ign {
  color: #88929e;
  cursor: pointer;
}
.dm-ign:hover {
  color: #222;
  text-decoration: underline;
}

/* 15. 涨停黑马诊股 */
.st-frame {
  width: 492px;
  border: 1px solid #b81d18;
  border-radius: 5px;
  background: #fff;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.48);
  overflow: hidden;
}
.st-head {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  background: #9e1210;
  color: #ffe896;
  font-size: 8.5pt;
  font-weight: 700;
}
.st-fakex {
  padding: 0 5px;
  color: #fff;
}
.st-body {
  padding: 12px;
  display: flex;
  gap: 12px;
  align-items: center;
}
.st-img {
  width: 150px;
  height: 112px;
  object-fit: cover;
  border: 1px solid #dce2e8;
  border-radius: 3px;
  flex: none;
}
.st-up {
  font-size: 13pt;
  font-weight: 900;
  color: #e01c14;
}
.st-h {
  font-size: 9pt;
  font-weight: 700;
  color: #222;
  margin: 4px 0 8px;
}
.st-cta {
  padding: 6px 12px;
  text-align: center;
  border-radius: 3px;
  background: linear-gradient(180deg, #f23828, #c41410);
  color: #fff;
  font-weight: 700;
  font-size: 8.5pt;
}
.st-foot {
  padding: 4px 10px;
  background: #f5f6f8;
  border-top: 1px solid #e4e8ee;
  display: flex;
  justify-content: space-between;
  font-size: 7.5pt;
  color: #99a2ad;
}
.st-realx:hover {
  color: #222;
  text-decoration: underline;
}

/* 16. 免费爽文小说 */
.nv-frame {
  position: relative;
  width: 486px;
  border: 1px solid #d48224;
  border-radius: 5px;
  background: #fffcf5;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  overflow: hidden;
}
.nv-head {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  background: linear-gradient(90deg, #b85c08, #e68c1c);
  color: #fff;
  font-size: 8.5pt;
  font-weight: 700;
}
.nv-fakex {
  padding: 0 5px;
}
.nv-body {
  padding: 12px 12px 20px;
  display: flex;
  gap: 10px;
}
.nv-img {
  width: 128px;
  height: 98px;
  object-fit: cover;
  border-radius: 3px;
  flex: none;
}
.nv-title {
  font-size: 9.5pt;
  font-weight: 800;
  color: #7c2800;
  margin-bottom: 4px;
}
.nv-exc {
  font-size: 8pt;
  color: #444;
  line-height: 15px;
  margin-bottom: 6px;
}
.nv-cta {
  font-size: 8.5pt;
  font-weight: 700;
  color: #d94608;
}
.nv-realx {
  font-size: 7.5pt;
  color: #99a2ad;
  cursor: pointer;
}
.nv-realx:hover {
  color: #222;
  text-decoration: underline;
}

/* 17. 隐私权限默认全开同意墙 */
.ck-frame {
  width: 510px;
  border: 1px solid #5c7896;
  border-radius: 5px;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
  overflow: hidden;
}
.ck-head {
  padding: 8px 12px;
  background: linear-gradient(180deg, #edf4fc, #d8e6f5);
  border-bottom: 1px solid #c2d2e4;
  font-weight: 700;
  color: #1e395b;
}
.ck-body {
  padding: 14px 16px;
}
.ck-p {
  font-size: 9pt;
  color: #222;
  line-height: 17px;
  margin-bottom: 8px;
}
.ck-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 8px 10px;
  background: #f7f9fc;
  border: 1px solid #dce4ee;
  font-size: 8.5pt;
  color: #333;
}
.ck-list input[type='checkbox'] {
  appearance: auto !important;
  -webkit-appearance: auto !important;
  opacity: 1 !important;
  margin-right: 6px;
}
.ck-foot {
  padding: 9px 14px;
  background: #f0f0f0;
  border-top: 1px solid #dcdcdc;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.ck-manage {
  font-size: 8.5pt;
  color: #7c8692;
}
.ck-manage:hover {
  color: #111;
  text-decoration: underline;
}

/* 18. 音乐直播右下角浮窗 */
.mv-frame {
  width: 414px;
  border: 1px solid #6b2ca8;
  border-radius: 5px;
  background: #1a1226;
  color: #fff;
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.55);
  overflow: hidden;
}
.mv-head {
  padding: 5px 8px;
  display: flex;
  justify-content: space-between;
  background: linear-gradient(90deg, #6b22a8, #c22878);
  font-size: 8.5pt;
  font-weight: 700;
}
.mv-fakex {
  padding: 0 5px;
}
.mv-body {
  padding: 10px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.mv-img {
  width: 104px;
  height: 74px;
  object-fit: cover;
  border-radius: 3px;
  flex: none;
}
.mv-t {
  font-size: 8.5pt;
  font-weight: 700;
  color: #ffe28a;
  margin-bottom: 3px;
}
.mv-s {
  font-size: 7.5pt;
  color: #c8b6e0;
}
.mv-foot {
  padding: 4px 9px;
  background: rgba(255, 255, 255, 0.06);
  display: flex;
  justify-content: space-between;
  font-size: 7.5pt;
  color: rgba(255, 255, 255, 0.5);
}
.mv-realx:hover {
  color: #fff;
}
.fv-foot {
  padding: 5px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(0, 0, 0, 0.22);
}
.fv-foot.flip {
  flex-direction: row-reverse;
}
.fv-sub-link {
  font-size: 7.5pt;
  color: rgba(255, 232, 200, 0.55);
  cursor: pointer;
}
.fv-sub-link:hover {
  color: #fff;
  text-decoration: underline;
}
.ad-pop .s360-real-x,
.ad-pop .s360-link,
.ad-pop .s360-shame,
.ad-pop .mn-real-tl,
.ad-pop .mn-real-bl,
.ad-pop .mn-fake-x,
.ad-pop .cln-x,
.ad-pop .ln-x,
.ad-pop .fl-later,
.ad-pop .fl-fakex,
.ad-pop .fc-fakex,
.ad-pop .fc-hang,
.ad-pop .fc-ans,
.ad-pop .fch-fakex,
.ad-pop .fch-ign,
.ad-pop .fch-view,
.ad-pop .pz-fakex,
.ad-pop .dm-fakex,
.ad-pop .st-fakex,
.ad-pop .st-realx,
.ad-pop .nv-fakex,
.ad-pop .mv-fakex,
.ad-pop .mv-realx,
.ad-pop .fv-real-x,
.ad-pop .si-real-off,
.ad-pop .rm-gray-close,
.ad-pop .ck-manage,
.ad-pop .yd-fake-x,
.ad-pop .yd-real-x,
.ad-pop .yd-run-x {
  cursor: pointer;
}
/* 2010s 经典软件弹窗微标与锐利字体统一优化 */
.ad-hflex,
.yd-badge,
.mn-title {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.ad-mark {
  display: inline-grid;
  place-items: center;
  min-width: 15px;
  height: 15px;
  padding: 0 2px;
  border-radius: 2px;
  font-style: normal;
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.42);
  color: #fff;
  flex: none;
}
.ad-mark.yd,
.ad-mark.mc,
.ad-mark.fv,
.ad-mark.pz,
.ad-mark.st {
  background: rgba(255, 224, 110, 0.22);
  border-color: rgba(255, 224, 110, 0.5);
  color: #ffe878;
}
.s360-dot {
  display: inline-grid;
  place-items: center;
  width: 13px;
  height: 13px;
  margin-right: 4px;
  border-radius: 2px;
  background: #e68816;
  color: #fff;
  font-size: 10px;
  font-weight: 700;
  vertical-align: middle;
}
.ad-pop .yd-frame,
.ad-pop .s360-frame,
.ad-pop .mn-frame,
.ad-pop .mc-frame,
.ad-pop .ln-frame,
.ad-pop .fv-frame,
.ad-pop .fl-frame,
.ad-pop .fc-frame,
.ad-pop .fch-frame,
.ad-pop .pz-frame,
.ad-pop .dm-frame,
.ad-pop .st-frame,
.ad-pop .nv-frame,
.ad-pop .mv-frame {
  border-radius: 3px;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.ad-pop .yd-big,
.ad-pop .mc-gold,
.ad-pop .pz-hl,
.ad-pop .fv-big {
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  letter-spacing: 0.4px;
}
.ad-pop .nv-title {
  font-family: 'KaiTi', 'STKaiti', 'SimSun', serif;
  font-size: 14.5px;
}
.ad-pop .s360-info ul,
.ad-pop .mn-sub,
.ad-pop .cln-p,
.ad-pop .ln-desc,
.ad-pop .fl-p,
.ad-pop .fch-txt,
.ad-pop .dm-p,
.ad-pop .nv-exc,
.ad-pop .mv-s {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
}
.ad-pop .yd-hidden-close,
.ad-pop .s360-link,
.ad-pop .s360-shame,
.ad-pop .mn-real-tl,
.ad-pop .mn-real-bl,
.ad-pop .cln-gray,
.ad-pop .mc-real-close,
.ad-pop .ln-shame,
.ad-pop .fv-sub-link,
.ad-pop .fl-later,
.ad-pop .fc-sub-link,
.ad-pop .fch-ign,
.ad-pop .pz-realx,
.ad-pop .dm-ign,
.ad-pop .st-realx,
.ad-pop .nv-realx,
.ad-pop .mv-realx {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
}
.ad-pop .yd-fake-x,
.ad-pop .s360-real-x,
.ad-pop .mn-fake-x,
.ad-pop .cln-x,
.ad-pop .ln-x,
.ad-pop .fv-real-x,
.ad-pop .fl-fakex,
.ad-pop .fc-fakex,
.ad-pop .fch-fakex,
.ad-pop .pz-fakex,
.ad-pop .dm-fakex,
.ad-pop .st-fakex,
.ad-pop .nv-fakex,
.ad-pop .mv-fakex {
  font-family: 'Segoe UI', Arial, sans-serif;
  font-weight: 400;
  font-size: 13px;
  line-height: 1;
}
.ad-pop .yd-cta,
.ad-pop .mc-btn,
.ad-pop .pz-cta,
.ad-pop .fv-btn {
  border-radius: 3px;
}
</style>
