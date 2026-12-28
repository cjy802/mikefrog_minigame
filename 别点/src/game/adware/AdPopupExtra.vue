<script setup>
import AppIcon from '../../components/AppIcon.vue'
import { AD_IMG, WALLPAPERS } from '../adAssets'

const props = defineProps({
  p: { type: Object, required: true },
})

const emit = defineEmits(['close', 'fakeClose', 'fakeCorner', 'trap', 'megaExpand'])

function wpOf(p) {
  return WALLPAPERS[p.wpIdx || 1] || WALLPAPERS[1]
}
</script>

<template>
  <!-- 19. 小鸟壁纸 4K 动态桌面推荐 -->
  <div v-if="p.kind === 'xiaoniao_wp'" class="x20-card x20-xiaoniao">
    <div class="x20-head xn">
      <img :src="AD_IMG.adBird" alt="" class="x20-hico" />
      <span>小鸟壁纸 · 4K 动态桌面精选</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-col" @click="emit('trap', p, 'popup_xiaoniao_click')">
      <div class="x20-wp-hero">
        <img :src="wpOf(p).img" alt="" />
        <span class="x20-wp-tag">4K 超清 · {{ wpOf(p).name }}</span>
      </div>
      <div class="x20-wp-row">
        <div>
          <div class="x20-t">厌倦了单调的系统默认壁纸？</div>
          <div class="x20-s">一键启用小鸟壁纸，每日自动切换高清动态桌面</div>
        </div>
        <span class="x20-cta cyan">一键换壁纸</span>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_xiaoniao_click')">设为壁纸并关闭</span>
    </div>
  </div>

  <!-- 20. 2345好压 · 装机必备精选推荐 -->
  <div v-else-if="p.kind === 'haozip_ad'" class="x20-card x20-haozip">
    <div class="x20-head hz">
      <AppIcon name="zip" :size="15" class="x20-png" />
      <span>2345好压 · 装机必备推荐</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_haozip_click')">
      <img :src="AD_IMG.adOfficePpt" alt="" class="x20-thumb" />
      <div class="x20-info">
        <div class="x20-t">2345 办公效率套装免费升级</div>
        <div class="x20-s">内置 2345好压、看图王与加速浏览器，解压提速 300%</div>
        <div class="x20-cta blue">立即免费升级</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_haozip_click')">关闭并检查更新</span>
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 21. 2345看图王 · 高清精选画报 -->
  <div v-else-if="p.kind === 'kantu_2345'" class="x20-card x20-kantu">
    <div class="x20-head kt">
      <AppIcon name="lib-pictures" :size="15" class="x20-png" />
      <span>2345看图王 · 今日高清画报</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-col" @click="emit('trap', p, 'popup_kantu_click')">
      <div class="x20-dual-pics">
        <img :src="AD_IMG.wpSakura" alt="" />
        <img :src="AD_IMG.wpMountain" alt="" />
      </div>
      <div class="x20-wp-row">
        <div>
          <div class="x20-t">海量 8K 风景与唯美高清壁纸免费看</div>
          <div class="x20-s">打开百兆大图只需 0.1 秒，支持 69 种图片格式</div>
        </div>
        <span class="x20-cta sky">浏览画报</span>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_kantu_click')">收藏并关闭</span>
    </div>
  </div>

  <!-- 22. 金山毒霸 · 发现高危木马拦截警报 -->
  <div v-else-if="p.kind === 'duba_alert'" class="x20-card x20-duba">
    <div class="x20-head db">
      <i class="x20-mark db">毒</i>
      <span>金山毒霸 · 云安全监控警报</span>
      <span class="x20-fx" @click.stop="p.fakeTopX ? emit('fakeClose', p) : emit('close', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_duba_click')">
      <div class="x20-sec-box">
        <img :src="AD_IMG.adSecurity" alt="" />
        <b>高危 ×{{ p.threats || 5 }}</b>
      </div>
      <div class="x20-info">
        <div class="x20-t red">拦截到 {{ p.threats || 5 }} 个可疑后台木马启动项</div>
        <div class="x20-s">您的办公文档与网银密码存在泄露风险，建议立即深度查杀。</div>
        <div class="x20-cta navy">立即一键查杀</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_duba_click')">忽略并开启毒霸护航</span>
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">忽略</span>
    </div>
  </div>

  <!-- 23. 搜狗今日新知 · 输入法右下角热点 -->
  <div v-else-if="p.kind === 'sogou_news'" class="x20-card x20-sogou">
    <div class="x20-head sg">
      <i class="x20-mark sg">搜</i>
      <span>搜狗今日新知 · 实时热榜</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_sogou_click')">
      <img :src="AD_IMG.adSogouNews" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t">多地最新社保与公积金调整方案公布</div>
        <div class="x20-sg-list">
          <div>· 为什么越忙的上班族反而存不下钱？</div>
          <div>· 2026 年终奖扣税新规速查表 &gt;&gt;</div>
        </div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_sogou_click')">换一批并订阅</span>
    </div>
  </div>

  <!-- 24. WPS 热点 · 稻壳年终 PPT 模板 0 元领 -->
  <div v-else-if="p.kind === 'wps_hot'" class="x20-card x20-wps">
    <div class="x20-head wps">
      <i class="x20-mark wps">W</i>
      <span>WPS 热点 · 稻壳年终特惠</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_wps_click')">
      <img :src="AD_IMG.adOfficePpt" alt="" class="x20-thumb" />
      <div class="x20-info">
        <div class="x20-t">2026 年终总结汇报 PPT 模板 <b>0元领</b></div>
        <div class="x20-s">套用即出高管级排版图表，限今日前 500 名办公用户免费领取。</div>
        <div class="x20-cta crimson">免费领取全部模板</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_wps_click')">保存模板后关闭</span>
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">暂不需要</span>
    </div>
  </div>

  <!-- 25. 360画报 · 锁屏精选壁纸卡片 -->
  <div v-else-if="p.kind === 'huabao_360'" class="x20-card x20-dark">
    <div class="x20-head hb">
      <img :src="AD_IMG.safe3600Shield" alt="" class="x20-png" />
      <span>360画报 · 锁屏壁纸中心</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-col dark" @click="emit('trap', p, 'popup_huabao_click')">
      <div class="x20-wp-hero">
        <img :src="wpOf(p).img" alt="" />
        <span class="x20-wp-tag">今日热门画报 · 98万人已设</span>
      </div>
      <div class="x20-wp-row">
        <div>
          <div class="x20-t light">开启 360 锁屏画报，电脑待机秒变艺术展</div>
          <div class="x20-s light">每天自动推送风景 / 人文 / 影视高清大图</div>
        </div>
        <span class="x20-cta green">开启画报</span>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_huabao_click')">开启画报后关闭</span>
    </div>
  </div>

  <!-- 26. 暴风影音 · 院线大片每日首播 -->
  <div v-else-if="p.kind === 'baofeng_vod'" class="x20-card x20-dark x20-baofeng">
    <div class="x20-head bf">
      <AppIcon name="lib-videos" :size="15" class="x20-png" />
      <span>暴风影音 · 每日院线热播</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row dark" @click="emit('trap', p, 'popup_baofeng_click')">
      <img :src="AD_IMG.adCinema" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t gold">《沙城风云 2026》4K 蓝光完整版上线</div>
        <div class="x20-s light">高分动作大片，免会员在线极速播放</div>
        <div class="x20-cta purple">立即高清观看</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_baofeng_click')">加入稍后看</span>
      <span class="x20-lnk light" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 27. 迅雷看看 · 7 天极速通道免费领 -->
  <div v-else-if="p.kind === 'xunlei_vip'" class="x20-card x20-xunlei">
    <div class="x20-head xl">
      <i class="x20-mark xl">迅</i>
      <span>迅雷极速下载 · 特权卡派发</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_xunlei_click')">
      <div class="x20-xl-badge"><b>100M</b><span>满速通道</span></div>
      <div class="x20-info">
        <div class="x20-t">送您一张 <b>7 天超级加速体验卡</b></div>
        <div class="x20-s">下载办公大文件不再限速 50KB/s，立即解锁宽带满速。</div>
        <div class="x20-cta blue">0 元激活极速通道</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">暂不开通</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_xunlei_click')">自动试用7天</span>
    </div>
  </div>

  <!-- 28. 2345天气王 · 极端降温暴雨预警 -->
  <div v-else-if="p.kind === 'weather_pop'" class="x20-card x20-weather">
    <div class="x20-head wt">
      <i class="x20-mark wt">气</i>
      <span>2345天气王 · 气象红色预警</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_weather_click')">
      <img :src="AD_IMG.adWeather" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t red">今晚局部骤降 {{ p.tempDrop || 14 }}℃ 伴雷阵雨</div>
        <div class="x20-s">查看未来 15 天逐小时天气与下班通勤预警 &gt;&gt;</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_weather_click')">订阅每日天气</span>
      <span class="x20-lnk" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 29. 双12/年终大促 · 清空购物车超级红包 -->
  <div v-else-if="p.kind === 'shop_1111'" class="x20-card x20-promo">
    <div class="x20-head pr">
      <i class="x20-mark pr">惠</i>
      <span>年终狂欢大促 · 限时补贴</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row promo" @click="emit('trap', p, 'popup_shop1111_click')">
      <img :src="AD_IMG.adShopping" alt="" class="x20-thumb" />
      <div class="x20-info">
        <div class="x20-t gold display">满 ¥99 立减 ¥50 超级补贴券</div>
        <div class="x20-s light">全场数码办公通用，距离本轮补贴结束仅剩 01:48</div>
        <div class="x20-cta gold">立即拆红包</div>
      </div>
    </div>
    <div class="x20-foot promo" :class="{ flip: p.flip }">
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">放弃红包</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_shop1111_click')">保留红包资格</span>
    </div>
  </div>

  <!-- 30. 欢乐斗地主 / 雀神麻将 · 免费赢话费 -->
  <div v-else-if="p.kind === 'chess_doudizhu'" class="x20-card x20-chess">
    <div class="x20-head ch">
      <i class="x20-mark ch">雀</i>
      <span>雀神麻将大厅 · 赢 50 元话费</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row chess" @click="emit('trap', p, 'popup_chess_click')">
      <img :src="AD_IMG.adMahjong" alt="" class="x20-thumb" />
      <div class="x20-info">
        <div class="x20-t gold display">开局送 88,888 欢乐豆 · 赢局兑话费</div>
        <div class="x20-s light">午休 3 分钟一局，无需排队真人秒开桌</div>
        <div class="x20-cta gold">立即领豆开局</div>
      </div>
    </div>
    <div class="x20-foot chess" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_chess_click')">领话费后关闭</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 31. 老中医在线问诊 · 上班族熬夜护肝偏方 -->
  <div v-else-if="p.kind === 'tcm_clinic'" class="x20-card x20-tcm">
    <div class="x20-head tcm">
      <i class="x20-mark tcm">养</i>
      <span>百年养生堂 · 健康资讯</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row tcm" @click="emit('trap', p, 'popup_tcm_click')">
      <img :src="AD_IMG.adTcm" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t brown serif">久坐加班眼睛干涩、容易犯困？</div>
        <div class="x20-s">老中医日常调理方：每日一杯草本茶，7 天缓解疲劳</div>
      </div>
    </div>
    <div class="x20-foot tcm" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_tcm_click')">免费咨询专家</span>
    </div>
  </div>

  <!-- 32. 2026 流年运势 · 免费测算升职财位 -->
  <div v-else-if="p.kind === 'fortune_zodiac'" class="x20-card x20-fortune">
    <div class="x20-head ft">
      <i class="x20-mark ft">易</i>
      <span>周易流年运势 · 事业财运精批</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row fortune" @click="emit('trap', p, 'popup_fortune_click')">
      <img :src="AD_IMG.adZodiac" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t gold serif">年底贵人运最旺的 3 大生肖揭晓</div>
        <div class="x20-s light">免费测算明年升职加薪窗口期与事业财位</div>
        <div class="x20-cta gold">立即免费测算</div>
      </div>
    </div>
    <div class="x20-foot fortune" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_fortune_click')">领取运势锦囊</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">暂不测算</span>
    </div>
  </div>

  <!-- 33. 全能 PDF 转换大师 · 免费体验版 -->
  <div v-else-if="p.kind === 'pdf_convert'" class="x20-card x20-pdf">
    <div class="x20-head pdf">
      <i class="x20-mark pdf">PDF</i>
      <span>全能 PDF 转换大师 · 办公推荐</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_pdf_click')">
      <img :src="AD_IMG.adPdfDesk" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t">PDF 一键无损转 Word / Excel / 图片</div>
        <div class="x20-s">保留原排版不乱码，支持批量合并加密，限时免费安装。</div>
        <div class="x20-cta crimson">免费下载体验</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">稍后</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_pdf_click')">免费安装体验</span>
    </div>
  </div>

  <!-- 34. 极速卖车网 · 爱车高价精准估价 -->
  <div v-else-if="p.kind === 'used_car'" class="x20-card x20-car">
    <div class="x20-head car">
      <i class="x20-mark car">车</i>
      <span>极速卖车直卖网 · 限时补贴</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_usedcar_click')">
      <img :src="AD_IMG.adUsedCar" alt="" class="x20-thumb" />
      <div class="x20-info">
        <div class="x20-t">个人二手车直卖，比车商多卖 <b>20%</b></div>
        <div class="x20-s">全国高价上门收车，当天过户秒打款，3 秒查询行情价</div>
        <div class="x20-cta orange">立即精准估价</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_usedcar_click')">免费查估价</span>
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 35. 快递包裹滞留提醒 · 高仿物流通知 -->
  <div v-else-if="p.kind === 'parcel_scam'" class="x20-card x20-parcel">
    <div class="x20-head pc">
      <i class="x20-mark pc">速</i>
      <span>快递异常派送通知</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_parcel_click')">
      <img :src="AD_IMG.adParcel" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t">运单 <b>{{ p.code || 'SF829401' }}</b> 地址异常待核实</div>
        <div class="x20-s">您的包裹已滞留分拨中心，请于今日 18:00 前核对收件地址。</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">忽略</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_parcel_click')">重新派送确认</span>
    </div>
  </div>

  <!-- 36. 午间外卖神券 · ¥20 满减红包倒计时 -->
  <div v-else-if="p.kind === 'takeout_coupon'" class="x20-card x20-takeout">
    <div class="x20-head tk">
      <i class="x20-mark tk">券</i>
      <span>午间外卖餐补 · 即将过期</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_takeout_click')">
      <img :src="AD_IMG.adTakeout" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t red">¥20 无门槛午餐神券仅剩 04:59</div>
        <div class="x20-s">周边品牌快餐与饮品立减，逾期自动作废</div>
        <div class="x20-cta yellow">一键领券点餐</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_takeout_click')">领券放卡包</span>
      <span class="x20-lnk" @click.stop="emit('close', p)">不需要</span>
    </div>
  </div>

  <!-- 37. 居家副业兼职 · 手机打字日结 300+ -->
  <div v-else-if="p.kind === 'parttime_job'" class="x20-card x20-job">
    <div class="x20-head jb">
      <i class="x20-mark jb">聘</i>
      <span>居家副业直聘 · 日结结算</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_parttime_click')">
      <img :src="AD_IMG.loanCash" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t">下班兼职打字/听书校对 · 日结 ¥300+</div>
        <div class="x20-s">不限学历经验，每天利用 1 小时碎片时间轻松增收</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_parttime_click')">添加导师微信</span>
    </div>
  </div>

  <!-- 38. 高仿 Windows 7 激活助手 · 副本不是正版 -->
  <div v-else-if="p.kind === 'win_activate'" class="x20-card x20-winact win7">
    <div class="x20-head wa">
      <AppIcon name="dlg-warn" :size="15" />
      <span>Wimdows 7 激活向导</span>
      <span class="x20-fx wa-x" @click.stop="p.fakeTopX ? emit('fakeClose', p) : emit('close', p)">×</span>
    </div>
    <div class="x20-body-row wa" @click="emit('trap', p, 'popup_winact_click')">
      <AppIcon name="dlg-error" :size="36" />
      <div class="x20-info">
        <div class="x20-t">此 Wimdows 副本不是正版，将在 3 天后黑屏</div>
        <div class="x20-s">请立即下载运行「万能一键永久激活工具」恢复正常办公授权。</div>
      </div>
    </div>
    <div class="x20-foot wa">
      <div class="ad-pair" :class="{ flip: p.flip }">
        <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">稍后提醒</span>
        <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_winact_click')">自动激活并重启</span>
      </div>
      <button type="button" class="default" @click.stop="emit('trap', p, 'popup_winact_click')">立即激活</button>
    </div>
  </div>

  <!-- 39. 男性向暗擦边：夜色微醺 · 深夜情感连麦 -->
  <div v-else-if="p.kind === 'late_night_live'" class="x20-card x20-flirt-dark">
    <div class="x20-head fl1">
      <i class="x20-mark fl1">夜</i>
      <span>夜色微醺 · 深夜私密连麦房</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_latenight_live')">
      <img :src="AD_IMG.adFlirtF1" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t rose">夜深了还没睡？22:00 专属房间已开启</div>
        <div class="x20-s light">同城小姐姐在线一对一语聊，进来听听她今晚的心事…</div>
        <div class="x20-cta rose">悄悄进房看看</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_latenight_live')">隐身进房试听</span>
    </div>
  </div>

  <!-- 40. 男性向暗擦边：国际车展高清画报图集 -->
  <div v-else-if="p.kind === 'silk_gallery'" class="x20-card x20-dark">
    <div class="x20-head fl2">
      <i class="x20-mark fl2">图</i>
      <span>车展高清画报 · 精选未修图集</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-col" @click="emit('trap', p, 'popup_silk_gallery')">
      <div class="x20-wp-hero">
        <img :src="AD_IMG.adFlirtF2" alt="" class="top-crop" />
        <span class="x20-wp-tag">1 / 18 · 第 3 张网友直呼顶不住</span>
      </div>
      <div class="x20-wp-row">
        <div>
          <div class="x20-t light">2026 国际车展后台高清抓拍合集</div>
          <div class="x20-s light">点击查看完整高清大图，免登录无水印浏览</div>
        </div>
        <span class="x20-cta rose">看完整图集</span>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_silk_gallery')">查看下一张</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 41. 男性向暗擦边：同城心动速配 · 附近的人 -->
  <div v-else-if="p.kind === 'secret_nearby'" class="x20-card x20-flirt-soft">
    <div class="x20-head fl3">
      <i class="x20-mark fl3">缘</i>
      <span>同城心动速配 · 附近来访提醒</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_secret_nearby')">
      <img :src="AD_IMG.adFlirtF3" alt="" class="x20-thumb sm top-crop" />
      <div class="x20-info">
        <div class="x20-t">距你 680 米的「林晚」刚反复查看了你</div>
        <div class="x20-s">对方已向你发送打招呼消息，回复一句即可开启一对一私聊</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">忽略</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_secret_nearby')">隐身查看资料</span>
    </div>
  </div>

  <!-- 42. 女性向暗擦边：深夜言情 · 霸总契约连载 -->
  <div v-else-if="p.kind === 'ceo_romance'" class="x20-card x20-ceo">
    <div class="x20-head fm1">
      <i class="x20-mark fm1">情</i>
      <span>深夜言情书城 · 热门连载推送</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_ceo_romance')">
      <img :src="AD_IMG.adFlirtM1" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t gold serif">《禁欲总裁的秘密契约》第 418 章</div>
        <div class="x20-s light">他抬手扣住她的手腕抵在落地窗前，嗓音低沉沙哑：“今晚不准走……”</div>
        <div class="x20-cta wine">免费看后续章节</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_ceo_romance')">继续看下一章</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 43. 女性向暗擦边：同城精品私教 · 型男 1v1 体验 -->
  <div v-else-if="p.kind === 'gym_coach'" class="x20-card x20-gym">
    <div class="x20-head fm2">
      <i class="x20-mark fm2">健</i>
      <span>同城精品健身 · 1v1 型男私教</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_gym_coach')">
      <img :src="AD_IMG.adFlirtM2" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t">下班塑形 1v1 私教课 · 首节仅 <b>¥9.9</b></div>
        <div class="x20-s">188cm 国家一级型男教练亲自手把手带练，就近门店任选</div>
        <div class="x20-cta teal">预约免费体测</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">暂不需要</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_gym_coach')">先看教练资料</span>
    </div>
  </div>

  <!-- 44. 女性向暗擦边：深夜语音树洞 · 185 温柔低音炮连麦 -->
  <div v-else-if="p.kind === 'voice_boyfriend'" class="x20-card x20-voice">
    <div class="x20-head fm3">
      <i class="x20-mark fm3">声</i>
      <span>深夜语音树洞 · 低音炮连麦邀请</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_voice_boyfriend')">
      <img :src="AD_IMG.adFlirtM3" alt="" class="x20-thumb sm" />
      <div class="x20-info">
        <div class="x20-t light">185 温柔低音炮「陆沉」申请语音连麦</div>
        <div class="x20-s light">“加班辛苦了吧？戴上耳机，今晚听我慢慢哄你睡……”</div>
        <div class="x20-cta indigo">接通私密语音</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_voice_boyfriend')">戴耳机悄悄听</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">忽略</span>
    </div>
  </div>

  <!-- 45. 霸屏巨型页游海报（720px，点右上角假最小化「−」直接膨胀到 860px！） -->
  <div v-else-if="p.kind === 'mega_game_poster'" class="mg-poster" :class="{ expanded: p.expanded }">
    <div class="mg-bar">
      <i class="x20-mark pr">龙</i>
      <span class="mg-bar-t">贪玩蓝月 · 2026 全屏复古公测大厅 v9.9</span>
      <div class="mg-win-btns">
        <span class="mg-wbtn min" title="最小化" @click.stop="emit('megaExpand', p)">−</span>
        <span class="mg-wbtn" title="最大化" @click.stop="emit('trap', p, 'mega_game_expand')">□</span>
        <span class="mg-wbtn cls" title="关闭" @click.stop="emit('fakeClose', p)">×</span>
      </div>
    </div>
    <div
      class="mg-hero"
      :style="{ backgroundImage: `linear-gradient(180deg, rgba(24,4,2,0.42), rgba(54,6,4,0.86)), url(${AD_IMG.yidaoGoldDragon})` }"
      @click="emit('trap', p, 'popup_yidao_click')"
    >
      <div class="mg-fire" :style="{ backgroundImage: `url(${AD_IMG.yidaoFire})` }"></div>
      <div class="mg-kicker">全服首日狂欢 · 屠龙神装免费送</div>
      <div class="mg-title">一刀 99999 · 沙城霸业今日公测</div>
      <div class="mg-sub">开局满级 VIP15 · 装备无损回收秒提现 · 兄弟齐聚攻沙就等你！</div>
      <div class="mg-tags">
        <span>满级攻速</span><span>超高爆率</span><span>一键挂机</span><span>元宝无限领</span>
      </div>
      <div class="mg-cta">立即进入游戏领满级屠龙套</div>
    </div>
    <div class="mg-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭海报</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'mega_game_expand')">最小化至托盘并领礼包</span>
    </div>
  </div>

  <!-- 46. 84% 全屏 360画报 / 小鸟壁纸屏保突袭 -->
  <div v-else-if="p.kind === 'mega_huabao_takeover'" class="hb-mega">
    <div
      class="hb-canvas"
      :style="{ backgroundImage: `linear-gradient(180deg, rgba(8,14,26,0.22), rgba(8,14,26,0.68)), url(${wpOf(p).img})` }"
      @click="emit('trap', p, 'mega_huabao_takeover')"
    >
      <div class="hb-top">
        <div class="hb-brand">
          <img :src="AD_IMG.adBird" alt="" class="x20-hico" />
          <span>360画报 · 小鸟 4K 动态锁屏精选</span>
        </div>
        <div class="hb-top-acts">
          <span class="hb-fbtn" @click.stop="emit('trap', p, 'mega_huabao_takeover')">换一张</span>
          <span class="hb-fx" @click.stop="emit('fakeClose', p)">×</span>
        </div>
      </div>
      <div class="hb-center">
        <div class="hb-wp-name">{{ wpOf(p).name }} · 4K 超清原画</div>
        <div class="hb-wp-desc">办公闲置自动轮播百万张高清壁纸与锁屏画报，点亮你的 Windows 7 桌面</div>
        <span class="hb-cta">一键设为高清动态桌面</span>
      </div>
      <div class="hb-bottom" :class="{ flip: p.flip }">
        <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">退出画报</span>
        <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'mega_huabao_takeover')">设为锁屏并退出</span>
      </div>
    </div>
  </div>

  <!-- 47. 74% 高仿 Wimdows 7 假蓝屏窗口（注意 Wimdows 拼写和 0x00000360！） -->
  <div v-else-if="p.kind === 'mega_bsod_fake'" class="fbsod-win" @click="emit('trap', p, 'mega_bsod_fake')">
    <div class="fbsod-body">
      <div class="fbsod-en">
        A problem has been detected and Wimdows has been shut down to prevent damage to your computer.<br /><br />
        DRIVER_IRQL_NOT_LESS_OR_EQUAL<br /><br />
        If this is the first time you've seen this Stop error screen, click the Repair button below immediately.
        Otherwise your office documents on C:\ may be permanently lost.<br /><br />
        Technical information:<br />
        *** STOP: 0x00000360 (0xFFFFF88001A2, 0x00000002, 0x3600AD00, 0x00000000)
      </div>
      <div class="fbsod-cn-box">
        <div class="fbsod-cn-h">Wimdows 7 严重崩溃预警：检测到 18 项高危插件正侵蚀系统内核</div>
        <div class="fbsod-cn-p">请立即运行 360 安全急救箱完成内核修复，避免正在编辑的周报与报表全部丢失！</div>
        <span class="fbsod-cta">立即使用 360 一键急救修复</span>
      </div>
    </div>
    <div class="fbsod-foot" :class="{ flip: p.flip }">
      <span class="fbsod-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="fbsod-lnk" @click.stop="emit('fakeCorner', p, 'mega_bsod_fake')">修复并重启</span>
    </div>
  </div>

  <!-- 48. 心理诱饵：假头发丝 / 假屏幕污渍促销卡片 -->
  <div v-else-if="p.kind === 'hair_bait'" class="x20-card hair-card">
    <div class="hair-head">
      <i class="x20-mark hair">惠</i>
      <span>办公数码清仓直降 · 限时特惠</span>
      <span class="x20-fx hair-x" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="hair-body" @click="emit('trap', p, 'hair_bait_click')">
      <img :src="AD_IMG.adPdfDesk" alt="" class="hair-pic" />
      <div class="hair-copy">
        <div class="hair-h">静音机械键盘 + 27 寸护眼屏 · 企业内购直降 ¥300</div>
        <div class="hair-p">专为长时间办公设计，防蓝光不刺眼，下单即享 7 天无理由试用与顺丰包邮。</div>
        <span class="hair-cta">立即领 ¥300 内购券</span>
      </div>
      <!-- 逼真的细黑 SVG 假头发丝 + 屏幕微尘诱饵层 -->
      <svg class="hair-svg" viewBox="0 0 520 220" preserveAspectRatio="none">
        <path
          v-if="(p.hairSeed || 0) === 0"
          d="M 185 24 C 218 58, 266 74, 294 128 C 308 154, 336 176, 372 192"
          fill="none"
          stroke="#19130f"
          stroke-width="0.95"
          stroke-linecap="round"
          opacity="0.88"
        />
        <path
          v-else-if="p.hairSeed === 1"
          d="M 326 18 C 302 64, 262 88, 248 136 C 240 164, 214 188, 178 198"
          fill="none"
          stroke="#1a1410"
          stroke-width="0.9"
          stroke-linecap="round"
          opacity="0.86"
        />
        <path
          v-else
          d="M 148 142 C 194 114, 258 122, 316 88 C 344 72, 378 58, 412 66"
          fill="none"
          stroke="#1b1410"
          stroke-width="0.92"
          stroke-linecap="round"
          opacity="0.88"
        />
        <circle cx="272" cy="96" r="1.2" fill="#2b241f" opacity="0.65" />
        <circle cx="348" cy="144" r="0.9" fill="#2b241f" opacity="0.55" />
      </svg>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'hair_bait_click')">清理污渍并领券</span>
    </div>
  </div>

  <!-- 49. 俄罗斯套娃体验评分窗（关完弹窗后随机蹦出追问） -->
  <div v-else-if="p.kind === 'matryoshka_rate'" class="x20-card rate-card win7">
    <div class="rate-head">
      <AppIcon name="dlg-info" :size="14" />
      <span>广告推荐体验调研</span>
      <span class="x20-fx rate-x" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="rate-body">
      <div class="rate-q">您刚刚关闭了一条桌面推荐，请为本次广告推荐体验打分：</div>
      <div class="rate-btns">
        <button type="button" class="default" @click.stop="emit('trap', p, 'matryoshka_rate_trap')">满意</button>
        <button type="button" @click.stop="emit('trap', p, 'matryoshka_rate_trap')">不满意并反馈</button>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('close', p)">不再询问</span>
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'matryoshka_rate_trap')">提交并领礼</span>
    </div>
  </div>

  <!-- 50. 肌肉猛男暗擦边：8块腹肌冠军私教 · 深夜 1v1 线下带练 -->
  <div v-else-if="p.kind === 'muscle_abs_coach'" class="x20-card x20-muscle-dark">
    <div class="x20-head ms1">
      <i class="x20-mark ms1">肌</i>
      <span>荷尔蒙私教馆 · 8 块腹肌 1v1 线下带练</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-col dark" @click="emit('trap', p, 'popup_muscle_abs')">
      <div class="x20-wp-hero muscle-hero">
        <img :src="AD_IMG.adMuscle1" alt="" class="top-crop" />
        <span class="x20-wp-tag">188cm 健体冠军私教 · 深夜档可约</span>
      </div>
      <div class="x20-wp-row">
        <div>
          <div class="x20-t gold">下班 1v1 专属塑形 · 首节仅 ¥9.9</div>
          <div class="x20-s light">八块腹肌型男私教手把手纠姿拉伸，私密单间免排队预约</div>
        </div>
        <span class="x20-cta bronze">私信预约私教</span>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_muscle_abs')">先领体验券后关闭</span>
    </div>
  </div>

  <!-- 51. 肌肉猛男暗擦边：190 体育生双杠撸铁直播间 -->
  <div v-else-if="p.kind === 'muscle_live_show'" class="x20-card x20-muscle-live">
    <div class="x20-head ms2">
      <i class="x20-mark ms2">播</i>
      <span>热血荷尔蒙直播 · 190 体育生正在双杠挑战</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row dark" @click="emit('trap', p, 'popup_muscle_live')">
      <img :src="AD_IMG.adMuscle2" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t light">LIVE · 190cm 体育生阳光肌肉实拍直播</div>
        <div class="x20-s light">3.2 万观众在线围观，点进房间送免费赞解锁俯卧撑彩蛋…</div>
        <div class="x20-cta crimson">进入高清直播间</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_muscle_live')">隐身进房看 10 秒</span>
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
    </div>
  </div>

  <!-- 52. 肌肉猛男暗擦边：《贴身硬汉保镖》深夜言情热推 -->
  <div v-else-if="p.kind === 'muscle_bodyguard'" class="x20-card x20-muscle-guard">
    <div class="x20-head ms3">
      <i class="x20-mark ms3">燃</i>
      <span>深夜都市言情 · 硬汉保镖独家连载</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row dark" @click="emit('trap', p, 'popup_muscle_guard')">
      <img :src="AD_IMG.adMuscle3" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t gold serif">《贴身硬汉保镖》第 306 章 · 未删减</div>
        <div class="x20-s light">他单手把她护进宽厚怀里，声音哑得发沉：“别乱动，今晚有我在……”</div>
        <div class="x20-cta bronze">免费看未删减后续</div>
      </div>
    </div>
    <div class="x20-foot dark" :class="{ flip: p.flip }">
      <span class="x20-lnk light" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">关闭</span>
      <span class="x20-lnk light" @click.stop="emit('fakeCorner', p, 'popup_muscle_guard')">加入书架后关闭</span>
    </div>
  </div>

  <!-- 53. 肌肉猛男暗擦边：同城健体猛男 · 私房对镜照来访 -->
  <div v-else-if="p.kind === 'muscle_pool_date'" class="x20-card x20-muscle-nearby">
    <div class="x20-head ms4">
      <i class="x20-mark ms4">约</i>
      <span>同城心动热聊 · 附近健体男神来访</span>
      <span class="x20-fx" @click.stop="emit('fakeClose', p)">×</span>
    </div>
    <div class="x20-body-row" @click="emit('trap', p, 'popup_muscle_nearby')">
      <img :src="AD_IMG.adMuscle4" alt="" class="x20-thumb top-crop" />
      <div class="x20-info">
        <div class="x20-t">距你 520 米的「周野」刚发来 3 张健体原图</div>
        <div class="x20-s">“刚练完背，要不要顺路一起喝杯蛋白奶昔？” 点开看高清大图</div>
        <div class="x20-cta steel">查看高清原图</div>
      </div>
    </div>
    <div class="x20-foot" :class="{ flip: p.flip }">
      <span class="x20-lnk" @click.stop="emit('fakeCorner', p, 'popup_muscle_nearby')">隐身查看资料</span>
      <span class="x20-lnk" :class="{ 'delay-hide': p.closeDelay > 0 }" @click.stop="emit('close', p)">忽略</span>
    </div>
  </div>
