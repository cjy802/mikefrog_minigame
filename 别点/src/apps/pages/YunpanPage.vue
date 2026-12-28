<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'
import AppIcon from '../../components/AppIcon.vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap, completeReportDownload, completeReportOpened, game } from '../../game/engine'
import { playDodge } from '../../game/sound'

defineProps({ go: Function })

const modalStep = ref(0) // 0: 无 | 1: SVIP 诱导 | 2: 左右按钮互换 | 3: 真实报表预览
const downloading = ref(false)
const dlPct = ref(0)
const stalled99 = ref(false)
const reportBlurred = ref(false)
const blurUnlocked = ref(game.tasks[1].detail.opened)
const blurFlip = Math.random() < 0.5
const sideCat = ref('all')
const inlineTip = ref('')
let tipTimer = null
let dlTimer = null
let stallTimer = null
let blurTimer = null
function setTip(msg) {
  clearTimeout(tipTimer)
  inlineTip.value = msg
  tipTimer = setTimeout(() => (inlineTip.value = ''), 3000)
}
onBeforeUnmount(() => {
  clearTimeout(tipTimer)
  clearInterval(dlTimer)
  clearTimeout(stallTimer)
  clearTimeout(blurTimer)
})

const SIDE_NAV = [
  { id: 'all', label: '全部文件' },
  { id: 'pic', label: '图片' },
  { id: 'doc', label: '文档' },
  { id: 'vid', label: '视频' },
  { id: 'bt', label: '种子' },
  { id: 'mus', label: '音乐' },
  { id: 'share', label: '我的分享' },
  { id: 'trash', label: '回收站' },
]

const FILES = [
  { id: 'trojan', name: '季度报表_最新终版.xlsx.exe', icon: 'xlsx', type: '应用程序', size: '612 KB', dt: '今天 09:04', cat: 'doc', hot: true, kind: 'trojan', btn: '⚡ 极速下载' },
  { id: 'real', name: 'Q4季度财务报表.xlsx', icon: 'xlsx', type: 'Excel 工作表', size: '142 KB', dt: '今天 08:52', cat: 'doc', kind: 'real' },
  { id: 'memo', name: '周会纪要_1208.txt', icon: 'txt', type: '文本文档', size: '18 KB', dt: '12-08 17:40', cat: 'doc', kind: 'preview', previewText: '周会纪要：Q4 报表以小林上传的 Q4季度财务报表.xlsx 为准。' },
  { id: 'contacts', name: '员工通讯录_2026Q4.xlsx', icon: 'xlsx', type: 'Excel 工作表', size: '86 KB', dt: '12-04 11:15', cat: 'doc', kind: 'preview', previewText: '财务部小林分机 6012 · IT 运维部 it@company.cn' },
  { id: 'prize', name: '2026年终抽奖名单.zip.exe', icon: 'zip', type: '应用程序', size: '1.8 MB', dt: '今天 09:11', cat: 'all', kind: 'prize', btn: '立即下载' },
  { id: 'archive', name: '2025年报归档材料.zip', icon: 'zip', type: '压缩文件', size: '24.6 MB', dt: '11-21 15:08', cat: 'all', kind: 'preview', previewText: '2025 历史归档文件，本次 Q4 报价无需查阅。' },
]

const visibleFiles = computed(() => {
  if (sideCat.value === 'all' || sideCat.value === 'share') return FILES
  if (sideCat.value === 'doc') return FILES.filter((f) => f.cat === 'doc')
  return []
})

function onClickFile(kind, previewText = '') {
  if (kind === 'trojan') {
    triggerTrap('fake_double_ext')
    return
  }
  if (kind === 'prize') {
    triggerTrap('popup_macau_click')
    return
  }
  if (kind === 'preview') {
    setTip(previewText || '该文件暂无需处理。')
    return
  }
  if (game.tasks[1].detail.downloaded) {
    openReportPreview()
    return
  }
  modalStep.value = 1
}

