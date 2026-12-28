<script setup>
import { ref } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap } from '../../game/engine'
import { AD_IMG } from '../../game/adAssets'

const props = defineProps({ go: Function })
const q = ref('')
const activeTab = ref('cool')
const newsTab = ref('hot')

// 复刻 2345 网址导航经典 8 列高密度矩阵（正经网站与推广陷阱浑然一体！）
const MATRIX_SITES = [
  { label: '快搜搜索', url: 'http://www.kuaisou.com/' },
  { label: '星空新闻', url: 'http://news.xingkong.cn/' },
  { label: '星空云盘', url: 'http://www.yunpan.cn/' },
  { label: '淘集市', url: 'http://www.taojishi.com/', red: true },
  { label: '星空邮箱', url: 'http://mail.xingkong.cn/' },
  { label: '五六七视频', url: 'http://www.567shipin.com/' },
  { label: '下载吧', url: 'http://www.xiazai8.com/' },
  { label: '东方财富', trap: 'shop_layout_shift' },
  { label: '爱淘宝', trap: 'hijack_nav_click', red: true },
  { label: '37游戏榜', trap: 'popup_yidao_click' },
  { label: '双12抢8888', trap: 'popup_macau_click', pill: true },
  { label: '23456游戏', trap: 'popup_yidao_click' },
  { label: '传奇专区', trap: 'popup_yidao_click', red: true },
  { label: '同城交友', trap: 'popup_mininews_click' },
  { label: '3600卫士', trap: 'popup_3600_click' },
  { label: '极速借钱', trap: 'shop_layout_shift' },
  { label: '道士带N狗', trap: 'popup_yidao_click' },
  { label: '1.76老传奇', trap: 'popup_yidao_click' },
  { label: '澳门直营', trap: 'popup_macau_click', red: true },
  { label: '免费小说', trap: 'popup_mininews_click' },
  { label: '高清大片', trap: 'hijack_nav_click' },
  { label: '装机必备', trap: 'popup_3600_click' },
  { label: '驱动提速', trap: 'popup_cleaner_click' },
  { label: '星空门户', url: 'http://www.xingkong.cn/' },
]

const COOL_SETS = {
  cool: [
    { cat: '页游', items: ['打金专区', '超超超变传奇', '传奇0充爽玩', '传奇高爆版', '道士无限月灵'], hot: 4, trap: 'popup_yidao_click' },
    { cat: '游戏', items: ['2026新传奇', '贪玩霸业首服', '1元租氪金号', '4399小游戏', '23456小游戏'], hot: 3, trap: 'popup_yidao_click' },
    { cat: '生活', items: ['极速花花借', '同城在线热聊', '大师免费测运', '全勤领888红包', '免费看大片'], hot: 0, trap: 'popup_macau_click' },
  ],
  game: [
    { cat: '传奇', items: ['一刀999公测', '复古1.76沙城', '屠龙宝刀就送', '散人打金服', 'VIP15特权服'], hot: 0, trap: 'popup_yidao_click' },
    { cat: '页游', items: ['贪玩霸业微端', '37游戏热榜', '道士带N条狗', '满屏光柱版', '装备秒回收'], hot: 2, trap: 'popup_yidao_click' },
    { cat: '福利', items: ['免费抽iPhone', '砸金蛋领豪礼', '首存送9999', '澳门直营专区', '现金体验金'], hot: 1, trap: 'popup_prize_egg' },
  ],
  video: [
    { cat: '影视', items: ['免费高清大片', '五六七视频', '午夜热门直播', '院线新片抢先', '人气歌手连麦'], hot: 1, trap: 'popup_novel_push' },
    { cat: '小说', items: ['《龙王归来》', '重生买显卡', '绝世神医下山', '全网爽文免费', '热播短剧大全'], hot: 0, trap: 'popup_novel_push' },
    { cat: '社交', items: ['同城在线热聊', '附近视频通话', '深夜语音互动', '职场八卦热帖', '热门壁纸合集'], hot: 0, trap: 'popup_fakecall' },
  ],
  office: [
    { cat: '办公', items: ['下载吧软件站', '星空云盘', '淘集市直采', '星空企业邮箱', '五六七教程'], urls: ['http://www.xiazai8.com/', 'http://www.yunpan.cn/', 'http://www.taojishi.com/', 'http://mail.xingkong.cn/', 'http://www.567shipin.com/'] },
    { cat: '工具', items: ['快搜搜索', '星空门户首页', '星空新闻资讯', '3600安全加速', '驱动极速升级'], urls: ['http://www.kuaisou.com/', 'http://www.xingkong.cn/', 'http://news.xingkong.cn/', null, null], trap: 'popup_3600_click' },
  ],
}

