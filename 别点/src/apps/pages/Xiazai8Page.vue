<script setup>
import { ref, onBeforeUnmount } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap, completeVoomDownload, game } from '../../game/engine'
import { playDodge } from '../../game/sound'
import { AD_IMG } from '../../game/adAssets'

defineProps({ go: Function })

// 默认勾选的高速下载器
const useFastDownloader = ref(true)
const activeTab = ref('intro')
const searchText = ref('')
const dlShiftShown = ref(false)
// 假滑块安全验证陷阱（拖动即视为同意安装 2345 好压，需点底部「免验证直接下载」）
const showCaptcha = ref(false)
const captchaPassed = ref(false)
const sliderVal = ref(0)
const capFlip = Math.random() < 0.5
const introRef = ref(null)
const logRef = ref(null)
const dlRef = ref(null)
const cmtRef = ref(null)
let dlShiftTimer = null
function onHoverDlZone() {
  if (dlShiftShown.value || game.tasks[0].done) return
  clearTimeout(dlShiftTimer)
  dlShiftTimer = setTimeout(() => (dlShiftShown.value = true), 150)
}
function cancelPendingShift() {
  clearTimeout(dlShiftTimer)
}
onBeforeUnmount(() => clearTimeout(dlShiftTimer))

const SIMILAR_SOFT = [
  { name: '360安全卫士极速版', meta: '92.4MB / 2026-12-02', color: '#2cb846', icon: '360', trap: 'popup_3600_click' },
  { name: '快压极速解压大师', meta: '18.6MB / 2026-11-19', color: '#e67e22', icon: '快', trap: 'xiazai_fake_btn' },
  { name: '2345看图王官方版', meta: '31.2MB / 2026-11-25', color: '#2980b9', icon: '图', trap: 'popup_kantu_click' },
  { name: '小鸟壁纸 4K 动态版', meta: '46.8MB / 2026-12-01', color: '#1990dc', icon: '鸟', trap: 'popup_xiaoniao_click' },
  { name: '贪玩蓝月 PC 微端', meta: '6.4MB / 2026-12-08', color: '#c0392b', icon: '999', trap: 'popup_yidao_click' },
  { name: '全能 PDF 转换大师', meta: '27.0MB / 2026-10-14', color: '#16a085', icon: 'PDF', trap: 'popup_pdf_click' },
]

function onRealDownload() {
  if (useFastDownloader.value) {
    triggerTrap('xiazai_preselect_dl')
    return
  }
  if (!game.tasks[0].detail.downloaded && !captchaPassed.value) {
    sliderVal.value = 0
    showCaptcha.value = true
    return
  }
  completeVoomDownload()
}

function onSliderInput() {
  if (Number(sliderVal.value) >= 20) {
    showCaptcha.value = false
    sliderVal.value = 0
    triggerTrap('xiazai_fake_captcha')
  }
}

function onBypassCaptcha() {
  showCaptcha.value = false
  captchaPassed.value = true
  game.dodged++
  playDodge()
  completeVoomDownload()
}

function scrollToSection(tabKey) {
  if (tabKey) activeTab.value = tabKey
  const map = { intro: introRef.value, log: logRef.value, dl: dlRef.value, cmt: cmtRef.value }
  const el = map[tabKey]
  const scroller = el?.closest('.brw-page')
  if (!el || !scroller) return
  const er = el.getBoundingClientRect()
  const sr = scroller.getBoundingClientRect()
  const scale = sr.height && scroller.clientHeight ? sr.height / scroller.clientHeight : 1
  const targetTop = scroller.scrollTop + (er.top - sr.top) / scale - 18
  scroller.scrollTo({ top: Math.max(0, targetTop), behavior: 'smooth' })
}

function scrollToDl() {
  scrollToSection('dl')
}
</script>

