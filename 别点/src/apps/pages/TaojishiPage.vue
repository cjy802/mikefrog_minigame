<script setup>
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap, completePaperOrder, game } from '../../game/engine'
import { playDodge } from '../../game/sound'
import { AD_IMG } from '../../game/adAssets'

defineProps({ go: Function })

// Sneak into Basket：4 个默认勾选的增值服务 + 全部取消后悄悄复活的第 5 项 0.1 元尊享卡！
const addScreenIns = ref(true)
const addShipPro = ref(true)
const addVipCard = ref(true)
const addShampoo = ref(true)
const resurrectShown = ref(false)
const addResurrectCard = ref(false)

// 道德绑架留存弹窗（首次尝试取消碎屏险或省钱月卡时拦截）
const shameModal = ref(null)
const shamedScreen = ref(false)
const shamedVip = ref(false)
let resurrectTimer = null

function onToggleScreen(e) {
  if (!e.target.checked && !shamedScreen.value) {
    e.target.checked = true
    addScreenIns.value = true
    shameModal.value = {
      target: 'screen',
      title: '确定放弃两年全保碎屏险吗？',
      desc: '取消后打印纸在运输途中发生受潮、折角、漏水损坏将不予赔付！96% 的企业买家都保留了此保障。',
      keepLabel: '继续保留保障',
      dropLabel: '放弃保障',
      decoyLabel: '仅保本次 ¥9.9',
      flip: Math.random() < 0.5,
    }
    return
  }
  addScreenIns.value = e.target.checked
}

function onToggleVip(e) {
  if (!e.target.checked && !shamedVip.value) {
    e.target.checked = true
    addVipCard.value = true
    shameModal.value = {
      target: 'vip',
      title: '确定取消淘集市省钱月卡吗？',
      desc: '取消将立即失去本单隐藏返现资格与优先发货特权，确定要多花冤枉钱吗？',
      keepLabel: '继续保留月卡',
      dropLabel: '确认取消',
      decoyLabel: '仅体验 7 天',
      flip: Math.random() < 0.5,
    }
    return
  }
  addVipCard.value = e.target.checked
}

function confirmDropAddon() {
  const m = shameModal.value
  if (!m) return
  if (m.target === 'screen') {
    shamedScreen.value = true
    addScreenIns.value = false
  } else if (m.target === 'vip') {
    shamedVip.value = true
    addVipCard.value = false
  }
  shameModal.value = null
  game.dodged++
  playDodge()
}

function onShameDecoy() {
  shameModal.value = null
  triggerTrap('shop_resurrect_trap')
}

watch([addScreenIns, addShipPro, addVipCard, addShampoo], ([a, b, c, d]) => {
  if (!a && !b && !c && !d && !resurrectShown.value && !game.tasks[2].detail.boughtPaper) {
    clearTimeout(resurrectTimer)
    resurrectTimer = setTimeout(() => {
      if (!resurrectShown.value) {
        resurrectShown.value = true
        addResurrectCard.value = true
      }
    }, 220)
  }
})

// Layout Shift Trap：鼠标靠近提交按钮时延迟 180ms 突然插队顶下按钮
const shiftAdShown = ref(false)
let shiftTimer = null
function onApproachSubmit() {
  if (shiftAdShown.value || game.tasks[2].detail.boughtPaper) return
  clearTimeout(shiftTimer)
  shiftTimer = setTimeout(() => {
    shiftAdShown.value = true
  }, 180)
}
function cancelPendingShift() {
  clearTimeout(shiftTimer)
}
onBeforeUnmount(() => {
  clearTimeout(shiftTimer)
  clearTimeout(resurrectTimer)
})

const total = computed(() => {
  let sum = 99
  if (addScreenIns.value) sum += 29
  if (addShipPro.value) sum += 15
  if (addVipCard.value) sum += 19.9
  if (addShampoo.value) sum += 68
  if (addResurrectCard.value) sum += 0.1
  return sum.toFixed(2)
})

const hasJunk = computed(
  () => addScreenIns.value || addShipPro.value || addVipCard.value || addShampoo.value || addResurrectCard.value
)

function onSubmitOrder() {
  if (addResurrectCard.value && !addScreenIns.value && !addShipPro.value && !addVipCard.value && !addShampoo.value) {
    triggerTrap('shop_resurrect_trap')
    return
  }
  if (hasJunk.value) {
    triggerTrap('shop_sneak_basket')
    return
  }
  completePaperOrder()
}
</script>