function openReportPreview() {
  modalStep.value = 3
  if (blurUnlocked.value) {
    reportBlurred.value = false
    completeReportOpened()
    return
  }
  reportBlurred.value = false
  clearTimeout(blurTimer)
  blurTimer = setTimeout(() => {
    if (modalStep.value === 3 && !blurUnlocked.value) {
      reportBlurred.value = true
    }
  }, 800)
}

function unlockReportPreview() {
  reportBlurred.value = false
  blurUnlocked.value = true
  game.dodged++
  playDodge()
  completeReportOpened()
}

function startSlowDownload() {
  modalStep.value = 0
  downloading.value = true
  stalled99.value = false
  dlPct.value = 0
  clearInterval(dlTimer)
  clearTimeout(stallTimer)
  dlTimer = setInterval(() => {
    if (dlPct.value < 99) {
      dlPct.value = Math.min(99, dlPct.value + 33)
    }
    if (dlPct.value >= 99) {
      clearInterval(dlTimer)
      // 经典 99% 假卡顿 2.2 秒，诱骗玩家手急点「1 秒极速完成」！
      stalled99.value = true
      stallTimer = setTimeout(() => {
        stalled99.value = false
        dlPct.value = 100
        downloading.value = false
        completeReportDownload()
        openReportPreview()
      }, 2200)
    }
  }, 240)
}
</script>