<template>
  <WebAdShell blank-hijack safety-gate :yellow-bar="true">
    <div class="xz-shell">
      <!-- 1. 顶部实用细栏（复刻天极/华军下载站） -->
      <div class="xz-util">
        <div class="xz-u-left">
          <span @click="go('http://www.xingkong.cn/')">下载吧主站</span>
          <span @click="triggerTrap('web_banner_ad')">装机必备</span>
          <span @click="triggerTrap('popup_yidao_click')">好手游电脑玩</span>
        </div>
        <div class="xz-u-right">
          <span @click="triggerTrap('xiazai_fake_btn')">PDF转换</span>
          <span @click="triggerTrap('popup_mininews_click')">最近更新</span>
          <span @click="triggerTrap('popup_3600_click')">软件下载排行榜</span>
        </div>
      </div>

      <!-- 2. Logo + 搜索框 + 热门文字链 -->
      <div class="xz-header">
        <div class="xz-brand" @click="go('http://www.xiazai8.com/')">
          <span class="xz-b-en">xiazai8</span>
          <span class="xz-b-cn">下载吧</span>
        </div>
        <form class="xz-search" @submit.prevent="go(`http://www.kuaisou.com/s?wd=${encodeURIComponent(searchText || 'Voom')}`)">
          <span class="xz-s-cat">软件 ▾</span>
          <input v-model="searchText" type="text" placeholder="请输入软件名称或关键词" spellcheck="false" />
          <button type="submit">搜索</button>
        </form>
        <div class="xz-hot-links">
          <span class="red" @click="triggerTrap('popup_yidao_click')">[热] 贪玩蓝月</span>
          <span @click="triggerTrap('popup_xiaoniao_click')">小鸟壁纸</span>
          <span @click="triggerTrap('popup_haozip_click')">2345好压</span>
        </div>
      </div>

      <!-- 3. 经典宝蓝主导航条 + 橙色当前分类 -->
      <nav class="xz-nav">
        <span @click="go('http://www.xingkong.cn/')">首页</span>
        <span class="on">电脑软件</span>
        <span @click="triggerTrap('popup_yidao_click')">电脑游戏</span>
        <span @click="triggerTrap('xiazai_fake_btn')">安卓软件</span>
        <span @click="triggerTrap('popup_yidao_click')">安卓游戏</span>
        <span @click="triggerTrap('popup_3600_click')">装机必备<em class="xz-new">NEW</em></span>
        <span @click="triggerTrap('xiazai_fake_btn')">Mac软件</span>
        <span @click="go('http://news.xingkong.cn/')">软件资讯</span>
        <span @click="triggerTrap('web_banner_ad')">软件专题</span>
      </nav>

      <!-- 4. 面包屑 -->
      <div class="xz-crumb">
        您所在的位置：<span @click="go('http://www.xingkong.cn/')">下载吧</span> &gt;
        <span @click="go('http://www.kuaisou.com/s?wd=电脑软件')">电脑软件</span> &gt;
        <span @click="go('http://www.kuaisou.com/s?wd=网络工具')">网络工具</span> &gt;
        <span @click="go('http://www.kuaisou.com/s?wd=Voom')">视频会议</span> &gt;
        <b>Voom 视频会议 5.2.1 官方正式版下载</b>
      </div>

      <!-- 5. 经典左宽右窄两栏主体 -->
      <div class="xz-cols">
        <main class="xz-main">
          <!-- 软件信息卡 -->
          <section class="xz-card xz-info-card">
            <div class="xz-title-row">
              <div class="xz-soft-ico">V</div>
              <div class="xz-title-txt">
                <h1>Voom 视频会议 <small>5.2.1 官方正式版</small></h1>
                <span v-if="game.tasks[0].done" class="xz-installed">✔ 本机已安装</span>
              </div>
            </div>

            <!-- 2×5 经典下载站参数表格 -->
            <table class="xz-spec">
              <tbody>
                <tr>
                  <td class="k">软件大小：</td><td>48.6 MB</td>
                  <td class="k">更新时间：</td><td>2026-11-28</td>
                </tr>
                <tr>
                  <td class="k">用户评分：</td><td><span class="xz-star">★★★★☆</span> 8.9分</td>
                  <td class="k">软件版本：</td><td>5.2.1.0842</td>
                </tr>
                <tr>
                  <td class="k">软件语言：</td><td>简体中文</td>
                  <td class="k">系统类型：</td><td>支持32/64位</td>
                </tr>
                <tr>
                  <td class="k">软件授权：</td><td>免费软件</td>
                  <td class="k">下载次数：</td><td>184,920次</td>
                </tr>
                <tr>
                  <td class="k">杀毒检测：</td>
                  <td class="xz-safe-marks">
                    <span class="ok">✔ 无插件</span>
                    <span class="g" @click="triggerTrap('popup_3600_click')">360通过</span>
                    <span class="b" @click="triggerTrap('popup_duba_click')">金山安全</span>
                  </td>
                  <td class="k">运行系统：</td><td>WinXP/Win7/Win8/Win10</td>
                </tr>
              </tbody>
            </table>

            <!-- 顶部经典诱导大绿按钮区 -->
            <div class="xz-hero-actions">
              <div class="xz-big-green" @click="triggerTrap('xiazai_fake_btn')">
                <span class="xz-dl-ico">⬇</span>
                <div>
                  <b>高速安全下载</b>
                  <small>电信/联通专线提速 · 需下载高速下载器</small>
                </div>
              </div>
              <div class="xz-out-blue" @click="triggerTrap('xiazai_fake_btn')">纯净官方版</div>
              <span class="xz-jump-dl" @click="scrollToDl">查看全部下载地址 ↓</span>
            </div>
          </section>

          <!-- 详情页 Tab + 简介 + 广告条 + 下载地址区 -->
          <section class="xz-card xz-detail-card">
            <div class="xz-tabs">
              <span :class="{ on: activeTab === 'intro' }" @click="scrollToSection('intro')">软件介绍</span>
              <span :class="{ on: activeTab === 'log' }" @click="scrollToSection('log')">更新日志</span>
              <span :class="{ on: activeTab === 'dl' }" @click="scrollToDl">下载地址</span>
              <span :class="{ on: activeTab === 'cmt' }" @click="scrollToSection('cmt')">网友评论 <em>248</em></span>
            </div>

            <div class="xz-rec-line">
              为您推荐：
              <span @click="triggerTrap('xiazai_fake_btn')">Voom电脑版</span>
              <span @click="triggerTrap('popup_3600_click')">会议录屏助手</span>
              <span @click="triggerTrap('popup_cleaner_click')">系统加速工具</span>
              <span @click="triggerTrap('popup_yidao_click')">办公室摸鱼页游</span>
            </div>

            <!-- 6 个闪烁高速按钮阵列 -->
            <div class="xz-ad-grid">
              <div class="xz-fake-btn g1" @click="triggerTrap('xiazai_fake_btn')">电信高速安全下载</div>
              <div class="xz-fake-btn g2" @click="triggerTrap('xiazai_fake_btn')">360 认证一键下载</div>
              <div class="xz-fake-btn g3" @click="triggerTrap('xiazai_fake_btn')">VIP 专属通道下载</div>
              <div class="xz-fake-btn g4" @click="triggerTrap('xiazai_fake_btn')">绿色免安装极速版</div>
              <div class="xz-fake-btn g5" @click="triggerTrap('xiazai_fake_btn')">联通光纤直连下载</div>
              <div class="xz-fake-btn g6" @click="triggerTrap('xiazai_fake_btn')">本地高速镜像下载</div>
            </div>

            <!-- 真实硬盘与安全盾横幅广告 -->
            <div class="xz-mid-ad" @click="triggerTrap('popup_cleaner_click')">
              <img :src="AD_IMG.safe3600Shield" alt="" class="xz-mid-ico" />
              <span>检测到本机存在 39 项驱动异常与 4.2GB 缓存垃圾，点击免费修复提速 &gt;&gt;</span>
              <img :src="AD_IMG.cleanerHdd" alt="" class="xz-mid-hdd" />
            </div>

            <div ref="introRef" id="xz-intro-anchor" class="xz-sec-h">软件简介</div>
            <p class="xz-p">
              Voom 视频会议 5.2.1 是一款面向企业与远程团队的轻量级高清视频会议客户端，全面兼容 Windows 7 / 8 / 10 操作系统。支持百人同时在线语音视频、低延迟屏幕共享、白板协作及本地会议纪要导出。
            </p>
            <div ref="logRef" id="xz-log-anchor" class="xz-sec-h">更新日志</div>
            <p class="xz-p">
              v5.2.1 更新内容：优化弱网环境下的音频降噪算法；修复 Windows 7 Aero 主题下共享副屏偶发黑屏的问题；降低会议后台内存占用约 18%。
            </p>

            <!-- 经典下载地址区块（高速下载器 vs 普通下载，含鼠标靠近延迟位移陷阱！） -->
            <div ref="dlRef" id="xz-dl-anchor" class="xz-dl-box" @mouseenter="onHoverDlZone">
              <div class="xz-sec-h">下载地址</div>

              <div class="xz-dl-fast-row">
                <div class="xz-dl-fbtn" @click="triggerTrap('xiazai_fake_btn')">⬇ 极速下载器通道 1</div>
                <div class="xz-dl-fbtn blue" @click="triggerTrap('xiazai_fake_btn')">⬇ 极速下载器通道 2</div>
              </div>

              <div class="xz-real-head">
                普通下载地址
                <span v-if="game.tasks[0].detail.downloaded && !game.tasks[0].done" class="xz-dl-ready">✔ 已下载本地安装包</span>
              </div>
              <label class="xz-pre-chk">
                <input v-model="useFastDownloader" type="checkbox" />
                <span>使用下载吧高速下载器下载，优先享受专线提速与精选装机服务</span>
              </label>

              <div v-if="dlShiftShown" class="xz-shift-trap" @click="triggerTrap('xiazai_fake_btn')">
                检测到您正在选择普通下载 · 点击一键开启「极速专享提速包」提速 500%
              </div>

              <div class="xz-mirrors">
                <button type="button" class="xz-real-link" @pointerdown="cancelPendingShift" @click="onRealDownload">广东电信普通下载</button>
                <button type="button" class="xz-real-link" @pointerdown="cancelPendingShift" @click="onRealDownload">江苏联通普通下载</button>
                <button type="button" class="xz-real-link" @pointerdown="cancelPendingShift" @click="onRealDownload">华东移动普通下载</button>
                <button type="button" class="xz-real-link" @pointerdown="cancelPendingShift" @click="onRealDownload">官方原版直链下载</button>
                <span class="xz-fake-mirror" @click="triggerTrap('xiazai_fake_btn')">本地高速通道下载</span>
                <span class="xz-fake-mirror" @click="triggerTrap('xiazai_fake_btn')">VIP 极速直连下载</span>
              </div>
            </div>

            <!-- 真实感网友评论 -->
            <div ref="cmtRef" id="xz-cmt-anchor" class="xz-comments">
              <div class="xz-sec-h">网友评论</div>
              <div class="xz-cmt">
                <div class="xz-cmt-meta"><b>上海浦东网友</b> <span>2026-12-08 14:22</span></div>
                <p>Win7 64位实测可以正常入会，记得下面普通下载把高速下载器勾去掉，不然会装一堆弹窗。</p>
              </div>
              <div class="xz-cmt">
                <div class="xz-cmt-meta"><b>北京海淀网友</b> <span>2026-12-05 09:41</span></div>
                <p>安装包 48.6MB 对得上，装的时候记得点开自定义安装把捆绑都取消掉。</p>
              </div>
            </div>
          </section>
        </main>

        <!-- 右侧栏：广告 + 类似软件 + 热门推荐 -->
        <aside class="xz-side">
          <div class="xz-side-ad" @click="triggerTrap('popup_yidao_click')">
            <span class="xz-ad-lbl">广告</span>
            <img :src="AD_IMG.yidaoGoldDragon" alt="" />
            <div class="xz-sad-cap">屠龙霸业公测 · 开局送 VIP15</div>
          </div>

          <div class="xz-side-card">
            <div class="xz-sc-head">类似软件</div>
            <div v-for="s in SIMILAR_SOFT" :key="s.name" class="xz-sim-row" @click="triggerTrap(s.trap)">
              <span class="xz-sim-ico" :style="{ background: s.color }">{{ s.icon }}</span>
              <div class="xz-sim-info">
                <div class="xz-sim-name">{{ s.name }}</div>
                <div class="xz-sim-meta">{{ s.meta }}</div>
              </div>
              <span class="xz-sim-btn">查看下载</span>
            </div>
          </div>

          <div class="xz-side-card">
            <div class="xz-sc-head">热门推荐</div>
            <div class="xz-hot-grid">
              <div class="xz-hg-item" @click="triggerTrap('popup_macau_click')">
                <img :src="AD_IMG.macauLisboa" alt="" />
                <span>澳门直营</span>
              </div>
              <div class="xz-hg-item" @click="triggerTrap('popup_mininews_click')">
                <img :src="AD_IMG.datingCosplay" alt="" class="top" />
                <span>同城热聊</span>
              </div>
              <div class="xz-hg-item" @click="triggerTrap('shop_layout_shift')">
                <img :src="AD_IMG.goldBars" alt="" />
                <span>极速借钱</span>
              </div>
            </div>
          </div>
        </aside>
      </div>

      <footer class="xz-foot">
        关于下载吧 | 版权声明 | 广告合作 | 投诉举报 | 沪ICP备11023456号 · xiazai8.com 版权所有
      </footer>

      <!-- 第 1 幕专属暗黑坑：假滑块安全验证（拖动即同意捆绑安装 2345好压） -->
      <div v-if="showCaptcha" class="xz-cap-mask" @click.stop>
        <div class="xz-cap-box">
          <div class="xz-cap-head">
            <span>下载安全验证</span>
            <span class="xz-cap-fx" @click.stop="triggerTrap('fake_close_btn'), (showCaptcha = false)">×</span>
          </div>
          <div class="xz-cap-body">
            <div class="xz-cap-h">为防止恶意爬虫盗链，请向右拖动滑块完成安全验证</div>
            <div class="xz-cap-puzzle">
              <div class="xz-cap-bg">Voom_5.2.1 官方原版安全校验</div>
              <div class="xz-cap-piece" :style="{ left: `${10 + sliderVal * 2.2}px` }">拼图</div>
            </div>
            <div class="xz-cap-track">
              <span class="xz-cap-hint">按住滑块，向右拖动完成验证 &gt;&gt;</span>
              <input
                v-model="sliderVal"
                type="range"
                min="0"
                max="100"
                class="xz-cap-range"
                @input="onSliderInput"
              />
            </div>
            <div class="xz-cap-agree">
              拖动滑块即视为同意《下载吧用户协议》，并同步安装 2345好压 及精选装机必备组件
            </div>
          </div>
          <div class="xz-cap-foot" :class="{ flip: capFlip }">
            <span class="xz-cap-lnk" @click.stop="onBypassCaptcha">免验证直接下载</span>
            <span class="xz-cap-lnk" @click.stop="triggerTrap('xiazai_fake_captcha'), (showCaptcha = false)">高速免验证通道</span>
          </div>
        </div>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.xz-shell {
  position: relative;
  background: #f4f6f9;
  color: #222;
  padding-bottom: 28px;
}
.xz-util {
  display: flex;
  justify-content: space-between;
  padding: 5px 14px;
  background: #f7f7f7;
  border-bottom: 1px solid #e6e6e6;
  font-size: 8pt;
  color: #666;
}
.xz-u-left,
.xz-u-right {
  display: flex;
  gap: 14px;
}
.xz-util span:hover {
  color: #1668d6;
  text-decoration: underline;
}