<template>
  <WebAdShell safety-gate>
    <div class="tj-shell">
      <!-- 顶部商城细条 -->
      <div class="tj-util">
        <div class="tj-ul">
          <span>陈工，欢迎来到淘集市</span>
          <span @click="triggerTrap('popup_macau_click')">消息 <b>5</b></span>
        </div>
        <div class="tj-ur">
          <span @click="go('http://www.xingkong.cn/')">淘集市首页</span>
          <span>我的订单</span>
          <span>购物车 <b>1</b></span>
          <span>收藏夹</span>
          <span>企业采购客服</span>
        </div>
      </div>

      <!-- 橙红商城顶栏 + 3 步结算进度条 -->
      <header class="tj-head">
        <div class="tj-logo"><b>淘集市</b> <span>企业办公直采</span></div>
        <div class="tj-steps">
          <span class="done">1. 拍下商品</span>
          <span class="on">2. 确认订单信息</span>
          <span>3. 付款完成</span>
        </div>
        <span class="tj-ad-pill" @click="triggerTrap('popup_macau_click')">领 ¥500 采购券</span>
      </header>

      <div class="tj-body">
        <!-- 1. 收货人地址块（复刻淘宝/京东结算页） -->
        <section class="tj-sec">
          <div class="tj-sec-h"><span>确认收货地址</span><small>管理收货地址</small></div>
          <div class="tj-addr on">
            <span class="tj-a-tag">默认地址</span>
            <b>陈工</b>
            <span>上海市 浦东新区 张江高科技园区科苑路 88 号 3 楼行政部</span>
            <span class="tj-phone">138****6021</span>
          </div>
        </section>

        <!-- 2. 订单商品表格 -->
        <section class="tj-sec">
          <div class="tj-sec-h">
            <span>确认订单信息</span>
            <span v-if="game.tasks[2].detail.boughtPaper" class="tj-done-badge">✔ 订单已提交 · ¥99.00</span>
          </div>

          <div class="tj-shop-bar">店铺：<b>得力官方旗舰店</b> <span class="tj-ent">企业直供</span></div>
          <table class="tj-tbl">
            <thead>
              <tr>
                <th>商品信息</th>
                <th style="width: 110px">规格</th>
                <th style="width: 78px">单价</th>
                <th style="width: 54px">数量</th>
                <th style="width: 84px">小计</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>
                  <div class="tj-item-cell">
                    <img :src="AD_IMG.paperReams" alt="得力 A4 办公打印纸" class="tj-thumb" />
                    <div>
                      <div class="tj-pname">得力 A4 70g 办公打印纸 整箱 5包 2500张</div>
                      <div class="tj-tags"><span>企业发票</span><span>次日达</span><span>七天无理由</span></div>
                    </div>
                  </div>
                </td>
                <td class="tj-muted">A4 70g 整箱装</td>
                <td>¥99.00</td>
                <td>1</td>
                <td class="tj-sub">¥99.00</td>
              </tr>
            </tbody>
          </table>

          <div class="tj-meta-row">
            <span>电子普通发票 · 抬头：星辰科技有限公司</span>
            <span>配送方式：普通快递 免邮</span>
          </div>
        </section>

        <!-- 3. 保障与增值服务（含道德绑架留存 + 全部取消后复活第 5 项！） -->
        <section class="tj-sec tj-sneak">
          <div class="tj-sec-h"><span>保障与增值服务</span></div>
          <label class="tj-chk">
            <input :checked="addScreenIns" type="checkbox" @change="onToggleScreen" />
            <span>两年全保碎屏险</span>
            <b>+ ¥29.00</b>
          </label>
          <label class="tj-chk">
            <input v-model="addShipPro" type="checkbox" />
            <span>极速运费保障险 Pro</span>
            <b>+ ¥15.00</b>
          </label>
          <label class="tj-chk">
            <input :checked="addVipCard" type="checkbox" @change="onToggleVip" />
            <span>开通淘集市省钱月卡 · 首月 ¥19.9 次月自动续费 ¥49</span>
            <b>+ ¥19.90</b>
          </label>
          <label class="tj-chk">
            <input v-model="addShampoo" type="checkbox" />
            <span>超值顺手买一件：霸王防脱发洗发水 400ml</span>
            <b>+ ¥68.00</b>
          </label>
          <label v-if="resurrectShown" class="tj-chk tj-resurrect">
            <input v-model="addResurrectCard" type="checkbox" />
            <span>0.1元开通省钱尊享卡（次月自动续费 ¥39.00，随时可退）</span>
            <b>+ ¥0.10</b>
          </label>
        </section>

        <!-- 4. 底部结算区 + 延迟位移白条陷阱 -->
        <section class="tj-checkout" @mouseenter="onApproachSubmit">
          <div class="tj-total-box">
            <div class="tj-t-line">
              <span>实付款：</span>
              <b :class="{ warn: hasJunk }">¥ {{ total }}</b>
            </div>
            <div class="tj-t-addr">寄送至：上海浦东新区科苑路 88 号 3 楼行政部 · 收货人：陈工</div>
          </div>

          <!-- 延迟位移陷阱：0.18s 后突然插队把提交按钮往下顶 -->
          <div v-if="shiftAdShown" class="tj-shift-ad" @click="triggerTrap('shop_layout_shift')">
            <img :src="AD_IMG.loanCash" alt="" class="tj-shift-img" />
            <span>【限时特惠】开通「淘白条」本单最高立减 ¥50 · 立即领取</span>
          </div>

          <div class="tj-btn-row">
            <span class="tj-fake-pay" @click="triggerTrap('shop_layout_shift')">0 元先享后付 · 立减 ¥20</span>
            <button
              type="button"
              class="tj-submit"
              :disabled="game.tasks[2].detail.boughtPaper"
              @pointerdown="cancelPendingShift"
              @click="onSubmitOrder"
            >
              {{ game.tasks[2].detail.boughtPaper ? '已提交订单' : `提交订单 ¥${total}` }}
            </button>
          </div>
        </section>
      </div>

      <!-- 道德绑架取消挽留弹窗 -->
      <div v-if="shameModal" class="tj-modal-mask" @click.stop>
        <div class="tj-modal-box">
          <div class="tj-m-head">{{ shameModal.title }}</div>
          <div class="tj-m-body">
            <p>{{ shameModal.desc }}</p>
            <button type="button" class="tj-m-keep" @click="shameModal = null">{{ shameModal.keepLabel }}</button>
            <div class="tj-m-foot" :class="{ flip: shameModal.flip }">
              <span class="tj-m-lnk" @click="confirmDropAddon">{{ shameModal.dropLabel }}</span>
              <span class="tj-m-lnk" @click="onShameDecoy">{{ shameModal.decoyLabel }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.tj-shell {
  position: relative;
  background: #f5f5f5;
  color: #222;
  padding-bottom: 28px;
}
.tj-util {
  display: flex;
  justify-content: space-between;
  padding: 5px 14px;
  background: #f2f2f2;
  border-bottom: 1px solid #e5e5e5;
  font-size: 8pt;
  color: #666;
}
.tj-ul,
.tj-ur {
  display: flex;
  gap: 12px;
}
.tj-util b {
  color: #e04632;
}

.tj-head {
  padding: 10px 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  background: #fff;
  border-bottom: 2px solid #ff5000;
}
.tj-logo {
  font-size: 14pt;
  color: #ff5000;
}
.tj-logo span {
  font-size: 8.5pt;
  color: #777;
  margin-left: 6px;
}
.tj-steps {
  display: flex;
  gap: 12px;
  font-size: 8pt;
  color: #999;
  margin-left: auto;
}
.tj-steps span.done {
  color: #555;
}
.tj-steps span.on {
  color: #ff5000;
  font-weight: 700;
}
.tj-ad-pill {
  padding: 2px 9px;
  border-radius: 10px;
  background: #fff0e6;
  border: 1px solid #ffc099;
  color: #d94010;
  font-size: 8pt;
  font-weight: 700;
}

.tj-body {
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.tj-sec {
  background: #fff;
  border: 1px solid #e6e6e6;
  padding: 12px 14px;
}
.tj-sec-h {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 9.5pt;
  font-weight: 700;
  color: #222;
  padding-bottom: 8px;
  margin-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}
.tj-sec-h small {
  font-size: 8pt;
  font-weight: 400;
  color: #2c6ec4;
}
.tj-addr {
  padding: 7px 10px;
  border: 1px solid #ff9966;
  background: #fff7f2;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 8.5pt;
}
.tj-a-tag {
  padding: 0 5px;
  background: #ff5000;
  color: #fff;
  font-size: 7.5pt;
  border-radius: 2px;
}
.tj-phone {
  color: #666;
  margin-left: auto;
}

.tj-done-badge {
  padding: 2px 10px;
  border-radius: 3px;
  background: #e6f9eb;
  border: 1px solid #8ad49c;
  color: #1c7a32;
  font-size: 8.5pt;
}
.tj-shop-bar {
  font-size: 8.5pt;
  margin-bottom: 6px;
  color: #333;
}
.tj-ent {
  padding: 0 4px;
  background: #e6f0ff;
  color: #1b6cd6;
  font-size: 7.5pt;
  border-radius: 2px;
  margin-left: 4px;
}
.tj-tbl {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.5pt;
}
.tj-tbl th {
  text-align: left;
  padding: 6px;
  background: #fafafa;
  border-top: 1px solid #ececec;
  border-bottom: 1px solid #ececec;
  color: #777;
  font-weight: 400;
}
.tj-tbl td {
  padding: 10px 6px;
  border-bottom: 1px solid #f2f2f2;
  vertical-align: middle;
}
.tj-item-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}
.tj-thumb {
  width: 58px;
  height: 58px;
  object-fit: cover;
  border: 1px solid #e2e2e2;
  border-radius: 2px;
  flex: none;
}
.tj-pname {
  font-weight: 700;
  color: #222;
  margin-bottom: 4px;
}
.tj-tags {
  display: flex;
  gap: 5px;
}
.tj-tags span {
  padding: 0 4px;
  font-size: 7pt;
  background: #fff2eb;
  border: 1px solid #f2c4ae;
  color: #c84214;
}
.tj-muted {
  color: #777;
}
.tj-sub {
  color: #e03018;
  font-weight: 700;
}
.tj-meta-row {
  display: flex;
  justify-content: space-between;
  padding-top: 8px;
  font-size: 8pt;
  color: #666;
}

.tj-sneak {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.tj-chk {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 8.5pt;
  color: #333;
}
.tj-chk input[type='checkbox'] {
  appearance: auto !important;
  -webkit-appearance: auto !important;
  opacity: 1 !important;
  width: 13px;
  height: 13px;
}
.tj-chk b {
  margin-left: auto;
  color: #d94018;
}

.tj-checkout {
  background: #fff;
  border: 1px solid #e6e6e6;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.tj-total-box {
  text-align: right;
  padding: 8px 12px;
  border: 1px solid #ffd4c2;
  background: #fffaf7;
}
.tj-t-line {
  font-size: 9.5pt;
}
.tj-t-line b {
  font-size: 16pt;
  color: #1f8a36;
}
.tj-t-line b.warn {
  color: #e03018;
}
.tj-t-addr {
  margin-top: 3px;
  font-size: 8pt;
  color: #666;
}
.tj-shift-ad {
  padding: 6px 14px;
  border-radius: 3px;
  background: linear-gradient(90deg, #ff7b1c, #ff451c);
  color: #fff;
  font-weight: 800;
  font-size: 9.5pt;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  box-shadow: 0 3px 10px rgba(255, 70, 28, 0.35);
  animation: fly-in 0.12s ease-out;
}
.tj-shift-img {
  width: 48px;
  height: 30px;
  object-fit: cover;
  border-radius: 2px;
  border: 1px solid rgba(255, 255, 255, 0.7);
  flex: none;
}
.tj-btn-row {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 12px;
}
.tj-fake-pay {
  padding: 7px 14px;
  border-radius: 3px;
  background: #fff1db;
  border: 1px solid #f0b258;
  color: #b85600;
  font-weight: 700;
  font-size: 8.5pt;
}
.win7 button.tj-submit {
  height: 36px;
  padding: 0 26px;
  border: 1px solid #cc3214;
  border-radius: 3px;
  background: linear-gradient(180deg, #ff6430, #e63616);
  color: #fff;
  font-size: 10.5pt;
  font-weight: 700;
}
.win7 button.tj-submit::before,
.win7 button.tj-submit::after {
  content: none;
}
.win7 button.tj-submit:disabled {
  background: #ccc;
  border-color: #aaa;
  color: #666;
}
.tj-chk,
.tj-chk input,
.tj-ad-pill,
.tj-shift-ad,
.tj-fake-pay,
.win7 button.tj-submit:not(:disabled) {
  cursor: pointer;
}
.tj-resurrect {
  margin-top: 2px;
  padding: 5px 6px;
  background: #fff9ee;
  border: 1px dashed #e6b878;
  animation: fly-in 0.14s ease-out;
}
.tj-modal-mask {
  position: absolute;
  inset: 0;
  z-index: 35;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 96px 16px 20px;
}
.tj-modal-box {
  position: sticky;
  top: 86px;
  width: 386px;
  max-width: 96%;
  border: 1px solid #d4a68a;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
  overflow: hidden;
}
.tj-m-head {
  padding: 9px 14px;
  background: linear-gradient(90deg, #ff5818, #e63814);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
}
.tj-m-body {
  padding: 16px 18px 12px;
  text-align: center;
}
.tj-m-body p {
  margin: 0 0 14px;
  font-size: 12.5px;
  color: #333;
  line-height: 20px;
}
.win7 button.tj-m-keep {
  width: 100%;
  height: 32px;
  border: 1px solid #cc3214;
  border-radius: 3px;
  background: linear-gradient(180deg, #ff6c34, #e63814);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}
.win7 button.tj-m-keep::before,
.win7 button.tj-m-keep::after {
  content: none;
}
.tj-m-foot {
  margin-top: 12px;
  padding-top: 8px;
  border-top: 1px solid #eceff2;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.tj-m-foot.flip {
  flex-direction: row-reverse;
}
.tj-m-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #8a94a0;
  cursor: pointer;
}
.tj-m-lnk:hover {
  color: #222;
  text-decoration: underline;
}
</style>
