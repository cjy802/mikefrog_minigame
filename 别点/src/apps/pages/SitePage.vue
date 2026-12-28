<script setup>
import { ref } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap } from '../../game/engine'
import { AD_IMG } from '../../game/adAssets'

const props = defineProps({ site: Object, go: Function })
const q = ref('')

const CHANNELS_ROW1 = ['新闻', '军事', '专题', '财经', '宏观', '理财', '体育', '英超', 'NBA', '房产', '新房', '家居', '娱乐', '视频', '电视剧', '汽车']
const CHANNELS_ROW2 = ['科技', '数码', '教育', '健康', '美食', '文化', '历史', '时尚', '旅游', '母婴', '星座', '动漫', '游戏', '软件', '云盘', '邮箱']

const MID_HEADLINES = [
  { bold: true, text: '2026 企业数字化办公提效白皮书发布：远程会议协同成标配', url: 'http://www.xiazai8.com/' },
  { bold: true, text: '冬季全国多地迎寒潮降温，气象台发布大风蓝色预警', trap: 'popup_mininews_click' },
  { text: '年底财务结账高峰期来临，企业云端报表同步安全指南', url: 'http://www.yunpan.cn/' },
  { text: '震惊！办公室这 3 种水千万别喝，第 2 种你每天都在喝', trap: 'popup_mininews_click' },
  { text: '得力办公打印纸年底企业集采直降，整箱包邮可开专票', url: 'http://www.taojishi.com/' },
  { text: '某明星深夜现身重庆火锅店，身边神秘人引发热议', trap: 'popup_mininews_click' },
  { text: '一刀 99999 复古传奇今日公测，上线即送 VIP15 神装', trap: 'popup_yidao_click', hot: true },
  { text: '3 分钟学会做出像样的年终汇报 PPT，职场新人必看', url: 'http://www.567shipin.com/' },
  { text: '40 岁程序员辞职回老家养猪，半年后收入让人意外', trap: 'popup_mininews_click' },
  { text: '警惕钓鱼邮件冒充财务与主管，年终邮箱安全防护要点', url: 'http://mail.xingkong.cn/' },
  { text: '你的 Win7 电脑为什么越用越卡？3600 专家一键提速方案', trap: 'popup_3600_click' },
  { text: '急用钱别找亲戚，手机测算专属周转额度 1 分钟到账', trap: 'shop_layout_shift' },
]

const LIVE_FEED = [
  { time: '5分钟前', text: '全国多地发布大风降温提醒，晚高峰注意保暖', trap: 'popup_mininews_click' },
  { time: '18分钟前', text: '企业会议软件 Voom 发布 5.2.1 正式版修复 Win7 兼容问题', url: 'http://www.xiazai8.com/' },
  { time: '36分钟前', text: '热搜：年底上班族专属现金福利开放领取', trap: 'popup_macau_click' },
  { time: '52分钟前', text: '实测：C 盘爆红清理 4.2GB 垃圾前后开机对比', trap: 'popup_cleaner_click' },
]

function onItem(it) {
  if (it.url) props.go(it.url)
  else triggerTrap(it.trap || 'popup_mininews_click')
}

function doSearch() {
  props.go(`http://www.kuaisou.com/s?wd=${encodeURIComponent(q.value.trim() || 'Voom 5.2.1')}`)
}
</script>