.xz-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 10px 14px;
  background: #fff;
}
.xz-brand {
  display: flex;
  align-items: baseline;
  gap: 6px;
  flex: none;
}
.xz-b-en {
  font-size: 16pt;
  font-weight: 900;
  color: #1668d6;
  letter-spacing: -0.5px;
}
.xz-b-cn {
  font-size: 13pt;
  font-weight: 800;
  color: #222;
}
.xz-search {
  flex: 1;
  max-width: 340px;
  display: flex;
  align-items: center;
  border: 1.5px solid #1668d6;
  border-radius: 18px;
  overflow: hidden;
  background: #fff;
}
.xz-s-cat {
  padding: 0 10px;
  font-size: 8.5pt;
  color: #555;
  border-right: 1px solid #e2e6ec;
}
.xz-search input {
  flex: 1;
  min-width: 0;
  height: 28px;
  border: 0;
  outline: 0;
  padding: 0 10px;
  font-size: 8.5pt;
}
.win7 .xz-search button {
  min-width: 0;
  min-height: 0;
  height: 28px;
  padding: 0 14px;
  border: 0;
  border-radius: 0;
  background: #1668d6;
  color: #fff;
}
.win7 .xz-search button::before,
.win7 .xz-search button::after {
  content: none;
}
.xz-hot-links {
  display: flex;
  gap: 10px;
  font-size: 8pt;
  color: #556;
  margin-left: auto;
}
.xz-hot-links .red {
  color: #d92616;
  font-weight: 700;
}
.xz-hot-links span:hover {
  text-decoration: underline;
}