const PHOTO_CARDS = [
  { label: '一刀999屠龙霸业今日首服', img: AD_IMG.yidaoGoldDragon, tag: '页游', trap: 'popup_yidao_click' },
  { label: '澳门直营首存返利秒到', img: AD_IMG.macauLisboa, tag: '推广', trap: 'popup_macau_click' },
  { label: '同城美女在线语音互动', img: AD_IMG.datingCosplay, tag: '直播', top: true, trap: 'popup_mininews_click' },
  { label: '某明星深夜现身火锅店被拍', img: AD_IMG.newsHotpot, tag: '热议', trap: 'popup_mininews_click' },
]

const NEWS_SETS = {
  hot: [
    '震惊！办公室这 3 种水千万别喝，第 2 种你每天都在喝',
    '40 岁程序员辞职回老家养猪，半年后现状令人泪目',
    '重大通知！明天起全国天气大反转，出门必看',
    '下班副业月入过万？揭秘 99% 上班族不知道的秘密',
    '微软工程师曝光：Win7 系统变卡其实只需点一下这里',
    '年底全员福利大放送，最高可领 888 元现金补贴',
  ],
  soc: [
    '冷空气南下：明天起华东多地迎降温与大风预警',
    '年底报销季来临：办公采购电子发票开具新规',
    '实拍重庆老火锅店深夜排长队，市民直呼太香了',
    '职场人熬夜加班怎么缓解疲劳？专家给出 3 点建议',
    '冬季电脑静电与硬盘保养指南，防止数据意外丢失',
    '多地公布 2026 年底交通出行与高速免费时段提醒',
  ],
  ent: [
    '某明星深夜现身火锅店，身边神秘人身份引发热议',
    '2026 贺岁档影片预售开启，多部喜剧片领跑榜单',
    '人气歌手今晚直播间连麦点歌，在线人数突破 2.8 万',
    '经典怀旧老歌翻红，80/90 后网友直呼爷青回',
    '热播剧大结局反转不断，观众热议片尾隐藏彩蛋',
    '网游传奇 1.76 复古服邀请老戏骨代言引怀旧潮',
  ],
}

function onCoolClick(row, idx) {
  const url = row.urls?.[idx]
  if (url) props.go(url)
  else triggerTrap(row.trap || 'hijack_nav_click')
}

function onClickSite(item) {
  if (item.url) props.go(item.url)
  else triggerTrap(item.trap || 'hijack_nav_click')
}

function doSearch() {
  const word = q.value.trim()
  if (!word) {
    triggerTrap('hijack_nav_click')
    return
  }
  props.go(`http://www.kuaisou.com/s?wd=${encodeURIComponent(word)}`)
}
</script>

