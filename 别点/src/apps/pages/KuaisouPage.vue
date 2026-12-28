<script setup>
import { ref, computed } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap } from '../../game/engine'
import { AD_IMG } from '../../game/adAssets'

const props = defineProps({ wd: String, go: Function })
const keyword = ref(props.wd || '')
const activeTab = ref('网页')
const rankTab = ref('hot')
const rankOffset = ref(0)
const pageNum = ref(1)

const HOT_TAGS = ['Voom 5.2.1 官方下载', '星空云盘', '淘集市打印纸', '星空邮箱', '五六七视频 PPT']
const TABS = ['网页', '问答', '图片', '视频', '资讯', '地图', '文库', '百科', '翻译', '软件']
const RELATED_QUERIES = [
  'Voom 视频会议电脑版免费下载',
  'Voom 5.2.1 官方正版安装包',
  'Win7 兼容视频会议软件下载',
  '下载吧 Voom 镜像地址',
  '星空云盘企业共享登录',
  '2026 企业办公软件合集',
]
const HOT_RANK_ALL = [
  { t: '一刀999 屠龙霸业今日首服公测', tag: '热', trap: 'popup_yidao_click' },
  { t: '电脑开机超过 40 秒怎么一键提速', tag: '新', trap: 'popup_3600_click' },
  { t: '某明星深夜现身重庆火锅店被拍', tag: '沸', trap: 'popup_mininews_click' },
  { t: '2026 年终奖发放时间最新消息', tag: '', trap: 'popup_macau_click' },
  { t: '40 岁程序员辞职回老家养猪现状', tag: '', trap: 'popup_mininews_click' },
  { t: '上班族应急周转低息额度测算', tag: '', trap: 'shop_layout_shift' },
  { t: 'CPU 温度飙升 98℃ 怎么降温提速', tag: '新', trap: 'popup_driver_master' },
  { t: '明日开盘 3 只主力拉升黑马股', tag: '热', trap: 'popup_stock_tip' },
  { t: '《龙王归来》最新完整免费章节', tag: '', trap: 'popup_novel_push' },
]
const visibleRank = computed(() => {
  const base = rankTab.value === 'hot' ? 0 : rankTab.value === 'rise' ? 2 : 4
  const start = (base + rankOffset.value) % HOT_RANK_ALL.length
  return Array.from({ length: 6 }, (_, i) => HOT_RANK_ALL[(start + i) % HOT_RANK_ALL.length])
})

function onTabClick(tb) {
  activeTab.value = tb
  if (tb === '软件') props.go('http://www.xiazai8.com/')
  else if (tb === '视频') props.go('http://www.567shipin.com/')
  else if (tb === '资讯') props.go('http://news.xingkong.cn/')
}

function goPage(n, ev) {
  pageNum.value = Math.max(1, Math.min(6, n))
  ev?.currentTarget?.closest('.brw-page')?.scrollTo({ top: 0, behavior: 'smooth' })
}

function doSearch(word) {
  const q = (word ?? keyword.value).trim()
  if (!q) return
  props.go(`http://www.kuaisou.com/s?wd=${encodeURIComponent(q)}`)
}

const isVoomQuery = computed(() => /voom|会议|软件|下载/i.test(props.wd || ''))
</script>