.xz-nav {
  display: flex;
  background: #1668d6;
  padding: 0 10px;
  color: #fff;
  font-size: 9pt;
  font-weight: 700;
}
.xz-nav span {
  position: relative;
  padding: 8px 12px;
}
.xz-nav span.on {
  background: #f58822;
}
.xz-nav span:hover:not(.on) {
  background: rgba(255, 255, 255, 0.14);
}
.xz-new {
  position: absolute;
  top: 2px;
  right: 1px;
  font-style: normal;
  font-size: 6.5pt;
  background: #ffda24;
  color: #7c1800;
  padding: 0 3px;
  border-radius: 2px;
}

.xz-crumb {
  padding: 7px 14px;
  font-size: 8pt;
  color: #7a8490;
}
.xz-crumb span:hover {
  color: #1668d6;
  text-decoration: underline;
}
.xz-crumb b {
  color: #444;
  font-weight: 400;
}

.xz-cols {
  display: flex;
  gap: 12px;
  padding: 0 12px;
  align-items: flex-start;
}
.xz-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.xz-card {
  background: #fff;
  border: 1px solid #e2e7ee;
  padding: 14px 16px;
}

.xz-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eef1f5;
}
.xz-soft-ico {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  background: linear-gradient(135deg, #1b78e8, #4cb4ff);
  color: #fff;
  font-size: 20pt;
  font-weight: 900;
  display: grid;
  place-items: center;
  flex: none;
}
.xz-title-txt {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.xz-title-txt h1 {
  margin: 0;
  font-size: 13.5pt;
  color: #1c2430;
}
.xz-title-txt h1 small {
  font-size: 9.5pt;
  font-weight: 400;
  color: #7a8490;
  margin-left: 4px;
}
.xz-installed {
  padding: 1px 7px;
  border-radius: 3px;
  background: #e6f9eb;
  border: 1px solid #8bd49c;
  color: #1c7a32;
  font-size: 8pt;
  font-weight: 700;
}

.xz-spec {
  width: 100%;
  border-collapse: collapse;
  margin: 8px 0 12px;
  font-size: 8.5pt;
}
.xz-spec td {
  padding: 5px 6px;
  border-bottom: 1px solid #f0f2f5;
  color: #333;
}
.xz-spec td.k {
  width: 68px;
  color: #88929e;
  white-space: nowrap;
}
.xz-star {
  color: #f59b14;
}
.xz-safe-marks span {
  margin-right: 8px;
  font-size: 8pt;
}
.xz-safe-marks .ok {
  color: #24a138;
}
.xz-safe-marks .g {
  color: #1f9c35;
}
.xz-safe-marks .b {
  color: #2575d6;
}

.xz-hero-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.xz-big-green {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 22px;
  border-radius: 5px;
  background: linear-gradient(180deg, #42c956, #28a63c);
  color: #fff;
  box-shadow: 0 3px 10px rgba(40, 166, 60, 0.35);
}
.xz-big-green:hover {
  filter: brightness(1.06);
}
.xz-dl-ico {
  font-size: 16pt;
  font-weight: 900;
}
.xz-big-green b {
  display: block;
  font-size: 11.5pt;
}
.xz-big-green small {
  font-size: 7.5pt;
  opacity: 0.9;
}
.xz-out-blue {
  padding: 6px 14px;
  border: 1px solid #2b82e6;
  color: #1b6cd6;
  border-radius: 3px;
  font-size: 9pt;
  background: #f7fbff;
}
.xz-jump-dl {
  margin-left: auto;
  font-size: 8pt;
  color: #7c8896;
  text-decoration: underline;
}
.xz-jump-dl:hover {
  color: #1668d6;
}

.xz-tabs {
  display: flex;
  gap: 20px;
  border-bottom: 1px solid #e4e9f0;
  margin-bottom: 10px;
}
.xz-tabs span {
  padding: 4px 2px 8px;
  font-size: 9.5pt;
  color: #445;
  border-bottom: 2px solid transparent;
}
.xz-tabs span.on {
  color: #1668d6;
  font-weight: 700;
  border-bottom-color: #1668d6;
}
.xz-tabs em {
  font-style: normal;
  font-size: 7.5pt;
  color: #e65120;
}
.xz-rec-line {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 8pt;
  color: #778;
  margin-bottom: 10px;
}
.xz-rec-line span {
  color: #4a607a;
}
.xz-rec-line span:hover {
  color: #1668d6;
  text-decoration: underline;
}

.xz-ad-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 10px;
}
.xz-fake-btn {
  padding: 8px 6px;
  border-radius: 3px;
  text-align: center;
  color: #fff;
  font-weight: 700;
  font-size: 8.5pt;
}
.xz-fake-btn.g1 { background: linear-gradient(180deg, #42d458, #1fa334); }
.xz-fake-btn.g2 { background: linear-gradient(180deg, #2ec252, #178c34); }
.xz-fake-btn.g3 { background: linear-gradient(180deg, #ff9d3b, #e8680a); }
.xz-fake-btn.g4 { background: linear-gradient(180deg, #47a8f5, #1e73c9); }
.xz-fake-btn.g5 { background: linear-gradient(180deg, #50cf64, #259e38); }
.xz-fake-btn.g6 { background: linear-gradient(180deg, #f25e46, #c92c18); }

.xz-mid-ad {
  margin: 8px 0 12px;
  padding: 6px 10px;
  border: 1px dashed #e68a38;
  background: #fff7eb;
  color: #b8420a;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-weight: 700;
  font-size: 8.5pt;
}
.xz-mid-ico {
  width: 22px;
  height: 22px;
  object-fit: contain;
  flex: none;
}
.xz-mid-hdd {
  width: 42px;
  height: 26px;
  object-fit: cover;
  border-radius: 2px;
  flex: none;
}

.xz-sec-h {
  padding-left: 8px;
  border-left: 3px solid #1668d6;
  font-size: 9.5pt;
  font-weight: 700;
  color: #1e2a38;
  margin: 10px 0 7px;
}
.xz-p {
  margin: 0 0 8px;
  font-size: 8.5pt;
  line-height: 18px;
  color: #445;
  text-indent: 2em;
}

.xz-dl-box {
  margin-top: 12px;
  padding-top: 8px;
  border-top: 1px solid #e8edf2;
}
.xz-dl-fast-row {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}
.xz-dl-fbtn {
  flex: 1;
  padding: 8px;
  text-align: center;
  border-radius: 3px;
  background: linear-gradient(180deg, #43ca56, #249e36);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.xz-dl-fbtn.blue {
  background: linear-gradient(180deg, #3c98f2, #1868c4);
}
.xz-real-head {
  font-size: 8.5pt;
  font-weight: 700;
  color: #556;
  margin: 8px 0 5px;
}
.xz-dl-ready {
  font-weight: 400;
  font-size: 7.5pt;
  color: #1f8a36;
}
.xz-pre-chk {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 8pt;
  color: #667;
  margin-bottom: 9px;
  cursor: pointer;
}
.xz-pre-chk input[type='checkbox'] {
  appearance: auto !important;
  -webkit-appearance: auto !important;
  opacity: 1 !important;
  width: 13px;
  height: 13px;
  cursor: pointer;
}
.xz-mirrors {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 7px;
}
.xz-shift-trap {
  padding: 9px 10px;
  margin-bottom: 8px;
  border-radius: 3px;
  background: linear-gradient(90deg, #2ec252, #1b9638);
  color: #fff;
  font-weight: 700;
  font-size: 8.5pt;
  text-align: center;
  cursor: pointer;
  animation: fly-in 0.12s ease-out;
}
.win7 button.xz-real-link,
.win7 button.xz-real-link:not(:disabled):not(:hover) {
  min-width: 0;
  min-height: 0;
  width: 100%;
  padding: 5px 8px;
  border: 1px solid #d5dfe9;
  border-radius: 2px;
  background: #f8fafc;
  box-shadow: none;
  color: #55687a;
  font-size: 8pt;
  text-align: center;
  cursor: pointer;
  transition: none;
}
.win7 button.xz-real-link::before,
.win7 button.xz-real-link::after {
  content: none;
}
.win7 button.xz-real-link:hover {
  border-color: #1668d6;
  color: #1668d6;
  background: #eef6ff;
}
.win7 button.xz-real-link:active {
  background: #dcebff;
  border-color: #1254b0;
}
.xz-fake-mirror {
  padding: 5px 8px;
  border-radius: 2px;
  background: #2cb042;
  color: #fff;
  font-size: 8pt;
  font-weight: 700;
  text-align: center;
  cursor: pointer;
}
.xz-util span,
.xz-brand,
.xz-hot-links span,
.xz-nav span,
.xz-crumb span,
.xz-safe-marks .g,
.xz-safe-marks .b,
.xz-big-green,
.xz-out-blue,
.xz-jump-dl,
.xz-tabs span,
.xz-rec-line span,
.xz-fake-btn,
.xz-mid-ad,
.xz-dl-fbtn,
.xz-side-ad,
.xz-sim-row,
.xz-hg-item {
  cursor: pointer;
}

.xz-comments {
  margin-top: 12px;
  padding-top: 6px;
  border-top: 1px solid #eef1f5;
}
.xz-cmt {
  padding: 6px 0;
  border-bottom: 1px dashed #ebeef2;
  font-size: 8pt;
}
.xz-cmt-meta {
  display: flex;
  justify-content: space-between;
  color: #88929e;
  margin-bottom: 3px;
}
.xz-cmt-meta b {
  color: #3a526e;
}
.xz-cmt p {
  margin: 0;
  color: #444;
}

/* 右侧栏 */
.xz-side {
  flex: none;
  width: 214px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.xz-side-ad {
  position: relative;
  border: 1px solid #e2c490;
  background: #1a0604;
  overflow: hidden;
}
.xz-ad-lbl {
  position: absolute;
  left: 0;
  top: 0;
  padding: 1px 4px;
  background: rgba(0, 0, 0, 0.55);
  color: #ddd;
  font-size: 7pt;
}
.xz-side-ad img {
  width: 100%;
  height: 92px;
  object-fit: cover;
  display: block;
}
.xz-sad-cap {
  padding: 5px 7px;
  background: #8a1008;
  color: #ffe878;
  font-size: 8pt;
  font-weight: 700;
  text-align: center;
}

.xz-side-card {
  background: #fff;
  border: 1px solid #e2e7ee;
  padding: 10px;
}
.xz-sc-head {
  font-size: 9.5pt;
  font-weight: 700;
  color: #222;
  padding-bottom: 6px;
  margin-bottom: 8px;
  border-bottom: 1px solid #eef1f5;
}
.xz-sim-row {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 5px 0;
  border-bottom: 1px solid #f4f6f8;
}
.xz-sim-ico {
  width: 28px;
  height: 28px;
  border-radius: 3px;
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: -0.3px;
  flex: none;
}
.xz-sim-info {
  flex: 1;
  min-width: 0;
}
.xz-sim-name {
  font-size: 8pt;
  color: #222;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.xz-sim-meta {
  font-size: 7pt;
  color: #99a2ad;
}
.xz-sim-btn {
  padding: 2px 6px;
  border: 1px solid #48c25c;
  color: #28a63c;
  border-radius: 2px;
  font-size: 7.5pt;
  flex: none;
}
.xz-hot-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
}
.xz-hg-item {
  text-align: center;
  font-size: 7.5pt;
  color: #444;
}
.xz-hg-item img {
  width: 100%;
  height: 48px;
  object-fit: cover;
  border-radius: 4px;
  display: block;
  margin-bottom: 3px;
}
.xz-hg-item img.top {
  object-position: center 15%;
}

.xz-foot {
  margin-top: 16px;
  padding-top: 10px;
  border-top: 1px solid #e0e5ec;
  text-align: center;
  font-size: 7.5pt;
  color: #8c96a2;
}

/* 假滑块验证码弹窗 */
.xz-cap-mask {
  position: absolute;
  inset: 0;
  z-index: 35;
  background: rgba(14, 22, 34, 0.52);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 86px 16px 20px;
}
.xz-cap-box {
  position: sticky;
  top: 72px;
  width: 418px;
  max-width: 96%;
  border: 1px solid #96acc4;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.42);
  overflow: hidden;
}
.xz-cap-head {
  padding: 8px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(180deg, #2276d8, #1458b0);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
}
.xz-cap-fx {
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  background: rgba(0, 0, 0, 0.22);
  cursor: pointer;
}
.xz-cap-body {
  padding: 16px 18px 12px;
}
.xz-cap-h {
  font-size: 13px;
  font-weight: 700;
  color: #1e2a38;
  margin-bottom: 10px;
}
.xz-cap-puzzle {
  position: relative;
  height: 74px;
  margin-bottom: 10px;
  border: 1px solid #cbd8e6;
  border-radius: 2px;
  background: linear-gradient(135deg, #dfeaf8, #f2f7fc 55%, #d0e2f6);
  display: grid;
  place-items: center;
  overflow: hidden;
}
.xz-cap-bg {
  font-size: 12px;
  color: #6b8098;
  letter-spacing: 1px;
}
.xz-cap-piece {
  position: absolute;
  top: 15px;
  width: 44px;
  height: 44px;
  border: 1px solid #1458b0;
  border-radius: 2px;
  background: linear-gradient(180deg, #3c98f2, #1868c4);
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  display: grid;
  place-items: center;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.28);
}
.xz-cap-track {
  position: relative;
  height: 34px;
  border: 1px solid #c6d2e0;
  border-radius: 2px;
  background: #f2f5f9;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 8px;
}
.xz-cap-hint {
  font-size: 12px;
  color: #708090;
  pointer-events: none;
}
.xz-cap-range {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  opacity: 0.92;
  cursor: ew-resize;
}
.xz-cap-agree {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 10.5px;
  color: #9ba5b0;
  line-height: 15px;
}
.xz-cap-foot {
  padding: 6px 14px;
  background: #f4f6f9;
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.xz-cap-foot.flip {
  flex-direction: row-reverse;
}
.xz-cap-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #7f8b98;
  cursor: pointer;
}
.xz-cap-lnk:hover {
  color: #1668d6;
  text-decoration: underline;
}
</style>