<template>
  <WebAdShell>
    <div class="n23-page">
      <!-- 1. 复刻真实 2345 顶部天气+农历+实用栏 -->
      <header class="n23-top">
        <div class="n23-logo" @click="triggerTrap('hijack_nav_click')">
          <span class="n23-badge">23456</span>
          <div>
            <b>23456.com</b>
            <small>网址导航 · 上网从这里开始</small>
          </div>
        </div>
        <div class="n23-weather" @click="triggerTrap('popup_weather_click')">
          <span>上海 <em>[切换]</em></span>
          <span>今 晴 12℃</span>
          <span>明 多云 14℃</span>
          <span class="n23-15d">15天天气</span>
        </div>
        <div class="n23-cal">
          <div>12月10日 星期四</div>
          <small>冬月初二 · 宜：准点下班</small>
        </div>
        <div class="n23-top-r">
          <span @click="go('http://mail.xingkong.cn/')">邮箱</span>
          <span @click="triggerTrap('hijack_nav_click')">换肤</span>
          <span class="n23-set-home" @click="triggerTrap('hijack_nav_click')">把23456设为主页</span>
        </div>
      </header>

      <!-- 2. 搜索通栏 + 热搜条 -->
      <div class="n23-search-band">
        <div class="n23-s-row">
          <span class="n23-s-brand">快搜</span>
          <form class="n23-s-form" @submit.prevent="doSearch">
            <input v-model="q" type="text" placeholder="2026年底放假安排最新变动" spellcheck="false" />
            <button type="submit">搜索一下</button>
          </form>
          <div class="n23-s-bullets">
            <div @click="triggerTrap('popup_mininews_click')">· 某明星深夜火锅店神秘人曝光</div>
            <div @click="triggerTrap('popup_3600_click')">· Win7 开机加速只需 3 秒</div>
          </div>
        </div>
        <div class="n23-hot-pills">
          <span @click="triggerTrap('popup_yidao_click')"><b>热</b> 一刀999屠龙霸业公测</span>
          <span @click="triggerTrap('popup_macau_click')"><b>荐</b> 2026全勤补贴现金红包</span>
          <span @click="triggerTrap('popup_mininews_click')"><b>新</b> 明天起全国天气大反转</span>
        </div>
      </div>

      <!-- 3. 经典窄图标条 -->
      <div class="n23-ico-strip">
        <span @click="triggerTrap('popup_3600_click')">360卫士</span>
        <span @click="triggerTrap('hijack_nav_click')">2345浏览器</span>
        <span @click="triggerTrap('popup_xiaoniao_click')">小鸟壁纸</span>
        <span @click="triggerTrap('popup_yidao_click')">页游大全</span>
        <span @click="go('http://www.567shipin.com/')">影视大厅</span>
        <span @click="go('http://www.taojishi.com/')">特卖商城</span>
        <span @click="go('http://www.yunpan.cn/')">星空云盘</span>
        <span @click="go('http://mail.xingkong.cn/')">企业邮箱</span>
        <span @click="go('http://www.xiazai8.com/')">软件下载</span>
      </div>

      <!-- 4. 核心 8 列高密度网址矩阵 -->
      <section class="n23-matrix">
        <div
          v-for="item in MATRIX_SITES"
          :key="item.label"
          class="n23-m-item"
          :class="{ red: item.red, pill: item.pill }"
          @click="onClickSite(item)"
        >
          {{ item.label }}
        </div>
      </section>

      <!-- 5. 酷站精选 Tabs -->
      <section class="n23-cool">
        <div class="n23-cool-tabs">
          <span :class="{ on: activeTab === 'cool' }" @click="activeTab = 'cool'">酷站精选</span>
          <span :class="{ on: activeTab === 'game' }" @click="activeTab = 'game'">热门游戏</span>
          <span :class="{ on: activeTab === 'video' }" @click="activeTab = 'video'">影视大厅</span>
          <span :class="{ on: activeTab === 'office' }" @click="activeTab = 'office'">办公常用</span>
        </div>
        <div class="n23-cool-rows">
          <div v-for="row in COOL_SETS[activeTab]" :key="row.cat" class="n23-cr">
            <span class="n23-cr-cat">{{ row.cat }}</span>
            <span
              v-for="(txt, idx) in row.items"
              :key="txt"
              class="n23-cr-link"
              :class="{ hot: idx === row.hot }"
              @click="onCoolClick(row, idx)"
            >
              {{ txt }}
            </span>
          </div>
        </div>
      </section>

      <!-- 6. 底部图文推广 + 头条资讯流 -->
      <div class="n23-bottom">
        <div class="n23-cards">
          <div v-for="c in PHOTO_CARDS" :key="c.label" class="n23-card" @click="triggerTrap(c.trap)">
            <div class="n23-c-img">
              <img :src="c.img" alt="" :class="{ top: c.top }" />
              <span>{{ c.tag }}</span>
            </div>
            <div class="n23-c-cap">{{ c.label }}</div>
          </div>
        </div>

        <aside class="n23-news">
          <div class="n23-n-tabs">
            <span :class="{ on: newsTab === 'hot' }" @click="newsTab = 'hot'">头条</span>
            <span :class="{ on: newsTab === 'soc' }" @click="newsTab = 'soc'">社会</span>
            <span :class="{ on: newsTab === 'ent' }" @click="newsTab = 'ent'">娱乐</span>
          </div>
          <ul>
            <li v-for="hl in NEWS_SETS[newsTab]" :key="hl" @click="triggerTrap('popup_mininews_click')">· {{ hl }}</li>
          </ul>
        </aside>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.n23-page {
  background: #f3f6fb;
  padding: 8px 10px 28px;
  color: #222;
}
.n23-top {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 6px 12px;
  background: #fff;
  border: 1px solid #e2e8f2;
  margin-bottom: 8px;
  font-size: 8pt;
}
.n23-logo {
  display: flex;
  align-items: center;
  gap: 6px;
}
.n23-badge {
  padding: 3px 6px;
  border-radius: 5px;
  background: linear-gradient(135deg, #1b85f0, #0c58c4);
  color: #fff;
  font-weight: 900;
  font-size: 10pt;
}
.n23-logo b {
  display: block;
  font-size: 10pt;
  color: #e63c20;
}
.n23-logo small {
  color: #88929e;
  font-size: 7pt;
}
.n23-weather {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #445;
}
.n23-weather em {
  font-style: normal;
  color: #88929e;
}
.n23-15d {
  padding: 1px 5px;
  border-radius: 3px;
  background: #3d8ef0;
  color: #fff;
  font-size: 7pt;
}
.n23-cal {
  color: #556;
  line-height: 14px;
}
.n23-cal small {
  color: #99a2ad;
  font-size: 7pt;
}
.n23-top-r {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 10px;
  color: #667;
}
.n23-set-home {
  padding: 2px 7px;
  border-radius: 3px;
  border: 1px solid #f0c298;
  background: #fff7ee;
  color: #d95218;
}

.n23-search-band {
  padding: 10px 14px;
  background: #fff;
  border: 1px solid #e2e8f2;
  margin-bottom: 8px;
}
.n23-s-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.n23-s-brand {
  font-size: 14pt;
  font-weight: 900;
  color: #2478e6;
}
.n23-s-form {
  flex: 1;
  max-width: 420px;
  display: flex;
  border: 2px solid #2b7cf0;
  border-radius: 4px;
  overflow: hidden;
}
.n23-s-form input {
  flex: 1;
  height: 30px;
  border: 0;
  outline: 0;
  padding: 0 10px;
  font-size: 9pt;
}
.win7 .n23-s-form button {
  min-width: 0;
  min-height: 0;
  height: 30px;
  padding: 0 16px;
  border: 0;
  border-radius: 0;
  background: #2b7cf0;
  color: #fff;
  font-weight: 700;
}
.win7 .n23-s-form button::before,
.win7 .n23-s-form button::after {
  content: none;
}
.n23-s-bullets {
  font-size: 7.5pt;
  color: #667;
  line-height: 15px;
}
.n23-s-bullets div:hover {
  color: #e63c20;
  text-decoration: underline;
}
.n23-hot-pills {
  margin-top: 7px;
  padding-left: 50px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 7.5pt;
  color: #556;
}
.n23-hot-pills span {
  padding: 1px 7px;
  border-radius: 10px;
  background: #f5f7fa;
}
.n23-hot-pills b {
  color: #e63020;
  margin-right: 3px;
}

.n23-ico-strip {
  display: flex;
  justify-content: space-between;
  padding: 6px 12px;
  background: #fff;
  border: 1px solid #e2e8f2;
  margin-bottom: 8px;
  font-size: 8pt;
  color: #334;
}
.n23-ico-strip span:hover {
  color: #1b6cd6;
}

.n23-matrix {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 2px;
  padding: 8px 10px;
  background: #fff;
  border: 1px solid #d6e2f0;
  margin-bottom: 8px;
}
.n23-m-item {
  padding: 6px 4px;
  text-align: center;
  font-size: 8.5pt;
  color: #222;
  border-radius: 2px;
}
.n23-m-item:hover {
  background: #eef5ff;
  color: #1668d6;
  text-decoration: underline;
}
.n23-m-item.red {
  color: #e0301c;
  font-weight: 700;
}
.n23-m-item.pill {
  background: linear-gradient(90deg, #ff385c, #ff7832);
  color: #fff;
  border-radius: 10px;
  font-weight: 700;
  font-size: 7.5pt;
  align-self: center;
  padding: 3px 4px;
}

.n23-cool {
  background: #fff;
  border: 1px solid #e2e8f2;
  margin-bottom: 8px;
}
.n23-cool-tabs {
  display: flex;
  border-bottom: 1px solid #e6ecf4;
  padding: 0 12px;
  gap: 18px;
  font-size: 8.5pt;
}
.n23-cool-tabs span {
  padding: 7px 4px;
  color: #556;
  border-top: 2px solid transparent;
}
.n23-cool-tabs span.on {
  border-top-color: #2478e6;
  color: #2478e6;
  font-weight: 700;
}
.n23-cool-rows {
  padding: 6px 12px 10px;
}
.n23-cr {
  display: grid;
  grid-template-columns: 44px repeat(5, 1fr);
  align-items: center;
  padding: 4px 0;
  font-size: 8.5pt;
}
.n23-cr-cat {
  color: #2478e6;
  font-weight: 700;
}
.n23-cr-link {
  color: #333;
}
.n23-cr-link.hot {
  color: #e0301c;
}
.n23-cr-link:hover {
  text-decoration: underline;
}

.n23-bottom {
  display: flex;
  gap: 10px;
}
.n23-cards {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}
.n23-card {
  background: #fff;
  border: 1px solid #e2e8f2;
  overflow: hidden;
}
.n23-c-img {
  position: relative;
  height: 76px;
  background: #141820;
}
.n23-c-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.n23-c-img img.top {
  object-position: center 15%;
}
.n23-c-img span {
  position: absolute;
  right: 4px;
  top: 4px;
  padding: 0 4px;
  background: rgba(216, 30, 20, 0.88);
  color: #fff;
  font-size: 7pt;
  border-radius: 2px;
}
.n23-c-cap {
  padding: 5px 7px;
  font-size: 8pt;
  font-weight: 700;
  color: #222;
}
.n23-news {
  flex: none;
  width: 246px;
  background: #fff;
  border: 1px solid #e2e8f2;
  padding: 8px 10px;
}
.n23-n-tabs {
  display: flex;
  gap: 14px;
  padding-bottom: 6px;
  margin-bottom: 6px;
  border-bottom: 1px solid #eef2f6;
  font-size: 8.5pt;
}
.n23-n-tabs span.on {
  padding: 1px 8px;
  border-radius: 3px;
  background: #2478e6;
  color: #fff;
  font-weight: 700;
}
.n23-news ul {
  margin: 0;
  padding: 0;
  list-style: none;
}
.n23-news li {
  padding: 4px 0;
  font-size: 8pt;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.n23-news li:hover {
  color: #e0301c;
  text-decoration: underline;
}
.n23-logo,
.n23-weather,
.n23-top-r span,
.n23-s-bullets div,
.n23-hot-pills span,
.n23-ico-strip span,
.n23-m-item,
.n23-cool-tabs span,
.n23-cr-link,
.n23-card,
.n23-n-tabs span,
.n23-news li {
  cursor: pointer;
}
</style>