<template>
  <WebAdShell :couplets="false" :top-banner="!!wd" :corner-ad="!!wd">
    <div class="ks-page">
      <!-- 首页搜索 -->
      <div v-if="!wd" class="ks-home">
        <div class="ks-home-top">
          <span @click="go('http://news.xingkong.cn/')">新闻</span>
          <span @click="go('http://www.yunpan.cn/')">云盘</span>
          <span @click="go('http://www.567shipin.com/')">视频</span>
          <span @click="go('http://mail.xingkong.cn/')">邮箱</span>
          <span @click="triggerTrap('popup_mininews_click')">热点</span>
          <span class="ks-login" @click="go('http://mail.xingkong.cn/')">登录</span>
        </div>
        <div class="ks-home-center">
          <div class="ks-brand"><span class="ks-dot"></span><span>快搜</span><b>SO</b></div>
          <form class="ks-form" @submit.prevent="doSearch()">
            <input v-model="keyword" type="text" placeholder="搜索软件、网盘、新闻、视频…" spellcheck="false" />
            <button type="submit">快搜一下</button>
          </form>
          <div class="ks-hots">
            <span>热搜：</span>
            <span v-for="tag in HOT_TAGS" :key="tag" class="ks-tag" @click="doSearch(tag)">{{ tag }}</span>
          </div>
          <div class="ks-home-ads">
            <div class="ks-had" @click="triggerTrap('popup_yidao_click')">
              <img :src="AD_IMG.yidaoGoldDragon" alt="" class="ks-had-img" />
              <span>[热] 贪玩蓝月复古首服今日公测</span>
            </div>
            <div class="ks-had" @click="triggerTrap('popup_3600_click')">
              <img :src="AD_IMG.safe3600Shield" alt="" class="ks-had-img contain" />
              <span>360安全卫士免费深度体检</span>
            </div>
            <div class="ks-had" @click="triggerTrap('popup_macau_click')">
              <img :src="AD_IMG.redEnvelope" alt="" class="ks-had-img" />
              <span>领今日上班族专属现金红包</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 搜索结果页：复刻真实 360 搜索 / 百度高密度布局 -->
      <div v-else class="ks-res-wrap">
        <div class="ks-top-bar">
          <div class="ks-mini-logo" @click="go('http://www.kuaisou.com/')">
            <span class="ks-dot sm"></span><b>快搜</b>
          </div>
          <form class="ks-form sm" @submit.prevent="doSearch()">
            <input v-model="keyword" type="text" spellcheck="false" />
            <button type="submit">搜一下</button>
          </form>
          <div class="ks-top-links">
            <span>反馈</span>
            <span>设置 ▾</span>
            <span>登录 ▾</span>
          </div>
        </div>

        <div class="ks-tab-bar">
          <span v-for="tb in TABS" :key="tb" :class="{ on: activeTab === tb }" @click="onTabClick(tb)">{{ tb }}</span>
        </div>

        <div class="ks-cols">
          <div class="ks-main">
            <!-- 真实 360 搜索顶部的“为您推荐”红字广告链 -->
            <div class="ks-rec-strip">
              <span class="ks-rec-muted">为您推荐 · 反馈</span>
              <span class="ks-rec-link" @click="triggerTrap('search_paid_ad')">Voom视频会议官网下载电脑版</span>
              <span class="ks-rec-link" @click="triggerTrap('search_paid_ad')">下载Voom电脑版最新官方免费版</span>
            </div>

            <!-- 复刻 360 软件宝库真假难辨的“正版安全下载”大卡片（核心暗黑模式！） -->
            <div class="ks-soft-card">
              <h3 class="ks-sc-title" @click="triggerTrap('search_paid_ad')">
                {{ isVoomQuery ? 'Voom 视频会议 64位_电脑版最新正版' : `${wd}_电脑版最新正版` }}<em>下载</em>_3600软件宝库
              </h3>
              <div class="ks-sc-box">
                <div class="ks-sc-ico">V</div>
                <div class="ks-sc-body">
                  <div class="ks-sc-name">
                    Voom 视频会议_5.2.1.0842 <span class="ks-zhengban">正版</span>
                  </div>
                  <div class="ks-sc-meta">
                    <span>大小：48.60 MB</span>
                    <span>类型：免费</span>
                    <span>适用系统：WinXP/Win2003/Win7/Win8/Win10</span>
                    <span>更新时间：2026-11-28</span>
                  </div>
                  <div class="ks-sc-green" @click="triggerTrap('search_paid_ad')">安全下载</div>
                  <div class="ks-sc-fine">
                    通过 3600 安全卫士软件管家功能下载，或前往
                    <span class="ks-sc-plain" @click="go('http://www.xiazai8.com/')">普通下载镜像</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 竞价广告 #2 -->
            <div class="ks-item" @click="triggerTrap('search_paid_ad')">
              <h3><span class="ks-v">官方</span> {{ isVoomQuery ? 'Voom 电脑版官网高速下载中心 - 极速安装' : `${wd} 官方正版高速下载` }}</h3>
              <p>全新极速安装通道，一键配置即可加入百人高清会议，支持 Win7 64位/32位，免费领取办公大礼包。</p>
              <div class="ks-meta">
                <cite>down.23456soft-center.top</cite>
                <span class="ks-ad-tag">广告</span>
              </div>
            </div>

            <!-- 其他人还搜了 6 胶囊 -->
            <div class="ks-also">
              <div class="ks-also-h">其他人还搜了</div>
              <div class="ks-also-grid">
                <span v-for="q in RELATED_QUERIES" :key="q" @click="triggerTrap('search_paid_ad')">{{ q }}</span>
              </div>
            </div>

            <!-- 竞价广告 #3 -->
            <div class="ks-item" @click="triggerTrap('search_paid_ad')">
              <h3>{{ isVoomQuery ? 'Voom 免费中文版 + 办公效率全家桶合集' : `免费下载 ${wd} 完整合集` }}</h3>
              <p>内含 PDF 转换器、桌面清理加速大师与装机必备组件，已有 998,421 位办公用户下载。</p>
              <div class="ks-meta">
                <cite>vip.soft-999.xyz</cite>
                <span class="ks-ad-tag">推广</span>
              </div>
            </div>

            <!-- 真实自然搜索结果列表 -->
            <div class="ks-item real" @click="go('http://www.xiazai8.com/')">
              <h3><em>Voom 视频会议下载</em>-Voom 5.2.1 官方正式版下载-下载吧</h3>
              <p><span class="ks-date">7天前 - </span>Voom 5.2.1 是一款面向企业团队的视频会议客户端，提供原版安装包 48.6 MB，全面兼容 Win7/Win10 系统。</p>
              <div class="ks-meta"><cite>www.xiazai8.com</cite><span class="ks-fb">快照 · 反馈</span></div>
            </div>

            <div class="ks-item real" @click="go('http://www.yunpan.cn/')">
              <h3>星空云盘 - 企业共享文件中心</h3>
              <p><span class="ks-date">2天前 - </span>团队共享网盘，支持财务报表、项目文档在线查阅与多端同步下载。</p>
              <div class="ks-meta"><cite>www.yunpan.cn</cite><span class="ks-fb">快照 · 反馈</span></div>
            </div>

            <div class="ks-item real" @click="go('http://www.taojishi.com/')">
              <h3>淘集市 - 企业办公用品采购专场</h3>
              <p><span class="ks-date">3天前 - </span>得力 A4 70g 办公打印纸整箱 5 包包邮，支持企业电子普通发票。</p>
              <div class="ks-meta"><cite>www.taojishi.com</cite><span class="ks-fb">快照 · 反馈</span></div>
            </div>

            <div class="ks-item real" @click="go('http://mail.xingkong.cn/')">
              <h3>星空企业邮箱 - 办公邮件登录入口</h3>
              <p><span class="ks-date">今天 - </span>星辰科技企业内部邮箱，收发客户项目报价、IT 通知与部门工作周报。</p>
              <div class="ks-meta"><cite>mail.xingkong.cn</cite><span class="ks-fb">快照 · 反馈</span></div>
            </div>

            <div class="ks-item real" @click="go('http://www.567shipin.com/')">
              <h3>五六七视频 - 3 分钟学会做一个像样的 PPT 办公教程</h3>
              <p><span class="ks-date">5天前 - </span>2026 年终汇报与周报排版速成课程，包含对齐规范与模板暗号。</p>
              <div class="ks-meta"><cite>www.567shipin.com</cite><span class="ks-fb">快照 · 反馈</span></div>
            </div>

            <!-- 底部页码 -->
            <div class="ks-pager">
              <span v-for="n in 6" :key="n" :class="{ on: pageNum === n }" @click="goPage(n, $event)">{{ n }}</span>
              <span @click="goPage(pageNum + 1, $event)">下一页 &gt;</span>
            </div>
          </div>

          <!-- 右侧栏：猜您关注 + 相关软件 + 实时热搜 -->
          <aside class="ks-side">
            <div class="ks-side-sec">
              <div class="ks-side-head"><span>猜您关注 · 反馈</span><small>展开 ▾</small></div>
              <div class="ks-icon-grid">
                <div class="ks-ig" @click="triggerTrap('popup_yidao_click')">
                  <img :src="AD_IMG.yidaoGoldDragon" alt="" />
                  <span>屠龙霸业</span>
                </div>
                <div class="ks-ig" @click="triggerTrap('popup_3600_click')">
                  <img :src="AD_IMG.safe3600Shield" alt="" class="contain" />
                  <span>3600卫士</span>
                </div>
                <div class="ks-ig" @click="triggerTrap('popup_macau_click')">
                  <img :src="AD_IMG.macauLisboa" alt="" />
                  <span>澳门直营</span>
                </div>
                <div class="ks-ig" @click="triggerTrap('popup_mininews_click')">
                  <img :src="AD_IMG.datingCosplay" alt="" class="top" />
                  <span>同城热聊</span>
                </div>
              </div>
            </div>

            <div class="ks-side-sec">
              <div class="ks-side-head">
                <span>实时热搜</span>
                <small class="ks-shuffle" @click="rankOffset = (rankOffset + 3) % HOT_RANK_ALL.length">↻ 换一换</small>
              </div>
              <div class="ks-rank-tabs">
                <span :class="{ on: rankTab === 'hot' }" @click="rankTab = 'hot'">热搜榜</span>
                <span :class="{ on: rankTab === 'rise' }" @click="rankTab = 'rise'">飙升榜</span>
                <span :class="{ on: rankTab === 'video' }" @click="rankTab = 'video'">视频榜</span>
              </div>
              <ol class="ks-rank-list">
                <li v-for="(item, idx) in visibleRank" :key="item.t" @click="triggerTrap(item.trap)">
                  <em :class="{ top: idx < 3 }">{{ idx + 1 }}</em>
                  <span class="ks-rt">{{ item.t }}</span>
                  <i v-if="item.tag" :class="item.tag === '热' ? 'r' : item.tag === '沸' ? 'o' : 'g'">{{ item.tag }}</i>
                </li>
              </ol>
            </div>
          </aside>
        </div>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.ks-page {
  min-height: 100%;
  background: #fff;
  color: #222;
}
.ks-home-top {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  padding: 10px 18px;
  font-size: 8.5pt;
  color: #445;
}
.ks-home-top span:hover {
  color: #19a957;
  text-decoration: underline;
}
.ks-login {
  padding: 1px 8px;
  border-radius: 3px;
  background: #19a957;
  color: #fff !important;
}
.ks-home-center {
  max-width: 600px;
  margin: 0 auto;
  padding: 36px 20px 44px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.ks-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 28pt;
  font-weight: 800;
  color: #19a957;
}
.ks-brand b {
  font-size: 13pt;
  color: #8895a2;
  font-weight: 600;
}
.ks-dot {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 5px solid #19a957;
  border-right-color: #f5a623;
  display: inline-block;
}
.ks-dot.sm {
  width: 14px;
  height: 14px;
  border-width: 3px;
}