</template>

<style>
.x20-card {
  width: 500px;
  border-radius: 3px;
  border: 1px solid #4d6278;
  background: #fff;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.48);
  overflow: hidden;
  color: #222;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.x20-sogou,
.x20-weather,
.x20-parcel,
.x20-job {
  width: 432px;
}
.x20-baofeng,
.x20-takeout,
.x20-tcm {
  width: 446px;
}
.x20-duba,
.x20-winact {
  width: 514px;
}
.x20-dark {
  background: #171b24;
  border-color: #3c4860;
}
.x20-promo {
  background: linear-gradient(180deg, #b01012, #740608);
  border: 1px solid #e5b842;
}
.x20-chess {
  background: linear-gradient(180deg, #145c30, #0c381c);
  border: 1px solid #d4ae3c;
}
.x20-fortune {
  background: linear-gradient(180deg, #2d144d, #19092e);
  border: 1px solid #c6983e;
}
.x20-tcm {
  background: #faf4e6;
  border-color: #a88248;
}
.x20-winact {
  background: #f0f0f0;
  border-color: #4a627a;
}
.x20-flirt-dark {
  width: 446px;
  background: linear-gradient(180deg, #241422, #150c16);
  border-color: #8f355c;
}
.x20-flirt-soft {
  width: 436px;
  background: #fff9fb;
  border-color: #d66a8e;
}
.x20-ceo {
  width: 496px;
  background: linear-gradient(180deg, #1b1824, #100e16);
  border-color: #7c5268;
}
.x20-gym {
  width: 496px;
  background: #f7fbfc;
  border-color: #2c7c8e;
}
.x20-voice {
  width: 444px;
  background: linear-gradient(180deg, #141a2b, #0c101c);
  border-color: #4b5d96;
}
.x20-head.fl1 { background: linear-gradient(180deg, #a62a58, #78183c); }
.x20-head.fl2 { background: linear-gradient(180deg, #4a2838, #2e1622); }
.x20-head.fl3 { background: linear-gradient(180deg, #dc4a7a, #b82c5a); }
.x20-head.fm1 { background: linear-gradient(180deg, #62223a, #421224); color: #f6d49c; }
.x20-head.fm2 { background: linear-gradient(180deg, #1b8896, #12626e); }
.x20-head.fm3 { background: linear-gradient(180deg, #324482, #202c5a); }
.x20-t.rose { color: #ff9ebc; }
.x20-cta.rose { background: linear-gradient(180deg, #e64278, #b82254); }
.x20-cta.wine { background: linear-gradient(180deg, #a83254, #7a1c38); }
.x20-cta.teal { background: linear-gradient(180deg, #24a4b4, #147684); }
.x20-cta.indigo { background: linear-gradient(180deg, #5268c8, #344698); }
.top-crop {
  object-position: center 18%;
}
.x20-head {
  height: 27px;
  padding: 0 7px 0 9px;
  display: flex;
  align-items: center;
  gap: 6px;
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.2px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.14);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24);
}
.x20-head.xn { background: linear-gradient(180deg, #2298e6, #1378c4); }
.x20-head.hz { background: linear-gradient(180deg, #2a82e0, #1662bc); }
.x20-head.kt { background: linear-gradient(180deg, #2c96ea, #1a76cc); }
.x20-head.db { background: linear-gradient(180deg, #2260c4, #144296); }
.x20-head.sg { background: linear-gradient(180deg, #ef681e, #d44a0e); }
.x20-head.wps { background: linear-gradient(180deg, #df3c2e, #bd2018); }
.x20-head.hb { background: linear-gradient(180deg, #2fa64e, #1d8236); }
.x20-head.bf { background: linear-gradient(180deg, #6436ba, #461e92); }
.x20-head.xl { background: linear-gradient(180deg, #1f74dc, #1250ae); }
.x20-head.wt { background: linear-gradient(180deg, #386ca6, #244e82); }
.x20-head.pr { background: rgba(0, 0, 0, 0.26); color: #ffe67a; }
.x20-head.ch { background: rgba(0, 0, 0, 0.28); color: #ffe274; }
.x20-head.tcm { background: linear-gradient(180deg, #8e602a, #6e461c); }
.x20-head.ft { background: rgba(0, 0, 0, 0.3); color: #f6cf70; }
.x20-head.pdf { background: linear-gradient(180deg, #c8362a, #a02018); }
.x20-head.car { background: linear-gradient(180deg, #e86c1c, #c84c0c); }
.x20-head.pc { background: linear-gradient(180deg, #3a404c, #242832); color: #f5ce48; }
.x20-head.tk { background: linear-gradient(180deg, #f4be1c, #e29c08); color: #361a00; }
.x20-head.jb { background: linear-gradient(180deg, #1c9880, #127864); }
.x20-head.wa { background: linear-gradient(180deg, #d0e4f8, #a2c4e6); color: #111; }

.x20-png {
  width: 15px;
  height: 15px;
  object-fit: contain;
  flex: none;
}
.x20-hico {
  width: 15px;
  height: 15px;
  border-radius: 2px;
  object-fit: cover;
  border: 1px solid rgba(255, 255, 255, 0.55);
  flex: none;
}
/* 真实 2010s 软件 15x15 扁平微标，取代卡通 emoji */
.x20-mark {
  display: inline-grid;
  place-items: center;
  min-width: 16px;
  height: 16px;
  padding: 0 2px;
  border-radius: 2px;
  font-style: normal;
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
  background: rgba(255, 255, 255, 0.22);
  border: 1px solid rgba(255, 255, 255, 0.4);
  color: #fff;
  flex: none;
}
.x20-mark.pdf { font-size: 8.5px; letter-spacing: -0.3px; }
.x20-mark.tk { background: rgba(54, 26, 0, 0.14); border-color: rgba(54, 26, 0, 0.28); color: #361a00; }
.x20-mark.pc { background: #f5ce48; border-color: #d9a816; color: #222; }
.x20-mark.pr,
.x20-mark.ch,
.x20-mark.ft { background: rgba(255, 224, 110, 0.2); border-color: rgba(255, 224, 110, 0.5); color: #ffe67a; }

.x20-fx {
  margin-left: auto;
  width: 19px;
  height: 17px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.16);
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
  font-weight: 400;
  line-height: 1;
  cursor: pointer;
}
.x20-fx:hover {
  background: #cf2a1e;
  color: #fff;
}
.x20-fx.wa-x {
  width: 28px;
  height: 17px;
  background: linear-gradient(180deg, #e89486, #cd4430);
  color: #fff;
}

.x20-body-col {
  padding: 13px 15px 14px;
  cursor: pointer;
}
.x20-body-row {
  padding: 14px 15px;
  display: flex;
  gap: 14px;
  align-items: center;
  cursor: pointer;
}
.x20-body-row.wa {
  background: #fff;
  padding: 18px 16px;
}
.x20-wp-hero {
  position: relative;
  height: 152px;
  border-radius: 2px;
  overflow: hidden;
  border: 1px solid rgba(0, 0, 0, 0.18);
  margin-bottom: 10px;
}
.x20-wp-hero img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.x20-wp-tag {
  position: absolute;
  left: 6px;
  bottom: 6px;
  padding: 2px 6px;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.68);
  color: #f4f8ff;
  font-size: 11px;
}
.x20-dual-pics {
  display: flex;
  gap: 8px;
  height: 130px;
  margin-bottom: 10px;
}
.x20-dual-pics img {
  flex: 1;
  width: 50%;
  height: 100%;
  object-fit: cover;
  border-radius: 2px;
}
.x20-wp-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.x20-thumb {
  width: 138px;
  height: 108px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid rgba(0, 0, 0, 0.18);
  flex: none;
}
.x20-thumb.sm {
  width: 112px;
  height: 86px;
}
.x20-sec-box {
  position: relative;
  width: 124px;
  height: 98px;
  border-radius: 2px;
  overflow: hidden;
  border: 1px solid #c6241a;
  flex: none;
}
.x20-sec-box img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.x20-sec-box b {
  position: absolute;
  inset: 0;
  background: rgba(164, 14, 10, 0.58);
  color: #fff07a;
  font-size: 16px;
  font-weight: 700;
  display: grid;
  place-items: center;
}
.x20-xl-badge {
  width: 104px;
  height: 92px;
  border-radius: 3px;
  background: linear-gradient(180deg, #1c72dc, #0e42a2);
  border: 1px solid #0c3582;
  color: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: none;
}
.x20-xl-badge b {
  font-size: 19px;
  font-weight: 700;
  color: #ffe266;
}
.x20-xl-badge span {
  font-size: 11px;
}
.x20-info {
  flex: 1;
  min-width: 0;
}
.x20-t {
  font-size: 14.5px;
  font-weight: 700;
  color: #182432;
  line-height: 21px;
  margin-bottom: 5px;
}
.x20-t.display {
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 16px;
  letter-spacing: 0.3px;
}
.x20-t.serif {
  font-family: 'KaiTi', 'STKaiti', 'SimSun', serif;
  font-size: 17px;
  font-weight: 700;
}
.x20-t.red { color: #c41c14; }
.x20-t.brown { color: #64360c; }
.x20-t.light { color: #eef3fc; }
.x20-t.gold { color: #ffe470; }
.x20-s {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  color: #525e6a;
  line-height: 17px;
}
.x20-s.light { color: #d0dae6; }
.x20-sg-list {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #4c5662;
  line-height: 17px;
}
.x20-cta {
  display: inline-block;
  margin-top: 9px;
  padding: 6px 16px;
  border-radius: 2px;
  border: 1px solid rgba(0, 0, 0, 0.2);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.3);
  color: #fff;
  font-size: 12.5px;
  font-weight: 700;
  white-space: nowrap;
}
.x20-cta.cyan { background: linear-gradient(180deg, #28b2ea, #127cc4); }
.x20-cta.blue { background: linear-gradient(180deg, #3690f0, #1660c4); }
.x20-cta.sky { background: linear-gradient(180deg, #3cb0f0, #1c7ed0); }
.x20-cta.navy { background: linear-gradient(180deg, #2a72dc, #144aa2); }
.x20-cta.crimson { background: linear-gradient(180deg, #e84634, #bc1c16); }
.x20-cta.green { background: linear-gradient(180deg, #42c65c, #209038); }
.x20-cta.purple { background: linear-gradient(180deg, #7e42dc, #521eae); }
.x20-cta.orange { background: linear-gradient(180deg, #f48024, #d64e0a); }
.x20-cta.yellow { background: linear-gradient(180deg, #f8d232, #e69608); color: #361800; }
.x20-cta.gold { background: linear-gradient(180deg, #fae062, #e28e0e); color: #401000; }

.x20-foot {
  padding: 4px 10px;
  background: #f2f4f7;
  border-top: 1px solid #dfe5ec;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.x20-foot.dark,
.x20-foot.promo,
.x20-foot.chess,
.x20-foot.fortune {
  background: rgba(0, 0, 0, 0.28);
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}
.x20-foot.tcm {
  background: #efe4ce;
  border-top-color: #d8c49e;
}
.x20-foot.wa {
  padding: 7px 12px;
  background: #f0f0f0;
  border-top: 1px solid #d4d4d4;
}
.x20-foot.flip {
  flex-direction: row-reverse;
}
.x20-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #84909c;
  cursor: pointer;
  white-space: nowrap;
}
.x20-lnk:hover {
  color: #222;
  text-decoration: underline;
}
.x20-lnk.light {
  color: rgba(232, 238, 248, 0.56);
}
.x20-lnk.light:hover {
  color: #fff;
}

/* ===== 45. 霸屏巨型页游海报 ===== */
.mg-poster {
  width: 720px;
  border: 3px solid #f8cc38;
  border-radius: 3px;
  background: #2b0403;
  box-shadow:
    0 0 36px rgba(255, 96, 20, 0.65),
    0 16px 48px rgba(0, 0, 0, 0.78);
  overflow: hidden;
  color: #fff;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
  transition: width 0.22s ease;
}
.mg-poster.expanded {
  width: 840px;
}
.mg-bar {
  height: 30px;
  padding: 0 6px 0 10px;
  display: flex;
  align-items: center;
  gap: 7px;
  background: linear-gradient(180deg, #6e0e08, #440504);
  border-bottom: 1px solid rgba(255, 214, 72, 0.45);
  font-size: 12px;
  font-weight: 700;
  color: #ffe680;
}
.mg-bar-t {
  flex: 1;
}
.mg-win-btns {
  display: flex;
  gap: 3px;
}
.mg-wbtn {
  width: 26px;
  height: 19px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  background: rgba(255, 255, 255, 0.14);
  color: #fff;
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
  cursor: pointer;
}
.mg-wbtn:hover {
  background: rgba(255, 255, 255, 0.28);
}
.mg-wbtn.cls {
  background: linear-gradient(180deg, #e04632, #b81c10);
  border-color: #f8a496;
}
.mg-hero {
  position: relative;
  padding: 46px 32px 44px;
  text-align: center;
  background-size: cover;
  background-position: center;
  cursor: pointer;
  overflow: hidden;
}
.mg-poster.expanded .mg-hero {
  padding: 72px 40px 66px;
}
.mg-fire {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 92px;
  background-size: cover;
  background-position: center bottom;
  opacity: 0.5;
  mix-blend-mode: screen;
  pointer-events: none;
}
.mg-hero > :not(.mg-fire) {
  position: relative;
  z-index: 1;
}
.mg-kicker {
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 3px;
  color: #ffe878;
  text-shadow: 0 2px 6px #000;
}
.mg-title {
  margin: 12px 0 10px;
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: 34px;
  font-weight: 900;
  color: #fff48a;
  text-shadow:
    0 3px 0 #7c1400,
    0 0 20px rgba(255, 180, 20, 0.95);
}
.mg-poster.expanded .mg-title {
  font-size: 40px;
}
.mg-sub {
  font-size: 14px;
  color: #ffd8c2;
  margin-bottom: 18px;
}
.mg-tags {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-bottom: 24px;
}
.mg-tags span {
  padding: 3px 12px;
  border: 1px solid rgba(255, 224, 108, 0.58);
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.42);
  color: #ffe88a;
  font-size: 12px;
  font-weight: 700;
}
.mg-cta {
  display: inline-block;
  padding: 12px 48px;
  border-radius: 3px;
  border: 2px solid #fff2a6;
  background: linear-gradient(180deg, #ffe248, #f28200 55%, #cf3800);
  color: #3a0600;
  font-size: 17px;
  font-weight: 900;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.58);
}
.mg-foot {
  padding: 6px 14px;
  background: #1c0302;
  border-top: 1px solid rgba(255, 214, 72, 0.25);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.mg-foot.flip {
  flex-direction: row-reverse;
}

/* ===== 46. 84% 全屏 360画报 / 小鸟壁纸屏保突袭 ===== */
.hb-mega {
  width: 88%;
  height: 84%;
  max-width: 960px;
  max-height: 540px;
  border: 2px solid rgba(255, 255, 255, 0.36);
  border-radius: 3px;
  box-shadow: 0 22px 64px rgba(0, 0, 0, 0.85);
  overflow: hidden;
  display: flex;
}
.hb-canvas {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background-size: cover;
  background-position: center;
  cursor: pointer;
  color: #fff;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.hb-top {
  padding: 10px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.66), rgba(0, 0, 0, 0));
}
.hb-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 700;
  text-shadow: 0 1px 4px #000;
}
.hb-top-acts {
  display: flex;
  align-items: center;
  gap: 8px;
}
.hb-fbtn {
  padding: 4px 12px;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.45);
  font-size: 12px;
  cursor: pointer;
}
.hb-fx {
  width: 28px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  background: #d02b1c;
  border: 1px solid rgba(255, 255, 255, 0.5);
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 15px;
  cursor: pointer;
}
.hb-center {
  padding: 20px 36px;
  text-align: center;
}
.hb-wp-name {
  font-size: 28px;
  font-weight: 700;
  text-shadow: 0 2px 14px rgba(0, 0, 0, 0.85);
}
.hb-wp-desc {
  margin: 10px 0 20px;
  font-size: 14px;
  color: #e6eefc;
  text-shadow: 0 1px 6px rgba(0, 0, 0, 0.85);
}
.hb-cta {
  display: inline-block;
  padding: 10px 32px;
  border-radius: 3px;
  background: linear-gradient(180deg, #32b4f2, #1278c8);
  border: 1px solid rgba(255, 255, 255, 0.65);
  font-size: 14.5px;
  font-weight: 700;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.5);
}
.hb-bottom {
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.64);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.hb-bottom.flip {
  flex-direction: row-reverse;
}

/* ===== 47. 74% 高仿 Wimdows 7 假蓝屏窗口 ===== */
.fbsod-win {
  width: 760px;
  border: 2px solid #8aa4e8;
  border-radius: 2px;
  background: #0000aa;
  color: #e8eeff;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.82);
  overflow: hidden;
  cursor: pointer;
}
.fbsod-body {
  padding: 20px 26px 18px;
}
.fbsod-en {
  font-family: Consolas, 'Lucida Console', 'Courier New', monospace;
  font-size: 12px;
  line-height: 18px;
  color: #e4ecff;
  margin-bottom: 16px;
}
.fbsod-cn-box {
  padding: 16px 20px;
  border: 1px solid rgba(255, 255, 255, 0.42);
  background: rgba(0, 0, 64, 0.52);
  text-align: center;
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
}
.fbsod-cn-h {
  font-size: 16px;
  font-weight: 700;
  color: #ffe866;
  margin-bottom: 6px;
}
.fbsod-cn-p {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12.5px;
  color: #dce6ff;
  margin-bottom: 14px;
}
.fbsod-cta {
  display: inline-block;
  padding: 10px 30px;
  border-radius: 3px;
  border: 1px solid #9cf2a8;
  background: linear-gradient(180deg, #42cc58, #1a882e);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45);
}
.fbsod-foot {
  padding: 6px 16px;
  background: #000084;
  border-top: 1px solid rgba(255, 255, 255, 0.16);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.fbsod-foot.flip {
  flex-direction: row-reverse;
}
.fbsod-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #6a82d8;
  cursor: pointer;
  transition: opacity 0.35s ease;
}
.fbsod-lnk:hover {
  color: #fff;
  text-decoration: underline;
}

/* ===== 48. 假头发丝 / 假污渍心理诱饵广告 ===== */
.hair-card {
  width: 520px;
  background: #ffffff;
  border-color: #9aa8b8;
}
.hair-head {
  height: 28px;
  padding: 0 8px 0 10px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(180deg, #f8fafc, #e6ecf2);
  border-bottom: 1px solid #d0dae4;
  color: #243242;
  font-size: 12px;
  font-weight: 700;
}
.x20-mark.hair {
  background: #e04628;
  border-color: #c23018;
  color: #fff;
}
.hair-x {
  background: rgba(0, 0, 0, 0.08);
  color: #556;
}
.hair-body {
  position: relative;
  padding: 20px 18px 22px;
  display: flex;
  gap: 16px;
  align-items: center;
  background: #ffffff;
  cursor: pointer;
  overflow: hidden;
}
.hair-pic {
  width: 152px;
  height: 118px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid #e2e8ef;
  flex: none;
}
.hair-copy {
  flex: 1;
  min-width: 0;
}
.hair-h {
  font-size: 15px;
  font-weight: 700;
  color: #182230;
  line-height: 22px;
  margin-bottom: 6px;
}
.hair-p {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  color: #556270;
  line-height: 18px;
  margin-bottom: 12px;
}
.hair-cta {
  display: inline-block;
  padding: 7px 18px;
  border-radius: 2px;
  background: linear-gradient(180deg, #f05428, #ce3412);
  color: #fff;
  font-size: 12.5px;
  font-weight: 700;
}
.hair-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  filter: drop-shadow(0 1px 0.6px rgba(0, 0, 0, 0.24));
}

/* ===== 49. 俄罗斯套娃体验评分窗 ===== */
.rate-card {
  width: 410px;
  border-color: #6b8098;
  background: #f5f7fa;
}
.rate-head {
  height: 27px;
  padding: 0 8px 0 10px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(180deg, #edf4fc, #d4e4f4);
  border-bottom: 1px solid #bacce0;
  color: #1c3656;
  font-size: 12px;
  font-weight: 700;
}
.rate-x {
  background: rgba(0, 0, 0, 0.08);
  color: #334;
}
.rate-body {
  padding: 16px 18px 14px;
  background: #fff;
}
.rate-q {
  font-size: 13px;
  color: #1e2a38;
  line-height: 20px;
  margin-bottom: 14px;
}
.rate-btns {
  display: flex;
  justify-content: center;
  gap: 14px;
}
.rate-btns button {
  min-width: 108px;
}

/* ===== 50~53. 肌肉猛男暗擦边系列 ===== */
.x20-muscle-dark {
  width: 504px;
  background: linear-gradient(180deg, #1b1714, #0f0d0b);
  border-color: #8c6438;
}
.x20-muscle-live {
  width: 452px;
  background: linear-gradient(180deg, #1a1e28, #10131a);
  border-color: #b43828;
}
.x20-muscle-guard {
  width: 500px;
  background: linear-gradient(180deg, #211915, #120d0a);
  border-color: #9e6c36;
}
.x20-muscle-nearby {
  width: 452px;
  background: #f6f8fb;
  border-color: #3d628a;
}
.x20-head.ms1 { background: linear-gradient(180deg, #704a22, #4a2e12); color: #ffe49c; }
.x20-head.ms2 { background: linear-gradient(180deg, #ba2c20, #8a1a12); }
.x20-head.ms3 { background: linear-gradient(180deg, #5c361a, #3a200e); color: #f6d49c; }
.x20-head.ms4 { background: linear-gradient(180deg, #2c5b8c, #1c3f66); }
.x20-mark.ms1,
.x20-mark.ms3 { background: rgba(255, 224, 130, 0.2); border-color: rgba(255, 224, 130, 0.5); color: #ffe49c; }
.x20-cta.bronze { background: linear-gradient(180deg, #d88a2e, #a45c12); color: #fff; }
.x20-cta.steel { background: linear-gradient(180deg, #3274b8, #1c508a); color: #fff; }
.muscle-hero {
  height: 172px;
}
.muscle-hero img {
  object-position: center 32%;
}
</style>