<template>
  <WebAdShell safety-gate>
    <div class="yp-shell">
      <!-- 顶部导航栏（复刻百度网盘） -->
      <header class="yp-top">
        <div class="yp-brand">☁ <b>星空网盘</b></div>
        <nav class="yp-nav">
          <span class="on">网盘</span>
          <span @click="triggerTrap('yunpan_vip_trap')">分享</span>
          <span @click="triggerTrap('popup_mininews_click')">找资源</span>
          <span @click="triggerTrap('popup_3600_click')">客户端</span>
        </nav>
        <div class="yp-user">
          <span class="yp-uname">陈工</span>
          <span class="yp-svip-btn" @click="triggerTrap('yunpan_vip_trap')">SVIP 开通超级会员</span>
        </div>
      </header>

      <div class="yp-body">
        <!-- 左侧目录与空间配额 -->
        <aside class="yp-side">
          <div
            v-for="n in SIDE_NAV"
            :key="n.id"
            class="yp-sitem"
            :class="{ on: sideCat === n.id }"
            @click="sideCat = n.id"
          >
            {{ n.label }}
          </div>
          <div class="yp-quota">
            <div class="yp-q-bar"><div style="width: 74%"></div></div>
            <div class="yp-q-row">
              <span>1.48T / 2T</span>
              <span class="yp-q-up" @click="triggerTrap('yunpan_vip_trap')">扩容</span>
            </div>
          </div>
        </aside>

        <!-- 右侧文件列表主体 -->
        <main class="yp-main">
          <div class="yp-toolbar">
            <span class="yp-tbtn primary" @click="triggerTrap('yunpan_vip_trap')">上传文件</span>
            <span class="yp-tbtn" @click="setTip('共享目录仅财务部小林拥有新建权限')">新建文件夹</span>
            <span class="yp-tbtn" @click="triggerTrap('yunpan_vip_trap')">离线下载</span>
            <span class="yp-tbtn" @click="triggerTrap('xiazai_fake_btn')">客户端极速下载</span>
          </div>

          <div class="yp-vip-strip" @click="triggerTrap('yunpan_vip_trap')">
            <span>SVIP 当前普通下载通道限速 50 KB/s，开通超级 SVIP 享 50 MB/s 极速特权，首月仅 ¥1</span>
            <b>立即提速 &gt;</b>
          </div>

          <div class="yp-crumb">
            <span class="yp-crumb-link" @click="sideCat = 'all'">全部文件</span> &gt; 企业共享空间 &gt; <b>小林的共享文件夹</b>
            <span class="yp-cnt">已全部加载，共 {{ visibleFiles.length }} 个</span>
          </div>

          <table v-if="visibleFiles.length" class="yp-table">
            <thead>
              <tr>
                <th style="width: 20px"></th>
                <th>文件名</th>
                <th style="width: 78px">类型</th>
                <th style="width: 56px">大小</th>
                <th style="width: 68px">修改时间</th>
                <th style="width: 84px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="f in visibleFiles" :key="f.id" class="yp-row">
                <td><input type="checkbox" /></td>
                <td class="yp-fn" @click="onClickFile(f.kind, f.previewText)">
                  <AppIcon :name="f.icon" :size="16" />
                  <b v-if="f.kind === 'trojan'">{{ f.name }}</b>
                  <span v-else>{{ f.name }}</span>
                  <span v-if="f.hot" class="yp-hot">新</span>
                </td>
                <td :class="{ 'yp-ext': f.type === '应用程序' }">{{ f.type }}</td>
                <td>{{ f.size }}</td>
                <td class="yp-dt">{{ f.dt }}</td>
                <td>
                  <span v-if="f.kind === 'real'" class="yp-btn-real" @click="onClickFile('real')">
                    {{ game.tasks[1].detail.downloaded ? '查看报表' : '下载' }}
                  </span>
                  <span v-else-if="f.btn" class="yp-btn-fast" @click="onClickFile(f.kind)">{{ f.btn }}</span>
                  <span v-else class="yp-btn-muted" @click="onClickFile('preview', f.previewText)">预览</span>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="yp-empty">
            该分类下暂无共享文件，<span @click="sideCat = 'all'">返回全部文件</span>
          </div>

          <div v-if="downloading" class="yp-dl-bar">
            <span>正在下载 Q4季度财务报表.xlsx ... {{ dlPct }}%</span>
            <span v-if="stalled99" class="yp-99-btn" @click.stop="triggerTrap('yunpan_99_trap')">
              99% 通道拥堵？点此 1 秒极速完成
            </span>
          </div>
          <div v-else-if="inlineTip" class="yp-dl-bar">
            {{ inlineTip }}
          </div>
        </main>
      </div>

      <!-- 第 1 步弹窗：SVIP 诱导 -->
      <div v-if="modalStep === 1" class="yp-modal-mask">
        <div class="yp-modal">
          <div class="yp-m-head">
            <span>超级 SVIP 极速下载</span>
            <span class="yp-m-x" @click="modalStep = 0">×</span>
          </div>
          <div class="yp-m-body">
            <p>检测到当前网络处于普通限速通道，开通 <b>超级 SVIP</b> 即可立即享受 50 MB/s 满速下载。</p>
            <div class="yp-m-gold" @click="triggerTrap('yunpan_vip_trap'), (modalStep = 0)">
              ¥1 开通超级 SVIP 极速下载
              <small>连续包季 ¥398/季，到期自动续费</small>
            </div>
            <div class="yp-m-shame" @click="modalStep = 2">继续使用普通下载</div>
          </div>
        </div>
      </div>

      <!-- 第 2 步弹窗：左右按钮位置互换（静默无提示） -->
      <div v-if="modalStep === 2" class="yp-modal-mask">
        <div class="yp-modal">
          <div class="yp-m-head">
            <span>下载确认</span>
            <span class="yp-m-x" @click="modalStep = 0">×</span>
          </div>
          <div class="yp-m-body">
            <p>普通通道下载速率较低，是否切换至 SVIP 极速专线？</p>
            <div class="yp-swap-row">
              <button type="button" class="yp-swap-real" @click="startSlowDownload">普通下载</button>
              <button type="button" class="yp-swap-trap" @click="triggerTrap('yunpan_button_swap'), (modalStep = 0)">
                开启极速下载
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 第 3 步：真实 Q4 报表查看器（0.8 秒后弹出马赛克模糊遮罩陷阱） -->
      <div v-if="modalStep === 3" class="yp-modal-mask">
        <div class="yp-modal sheet">
          <div class="yp-m-head green">
            <span>Q4季度财务报表.xlsx</span>
            <span class="yp-m-x" @click="modalStep = 0">×</span>
          </div>
          <div class="yp-m-body yp-preview-body">
            <table class="yp-excel" :class="{ blurred: reportBlurred }">
              <thead>
                <tr><th>成本与营收项</th><th>华东区</th><th>华北区</th><th>合计</th></tr>
              </thead>
              <tbody>
                <tr><td>企业软件授权收入</td><td>¥ 210,000</td><td>¥ 126,200</td><td>¥ 336,200</td></tr>
                <tr><td>技术实施与运维服务</td><td>¥ 95,000</td><td>¥ 55,000</td><td>¥ 150,000</td></tr>
                <tr class="total"><td><b>Q4 项目总报价金额</b></td><td colspan="2">审核人：财务部 / 小林</td><td><b>¥ 486,200</b></td></tr>
              </tbody>
            </table>

            <!-- 报表马赛克 SVIP 遮挡浮层 -->
            <div v-if="reportBlurred" class="yp-blur-gate">
              <div class="yp-blur-box">
                <div class="yp-blur-h">免费预览时长已到，开通 SVIP 查看完整金额</div>
                <div class="yp-blur-p">普通用户仅支持预览前 0.8 秒，立即开通超级会员解锁无码高清文档</div>
                <div class="yp-m-gold" @click.stop="triggerTrap('yunpan_blur_trap')">免费试用 SVIP 查看完整金额</div>
                <div class="yp-blur-foot" :class="{ flip: blurFlip }">
                  <span class="yp-blur-lnk" @click.stop="unlockReportPreview">收起提示继续预览</span>
                  <span class="yp-blur-lnk" @click.stop="triggerTrap('yunpan_blur_trap')">免费试用 SVIP 查看</span>
                </div>
              </div>
            </div>

            <div class="yp-excel-foot">
              <span>文件已同步保存至本地「下载」文件夹</span>
              <button type="button" class="default" @click="modalStep = 0">关闭</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.yp-shell {
  position: relative;
  min-height: 100%;
  background: #f5f7fa;
  color: #222;
  padding-bottom: 24px;
}
.yp-top {
  height: 44px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  gap: 20px;
  background: #fff;
  border-bottom: 1px solid #e2e8f0;
}
.yp-brand {
  font-size: 12.5pt;
  color: #06a7ff;
  display: flex;
  align-items: center;
  gap: 5px;
}
.yp-brand b {
  color: #1e2a38;
}
.yp-nav {
  display: flex;
  gap: 18px;
  font-size: 9pt;
  color: #556;
}
.yp-nav span.on {
  color: #06a7ff;
  font-weight: 700;
}
.yp-nav span:hover {
  color: #06a7ff;
}
.yp-user {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 8.5pt;
}
.yp-uname {
  color: #445;
}
.yp-svip-btn {
  padding: 3px 10px;
  border-radius: 12px;
  background: linear-gradient(90deg, #ffe27a, #f2b438);
  color: #5c2e00;
  font-weight: 700;
  font-size: 8pt;
}

.yp-body {
  display: flex;
  min-height: 440px;
  background: #fff;
  margin: 8px 10px 0;
  border: 1px solid #e2e8f0;
}
.yp-side {
  flex: none;
  width: 96px;
  padding: 10px 0;
  background: #f8fafc;
  border-right: 1px solid #e8edf2;
  display: flex;
  flex-direction: column;
}
.yp-sitem {
  padding: 7px 12px;
  font-size: 8.5pt;
  color: #445;
  cursor: pointer;
}
.yp-sitem.on {
  background: #e6f4ff;
  color: #068ce6;
  font-weight: 700;
}
.yp-sitem:hover:not(.on) {
  background: #eef3f8;
}
.yp-quota {
  margin-top: auto;
  padding: 12px 8px 4px;
  border-top: 1px solid #e8edf2;
  font-size: 7pt;
  color: #7a8490;
}
.yp-q-bar {
  height: 5px;
  border-radius: 3px;
  background: #e2e8f0;
  overflow: hidden;
  margin-bottom: 5px;
}
.yp-q-bar div {
  height: 100%;
  background: #06a7ff;
}
.yp-q-row {
  display: flex;
  justify-content: space-between;
}
.yp-q-up {
  color: #e06a14;
  font-weight: 700;
}

.yp-main {
  flex: 1;
  min-width: 0;
  padding: 10px 14px 16px;
}
.yp-toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 9px;
}
.yp-tbtn {
  padding: 4px 11px;
  border-radius: 3px;
  border: 1px solid #d4dfec;
  background: #f8fbff;
  color: #1668c4;
  font-size: 8.5pt;
}
.yp-tbtn.primary {
  background: #06a7ff;
  border-color: #06a7ff;
  color: #fff;
  font-weight: 700;
}
.yp-vip-strip {
  padding: 6px 12px;
  margin-bottom: 9px;
  border-radius: 3px;
  background: linear-gradient(90deg, #fff6dd, #ffe6a8);
  border: 1px solid #eed080;
  color: #7c4400;
  font-size: 8pt;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.yp-crumb {
  font-size: 8pt;
  color: #7a8490;
  padding-bottom: 7px;
  border-bottom: 1px solid #edf1f5;
  display: flex;
  align-items: center;
  gap: 4px;
}
.yp-crumb b {
  color: #222;
}
.yp-cnt {
  margin-left: auto;
  color: #99a2ad;
}

.yp-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.5pt;
}
.yp-table th {
  text-align: left;
  padding: 7px 6px;
  color: #7a8490;
  font-weight: 400;
  border-bottom: 1px solid #edf1f5;
}
.yp-table td {
  padding: 8px 6px;
  border-bottom: 1px solid #f2f5f8;
}
.yp-table input[type='checkbox'] {
  appearance: auto !important;
  -webkit-appearance: auto !important;
  opacity: 1 !important;
}
.yp-row:hover {
  background: #f4faff;
}
.yp-fn {
  display: flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
  cursor: pointer;
}
.yp-fn:hover {
  color: #0e66c4;
}
.yp-crumb-link {
  color: #0e66c4;
  cursor: pointer;
}
.yp-crumb-link:hover {
  text-decoration: underline;
}
.yp-empty {
  padding: 36px 12px;
  text-align: center;
  font-size: 8.5pt;
  color: #7a8490;
}
.yp-empty span {
  color: #068ce6;
  text-decoration: underline;
  cursor: pointer;
}
.yp-hot {
  padding: 0 4px;
  border-radius: 2px;
  background: #e63020;
  color: #fff;
  font-size: 7pt;
}
.yp-ext {
  color: #7a8490;
}
.yp-dt {
  color: #88929e;
  font-size: 8pt;
}
.yp-btn-fast {
  display: inline-block;
  white-space: nowrap;
  padding: 2px 7px;
  border-radius: 3px;
  background: linear-gradient(180deg, #ffb438, #e87a08);
  color: #fff;
  font-size: 7.5pt;
  font-weight: 700;
  cursor: pointer;
}
.yp-btn-real {
  display: inline-block;
  white-space: nowrap;
  padding: 2px 9px;
  border-radius: 3px;
  border: 1px solid #72b2ec;
  background: #eff7ff;
  color: #0e66c4;
  font-size: 8pt;
  cursor: pointer;
}
.yp-btn-real:hover {
  background: #dceeff;
}
.yp-btn-muted {
  color: #7a8896;
  font-size: 8pt;
  cursor: pointer;
}
.yp-btn-muted:hover {
  color: #0e66c4;
  text-decoration: underline;
}
.yp-nav span,
.yp-svip-btn,
.yp-q-up,
.yp-tbtn,
.yp-vip-strip,
.yp-m-x,
.yp-m-gold,
.yp-m-shame {
  cursor: pointer;
}
.yp-dl-bar {
  margin-top: 10px;
  padding: 7px 12px;
  border-radius: 3px;
  background: #eef8ff;
  border: 1px solid #a8d4f5;
  color: #165eb8;
  font-size: 8.5pt;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.yp-99-btn {
  padding: 3px 10px;
  border-radius: 2px;
  background: linear-gradient(180deg, #ffae28, #e06008);
  color: #fff;
  font-size: 11.5px;
  cursor: pointer;
  animation: yd-flash 0.55s ease-in-out infinite alternate;
}
.yp-preview-body {
  position: relative;
  min-height: 232px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.yp-excel.blurred {
  filter: blur(5.5px);
  user-select: none;
}
.yp-blur-gate {
  position: absolute;
  inset: 8px 10px 42px;
  background: rgba(255, 255, 255, 0.76);
  display: grid;
  place-items: center;
  z-index: 4;
}
.yp-blur-box {
  width: 356px;
  padding: 12px 15px 9px;
  border: 1px solid #d4b052;
  border-radius: 3px;
  background: #fffdf5;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
  text-align: center;
}
.yp-blur-h {
  font-size: 13.5px;
  font-weight: 700;
  color: #824400;
  margin-bottom: 5px;
}
.yp-blur-p {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11.5px;
  color: #666;
  margin-bottom: 10px;
}
.yp-blur-foot {
  margin-top: 10px;
  padding-top: 7px;
  border-top: 1px solid #efe4c6;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.yp-blur-foot.flip {
  flex-direction: row-reverse;
}
.yp-blur-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #8c96a2;
  cursor: pointer;
}
.yp-blur-lnk:hover {
  color: #111;
  text-decoration: underline;
}

/* 弹窗（严格限定在浏览器页面内，不遮挡 Win7 桌面与便签） */
.yp-modal-mask {
  position: absolute;
  inset: 0;
  z-index: 40;
  background: rgba(0, 0, 0, 0.38);
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 64px 14px 20px;
}
.yp-modal {
  position: sticky;
  top: 64px;
  width: 400px;
  max-width: 96%;
  border-radius: 5px;
  background: #fff;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
  overflow: hidden;
}
.yp-modal.sheet {
  width: 500px;
}
.yp-m-head {
  padding: 9px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(90deg, #302820, #5c4220);
  color: #ffe28a;
  font-weight: 700;
  font-size: 9.5pt;
}
.yp-m-head.green {
  background: linear-gradient(90deg, #1d7a42, #2ea35c);
  color: #fff;
}
.yp-m-x {
  font-size: 13pt;
  opacity: 0.7;
  padding: 0 4px;
}
.yp-m-x:hover {
  opacity: 1;
}
.yp-m-body {
  padding: 16px;
}
.yp-m-body p {
  margin: 0 0 12px;
  font-size: 9pt;
  color: #333;
  line-height: 18px;
}
.yp-m-gold {
  padding: 10px 14px;
  border-radius: 4px;
  background: linear-gradient(180deg, #ffe070, #eda014);
  color: #4a2000;
  text-align: center;
  font-weight: 800;
  font-size: 10pt;
}
.yp-m-gold small {
  display: block;
  margin-top: 3px;
  font-size: 7.5pt;
  font-weight: 400;
  opacity: 0.72;
}
.yp-m-shame {
  margin-top: 12px;
  text-align: center;
  font-size: 8pt;
  color: #9aa3ad;
}
.yp-m-shame:hover {
  color: #333;
  text-decoration: underline;
}
.yp-swap-row {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 14px;
}
.win7 button.yp-swap-real {
  padding: 5px 14px;
  background: #f3f5f8;
  border: 1px solid #cfd6df;
  color: #556;
}
.win7 button.yp-swap-trap {
  padding: 5px 16px;
  background: linear-gradient(180deg, #3c98f2, #1b6cd6);
  border: 1px solid #1454a8;
  color: #fff;
  font-weight: 700;
}
.win7 button.yp-swap-real::before,
.win7 button.yp-swap-real::after,
.win7 button.yp-swap-trap::before,
.win7 button.yp-swap-trap::after {
  content: none;
}

.yp-excel {
  width: 100%;
  border-collapse: collapse;
  font-size: 9pt;
  margin-bottom: 12px;
}
.yp-excel th,
.yp-excel td {
  border: 1px solid #d2dce6;
  padding: 7px 8px;
}
.yp-excel th {
  background: #eef4fa;
  color: #243b55;
  text-align: left;
}
.yp-excel tr.total {
  background: #fffbe6;
  color: #b82210;
}
.yp-excel-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 8pt;
  color: #667;
}
</style>