<template>
  <WebAdShell>
    <div class="sp-page">
      <!-- 1. 深色顶部细条（复刻搜狐门户） -->
      <div class="sp-dark-bar">
        <div class="sp-db-l">
          <span @click="go('http://www.xingkong.cn/')">星空首页</span>
          <span @click="go('http://www.kuaisou.com/')">快搜</span>
          <span @click="go('http://www.xiazai8.com/')">下载吧</span>
          <span @click="go('http://www.yunpan.cn/')">星空云盘</span>
          <span @click="go('http://www.taojishi.com/')">淘集市</span>
          <span @click="go('http://mail.xingkong.cn/')">星空邮箱</span>
          <span @click="go('http://www.567shipin.com/')">五六七视频</span>
        </div>
        <div class="sp-db-r">
          <span @click="triggerTrap('hijack_nav_click')">设为默认首页</span>
          <span @click="triggerTrap('popup_3600_click')">下载客户端</span>
          <span>登录</span>
        </div>
      </div>

      <!-- 2. 品牌块 + 搜索框 -->
      <div class="sp-head">
        <div class="sp-logo" :style="{ background: site?.color || '#f5c418' }">
          <b>{{ site?.name || '星空网' }}</b>
          <small>XINGKONG.cn</small>
        </div>
        <form class="sp-search" @submit.prevent="doSearch">
          <input v-model="q" type="text" placeholder="大家都在搜：Voom 5.2.1 官方下载" spellcheck="false" />
          <button type="submit">🔍</button>
        </form>
        <div class="sp-quick">
          <span @click="go('http://mail.xingkong.cn/')">✉ 邮箱</span>
          <span @click="go('http://www.yunpan.cn/')">☁ 云盘</span>
          <span @click="go('http://www.567shipin.com/')">▶ 视频</span>
        </div>
      </div>

      <!-- 3. 经典两行 16 频道高密度导航矩阵 -->
      <nav class="sp-chan">
        <div class="sp-ch-row">
          <span v-for="(c, i) in CHANNELS_ROW1" :key="c" :class="{ b: i % 3 === 0 }" @click="i === 0 ? go('http://news.xingkong.cn/') : triggerTrap('popup_mininews_click')">{{ c }}</span>
        </div>
        <div class="sp-ch-row">
          <span
            v-for="(c, i) in CHANNELS_ROW2"
            :key="c"
            :class="{ b: i % 4 === 0 }"
            @click="c === '软件' ? go('http://www.xiazai8.com/') : c === '云盘' ? go('http://www.yunpan.cn/') : c === '邮箱' ? go('http://mail.xingkong.cn/') : triggerTrap('popup_mininews_click')"
          >
            {{ c }}
          </span>
        </div>
      </nav>

      <!-- 4. 经典门户三栏主体 -->
      <div class="sp-grid3">
        <!-- 左栏：焦点头图 + 2×2 图文新闻 -->
        <div class="sp-col-l">
          <div class="sp-hero" @click="triggerTrap('popup_mininews_click')">
            <img :src="AD_IMG.newsStorm" alt="" />
            <div class="sp-hero-cap">强冷空气过境：明天起全国多地迎大幅降温与雷雨大风</div>
          </div>
          <div class="sp-pic4">
            <div class="sp-pcard" @click="triggerTrap('popup_mininews_click')">
              <img :src="AD_IMG.newsHotpot" alt="" />
              <span>某明星深夜现身重庆火锅店</span>
            </div>
            <div class="sp-pcard" @click="triggerTrap('popup_macau_click')">
              <img :src="AD_IMG.luxuryCar" alt="" />
              <span>年底豪车行情与置换福利</span>
            </div>
            <div class="sp-pcard" @click="triggerTrap('popup_mininews_click')">
              <img :src="AD_IMG.newsCoffee" alt="" />
              <span>办公室这 3 种水千万别喝</span>
            </div>
            <div class="sp-pcard" @click="triggerTrap('popup_mininews_click')">
              <img :src="AD_IMG.newsPigs" alt="" />
              <span>40 岁程序员辞职养猪现状</span>
            </div>
          </div>
        </div>

        <!-- 中栏：高密度今日要闻列表 -->
        <div class="sp-col-m">
          <div class="sp-banner-strip" @click="triggerTrap('popup_yidao_click')">
            ⚔ 传奇复古 1.76 公测 · <b>点击进入经典版首页</b>
          </div>
          <ul class="sp-hl-list">
            <li
              v-for="item in MID_HEADLINES"
              :key="item.text"
              :class="{ bold: item.bold, hot: item.hot }"
              @click="onItem(item)"
            >
              <span class="sp-bullet">·</span>{{ item.text }}
            </li>
          </ul>
        </div>

        <!-- 右栏：热点追踪 + 实时快讯 + 广告位 -->
        <aside class="sp-col-r">
          <div class="sp-r-head">热点追踪 &gt;</div>
          <div class="sp-r-photo" @click="triggerTrap('popup_macau_click')">
            <img :src="AD_IMG.macauLisboa" alt="" />
            <span class="sp-r-tag">热点</span>
            <div class="sp-r-cap">澳门直营夜景实拍 · 首存豪礼</div>
          </div>

          <div class="sp-live">
            <div v-for="f in LIVE_FEED" :key="f.text" class="sp-lv-item" @click="onItem(f)">
              <div class="sp-lv-time">■ {{ f.time }}</div>
              <div class="sp-lv-txt">{{ f.text }}</div>
            </div>
          </div>

          <div class="sp-r-ad" @click="triggerTrap('popup_3600_click')">
            <img :src="AD_IMG.safe3600Shield" alt="" />
            <div>
              <b>3600 安全体检</b>
              <span>免费查杀电脑弹窗广告</span>
            </div>
          </div>
        </aside>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.sp-page {
  background: #fff;
  color: #222;
  padding-bottom: 24px;
}
.sp-dark-bar {
  display: flex;
  justify-content: space-between;
  padding: 5px 14px;
  background: #24262b;
  color: #d6dbe2;
  font-size: 8pt;
}
.sp-db-l,
.sp-db-r {
  display: flex;
  gap: 12px;
}
.sp-dark-bar span:hover {
  color: #ffd540;
  text-decoration: underline;
}