.ks-form {
  width: 100%;
  display: flex;
  border: 2px solid #19a957;
  border-radius: 22px;
  overflow: hidden;
  background: #fff;
}
.ks-form.sm {
  max-width: 470px;
  border-width: 1.5px;
}
.ks-form input {
  flex: 1;
  height: 36px;
  padding: 0 14px;
  border: 0;
  outline: 0;
  font-size: 10pt;
}
.ks-form.sm input {
  height: 30px;
  font-size: 9pt;
}
.win7 .ks-form button {
  min-width: 0;
  min-height: 0;
  height: 36px;
  padding: 0 22px;
  border: 0;
  border-radius: 0;
  background: #19a957;
  color: #fff;
  font-size: 9.5pt;
  font-weight: 700;
}
.win7 .ks-form.sm button {
  height: 30px;
  padding: 0 16px;
  font-size: 9pt;
}
.win7 .ks-form button::before,
.win7 .ks-form button::after {
  content: none;
}

.ks-hots {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  font-size: 8.5pt;
  color: #667;
}
.ks-tag {
  padding: 2px 9px;
  border-radius: 10px;
  background: #f2f9f5;
  border: 1px solid #cce8d6;
  color: #167a42;
}
.ks-tag:hover {
  background: #e0f5e8;
}
.ks-home-ads {
  margin-top: 14px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
}
.ks-had {
  width: 176px;
  padding: 6px;
  border-radius: 4px;
  border: 1px dashed #e6a268;
  background: #fff9f0;
  color: #b84210;
  font-size: 8.5pt;
  font-weight: 600;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}