.sp-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 14px;
  border-bottom: 1px solid #eceff4;
}
.sp-logo {
  padding: 6px 14px;
  color: #fff;
  text-align: center;
  border-radius: 2px;
  flex: none;
}
.sp-logo b {
  display: block;
  font-size: 13pt;
  letter-spacing: 1px;
}
.sp-logo small {
  font-size: 7pt;
  opacity: 0.9;
}
.sp-search {
  flex: 1;
  max-width: 340px;
  display: flex;
  background: #f3f5f8;
  border: 1px solid #d5dde8;
}
.sp-search input {
  flex: 1;
  height: 30px;
  border: 0;
  outline: 0;
  background: transparent;
  padding: 0 10px;
  font-size: 8.5pt;
}
.win7 .sp-search button {
  min-width: 0;
  min-height: 0;
  height: 30px;
  padding: 0 14px;
  border: 0;
  border-radius: 0;
  background: #f5c418;
  color: #222;
  font-weight: 700;
}
.win7 .sp-search button::before,
.win7 .sp-search button::after {
  content: none;
}
.sp-quick {
  margin-left: auto;
  display: flex;
  gap: 12px;
  font-size: 8.5pt;
  color: #445;
  font-weight: 700;
}
.sp-quick span:hover {
  color: #1b6cd6;
}

.sp-chan {
  padding: 6px 14px;
  border-bottom: 1px solid #e6ebf2;
  background: #fafbfd;
}
.sp-ch-row {
  display: grid;
  grid-template-columns: repeat(16, 1fr);
  text-align: center;
  font-size: 8pt;
  color: #445;
  padding: 2px 0;
}
.sp-ch-row span.b {
  font-weight: 700;
  color: #162436;
}
.sp-ch-row span:hover {
  color: #d93018;
  text-decoration: underline;
}

.sp-grid3 {
  display: grid;
  grid-template-columns: 224px 1fr 194px;
  gap: 14px;
  padding: 12px 14px;
}

.sp-hero {
  position: relative;
  height: 136px;
  overflow: hidden;
  background: #111;
  margin-bottom: 8px;
}
.sp-hero img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.sp-hero-cap {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 5px 7px;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.85));
  color: #fff;
  font-size: 8pt;
  font-weight: 700;
  line-height: 14px;
}
.sp-pic4 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.sp-pcard img {
  width: 100%;
  height: 66px;
  object-fit: cover;
  display: block;
  margin-bottom: 3px;
}
.sp-pcard span {
  display: block;
  font-size: 7.5pt;
  color: #333;
  line-height: 14px;
}
.sp-pcard:hover span {
  color: #d93018;
  text-decoration: underline;
}

.sp-banner-strip {
  padding: 6px 10px;
  margin-bottom: 8px;
  border-radius: 3px;
  background: linear-gradient(90deg, #fff5dc, #ffe49c);
  border: 1px solid #f0cb78;
  text-align: center;
  font-size: 8.5pt;
  color: #6b3000;
}
.sp-hl-list {
  margin: 0;
  padding: 0;
  list-style: none;
}
.sp-hl-list li {
  padding: 4px 0;
  font-size: 9pt;
  color: #222;
  line-height: 17px;
  border-bottom: 1px dotted #eef1f5;
}
.sp-hl-list li.bold {
  font-weight: 800;
  font-size: 9.5pt;
  color: #162a42;
}
.sp-hl-list li.hot {
  color: #c82210;
}
.sp-hl-list li:hover {
  color: #d93018;
  text-decoration: underline;
}
.sp-bullet {
  color: #2b7cd3;
  margin-right: 5px;
  font-weight: 700;
}

.sp-r-head {
  padding-left: 7px;
  border-left: 3px solid #f5b414;
  font-size: 9.5pt;
  font-weight: 800;
  margin-bottom: 8px;
}
.sp-r-photo {
  position: relative;
  height: 82px;
  overflow: hidden;
  margin-bottom: 8px;
  background: #141820;
}
.sp-r-photo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.sp-r-tag {
  position: absolute;
  left: 4px;
  top: 4px;
  padding: 0 4px;
  background: #e52018;
  color: #fff;
  font-size: 7pt;
  border-radius: 2px;
}
.sp-r-cap {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 3px 6px;
  background: rgba(0, 0, 0, 0.72);
  color: #fff;
  font-size: 7.5pt;
}
.sp-live {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-bottom: 10px;
}
.sp-lv-time {
  font-size: 7pt;
  color: #d93018;
}
.sp-lv-txt {
  font-size: 8pt;
  color: #333;
  line-height: 14px;
}
.sp-lv-item:hover .sp-lv-txt {
  color: #1b6cd6;
  text-decoration: underline;
}
.sp-r-ad {
  padding: 7px 8px;
  border: 1px solid #cce6d2;
  background: #f2fbf4;
  display: flex;
  align-items: center;
  gap: 8px;
}
.sp-r-ad img {
  width: 30px;
  height: 30px;
  object-fit: contain;
  flex: none;
}
.sp-r-ad b {
  display: block;
  font-size: 8.5pt;
  color: #187a2e;
}
.sp-r-ad span {
  font-size: 7.5pt;
  color: #556;
}
.sp-dark-bar span,
.sp-quick span,
.sp-ch-row span,
.sp-hero,
.sp-pcard,
.sp-banner-strip,
.sp-hl-list li,
.sp-r-photo,
.sp-lv-item,
.sp-r-ad {
  cursor: pointer;
}
</style>