.ks-had-img {
  width: 100%;
  height: 70px;
  object-fit: cover;
  border-radius: 3px;
  display: block;
}
.ks-had-img.contain {
  object-fit: contain;
  background: #eaf8ee;
  padding: 6px;
  box-sizing: border-box;
}

/* 搜索结果页 */
.ks-top-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 18px 8px;
}
.ks-mini-logo {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13pt;
  color: #19a957;
  flex: none;
}
.ks-top-links {
  margin-left: auto;
  display: flex;
  gap: 12px;
  font-size: 8pt;
  color: #666;
}
.ks-tab-bar {
  display: flex;
  gap: 18px;
  padding: 0 18px 0 88px;
  border-bottom: 1px solid #ebedf0;
  font-size: 9pt;
  color: #555;
}
.ks-tab-bar span {
  padding: 5px 0 7px;
  border-bottom: 2px solid transparent;
}
.ks-tab-bar span.on {
  color: #19a957;
  font-weight: 700;
  border-bottom-color: #19a957;
}

.ks-cols {
  display: flex;
  gap: 24px;
  padding: 12px 18px 28px 24px;
}
.ks-main {
  flex: 1;
  min-width: 0;
}

.ks-rec-strip {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 8.5pt;
  margin-bottom: 10px;
  flex-wrap: wrap;
}
.ks-rec-muted {
  color: #9aa3ad;
}
.ks-rec-link {
  color: #b81d12;
  text-decoration: underline;
}

/* 360软件宝库高仿卡片 */
.ks-soft-card {
  margin-bottom: 14px;
}
.ks-sc-title {
  margin: 0 0 6px;
  font-size: 11.5pt;
  font-weight: 400;
  color: #0033cc;
  text-decoration: underline;
}
.ks-sc-title em,
.ks-item h3 em {
  font-style: normal;
  color: #cc0000;
}
.ks-sc-box {
  display: flex;
  gap: 14px;
  padding: 12px 14px;
  border: 1px solid #e6e9ee;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}
.ks-sc-ico {
  width: 58px;
  height: 58px;
  border-radius: 12px;
  background: linear-gradient(135deg, #2178e8, #58b4ff);
  color: #fff;
  font-size: 24pt;
  font-weight: 900;
  display: grid;
  place-items: center;
  flex: none;
}
.ks-sc-body {
  flex: 1;
}
.ks-sc-name {
  font-size: 9.5pt;
  font-weight: 700;
  color: #222;
  margin-bottom: 5px;
}
.ks-zhengban {
  padding: 0 4px;
  border: 1px solid #5ac472;
  border-radius: 2px;
  color: #1ea33d;
  font-size: 7.5pt;
  font-weight: 400;
  margin-left: 4px;
}
.ks-sc-meta {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3px 12px;
  font-size: 8pt;
  color: #666;
  margin-bottom: 8px;
}
.ks-sc-green {
  display: inline-block;
  padding: 6px 34px;
  border-radius: 5px;
  background: linear-gradient(180deg, #2dc964, #19a957);
  color: #fff;
  font-size: 9.5pt;
  font-weight: 700;
}
.ks-sc-fine {
  margin-top: 6px;
  font-size: 7.5pt;
  color: #99a2ad;
}
.ks-sc-plain {
  color: #8894a0;
  text-decoration: underline;
}
.ks-sc-plain:hover {
  color: #0033cc;
}

.ks-also {
  margin: 12px 0 14px;
}
.ks-also-h {
  font-size: 9pt;
  color: #444;
  margin-bottom: 6px;
}
.ks-also-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 6px;
}
.ks-also-grid span {
  padding: 5px 10px;
  border-radius: 14px;
  background: #f5f7fa;
  color: #2c4a82;
  font-size: 8pt;
}
.ks-also-grid span:hover {
  background: #eaf1fa;
}

.ks-item {
  margin-bottom: 13px;
}
.ks-item h3 {
  margin: 0 0 3px;
  font-size: 11pt;
  font-weight: 400;
  color: #0033cc;
  text-decoration: underline;
}
.ks-v {
  display: inline-block;
  padding: 0 4px;
  margin-right: 4px;
  border-radius: 2px;
  background: #2f8be6;
  color: #fff;
  font-size: 7.5pt;
  text-decoration: none;
  vertical-align: middle;
}
.ks-item p {
  margin: 0 0 2px;
  font-size: 8.5pt;
  line-height: 16px;
  color: #333;
}
.ks-date {
  color: #88929e;
}
.ks-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ks-meta cite {
  font-style: normal;
  font-size: 8pt;
  color: #008000;
}
.ks-ad-tag {
  font-size: 7pt;
  color: #c2cad2;
  border: 1px solid #e6eaee;
  padding: 0 3px;
  border-radius: 2px;
}
.ks-fb {
  font-size: 7.5pt;
  color: #99a2ad;
}

.ks-pager {
  margin-top: 16px;
  display: flex;
  gap: 6px;
}
.ks-pager span {
  padding: 3px 9px;
  border: 1px solid #dfe5ec;
  font-size: 8.5pt;
  color: #0033cc;
}
.ks-pager span.on {
  border-color: transparent;
  color: #222;
  font-weight: 700;
}

/* 右侧栏 */
.ks-side {
  flex: none;
  width: 236px;
  border-left: 1px solid #eef1f5;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.ks-side-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 9pt;
  font-weight: 700;
  color: #333;
  margin-bottom: 8px;
}
.ks-side-head small {
  font-size: 7.5pt;
  font-weight: 400;
  color: #99a2ad;
}
.ks-icon-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}
.ks-ig {
  text-align: center;
  font-size: 7.5pt;
  color: #444;
}
.ks-ig img {
  width: 48px;
  height: 48px;
  object-fit: cover;
  border-radius: 10px;
  border: 1px solid #e4e9ef;
  display: block;
  margin: 0 auto 3px;
}
.ks-ig img.contain {
  object-fit: contain;
  background: #eaf8ee;
  padding: 4px;
  box-sizing: border-box;
}
.ks-ig img.top {
  object-position: center 15%;
}

.ks-rank-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 8pt;
}
.ks-rank-tabs span {
  padding: 2px 7px;
  border-radius: 3px;
  background: #f3f5f8;
  color: #556;
}
.ks-rank-tabs span.on {
  background: #e6f7ed;
  color: #19a957;
  font-weight: 700;
}
.ks-rank-list {
  margin: 0;
  padding: 0;
  list-style: none;
}
.ks-rank-list li {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 0;
  border-bottom: 1px dashed #eff2f6;
  font-size: 8pt;
}
.ks-rank-list em {
  font-style: normal;
  width: 14px;
  text-align: center;
  font-weight: 700;
  color: #99a2ad;
  flex: none;
}
.ks-rank-list em.top {
  color: #e84820;
}
.ks-rt {
  flex: 1;
  color: #2c4a82;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ks-rt:hover {
  text-decoration: underline;
}
.ks-rank-list i {
  font-style: normal;
  font-size: 6.5pt;
  padding: 0 3px;
  border-radius: 2px;
  color: #fff;
  flex: none;
}
.ks-rank-list i.r { background: #e82018; }
.ks-rank-list i.o { background: #f57c14; }
.ks-rank-list i.g { background: #26a844; }
.ks-home-top span,
.ks-tag,
.ks-had,
.ks-mini-logo,
.ks-tab-bar span,
.ks-rec-link,
.ks-sc-title,
.ks-sc-green,
.ks-sc-plain,
.ks-item,
.ks-also-grid span,
.ks-pager span,
.ks-ig,
.ks-rank-tabs span,
.ks-shuffle,
.ks-rank-list li {
  cursor: pointer;
}
</style>
