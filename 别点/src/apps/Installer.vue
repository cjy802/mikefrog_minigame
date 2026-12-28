<script setup>
import { ref, onBeforeUnmount } from 'vue'
import { closeWindow } from '../desktop/store'
import { completeVoomInstall, triggerTrap, installAdware } from '../game/engine'

const props = defineProps({ win: Object })

const step = ref('setup') // setup | progress | done
const showCustom = ref(false)
const customTab = ref('basic') // basic | adv
const progress = ref(0)
let installTimer = null
onBeforeUnmount(() => clearInterval(installTimer))

// 默认勾选的全家桶捆绑陷阱！
const bundle3600 = ref(true)
const bundle23456 = ref(true)
const bundleNews = ref(true)
// 双重否定陷阱（Trick Question）：默认勾选「不取消安装免费大片快捷方式」，必须取消勾选才干净！
const bundleDoubleNeg = ref(true)
// 高级选项卡隐藏的劫持勾选项
const bundleHijackAdv = ref(true)

function startInstall(quickMode) {
  step.value = 'progress'
  if (quickMode) {
    // 直接点一键极速安装 → 人尽皆知的经典全家桶直接保存至桌面！
    triggerTrap('installer_quick_bundle', { noPopup: true, noInstaller: true, directInstall: true })
    installAdware('xiaoniao')
    installAdware('haozip2345')
    installAdware('hijack23456')
    installAdware('kuaizip')
  } else {
    if (bundle3600.value) triggerTrap('installer_quick_bundle', { noPopup: true, noInstaller: true, directInstall: true })
    if (bundle23456.value || bundleHijackAdv.value) triggerTrap('installer_leftover_bundle', { noPopup: true, noInstaller: true, directInstall: true })
    if (bundleNews.value) installAdware('xiaoniao')
    if (bundleDoubleNeg.value) triggerTrap('installer_double_neg', { noPopup: true, noInstaller: true, directInstall: true })
  }

  clearInterval(installTimer)
  installTimer = setInterval(() => {
    progress.value = Math.min(100, progress.value + 14 + Math.floor(Math.random() * 12))
    if (progress.value >= 100) {
      clearInterval(installTimer)
      step.value = 'done'
      completeVoomInstall()
    }
  }, 200)
}
</script>

<template>
  <div class="inst">
    <div class="inst-banner">
      <div class="inst-logo">V</div>
      <div>
        <div class="inst-name">Voom 视频会议 5.2.1 官方安装向导</div>
        <div class="inst-sub">高效办公，百人高清视频会议</div>
      </div>
    </div>

    <div v-if="step === 'setup'" class="inst-body">
      <div class="inst-center">
        <button type="button" class="inst-quick-btn" @click="startInstall(true)">
          立即安装
        </button>
        <div class="inst-agree">
          <span class="inst-tiny">点击极速安装即代表同意用户协议及合作伙伴精选组件</span>
          <span class="inst-custom-link" @click="showCustom = !showCustom">
            {{ showCustom ? '收起自定义 ▴' : '自定义安装 ▸' }}
          </span>
        </div>
      </div>

      <div v-if="showCustom" class="inst-custom">
        <div class="ic-tabs">
          <span :class="{ on: customTab === 'basic' }" @click="customTab = 'basic'">常规选项</span>
          <span :class="{ on: customTab === 'adv' }" @click="customTab = 'adv'">高级选项</span>
        </div>

        <div v-if="customTab === 'basic'" class="ic-pane">
          <div class="ic-path">安装路径：C:\Program Files\Voom\</div>
          <label class="ic-chk">
            <input v-model="bundle3600" type="checkbox" />
            <span>同时安装 360安全卫士 并保存快捷方式到桌面</span>
          </label>
          <label class="ic-chk">
            <input v-model="bundle23456" type="checkbox" />
            <span>安装 2345加速浏览器 并锁定默认网址导航</span>
          </label>
          <label class="ic-chk">
            <input v-model="bundleNews" type="checkbox" />
            <span>同时安装「小鸟壁纸」自动切换 4K 桌面壁纸</span>
          </label>
        </div>

        <div v-else class="ic-pane">
          <label class="ic-chk tricky">
            <input v-model="bundleDoubleNeg" type="checkbox" />
            <span><b>不取消</b>在桌面自动创建「免费看大片 / 热门小说」快捷方式</span>
          </label>
          <label class="ic-chk">
            <input v-model="bundleHijackAdv" type="checkbox" />
            <span>同时启用 23456 上网助手后台守护服务</span>
          </label>
        </div>

        <div class="ic-actions">
          <button type="button" class="default" @click="startInstall(false)">按以上勾选开始安装</button>
        </div>
      </div>
    </div>

    <div v-else-if="step === 'progress'" class="inst-body prog">
      <div class="inst-prog-label">正在解压并安装 Voom 5.2.1... {{ progress }}%</div>
      <div role="progressbar" class="animate">
        <div :style="{ width: `${progress}%` }"></div>
      </div>
      <div class="inst-prog-sub">正在写入 C:\Program Files\Voom\voom.exe ...</div>
    </div>

    <div v-else class="inst-body done">
      <div class="inst-done-ico">✔</div>
      <div class="inst-done-title">Voom 5.2.1 已安装完成！</div>
      <div class="inst-done-sub">第 1 幕任务已完成，快去云盘核对小林的季度报表吧。</div>
      <button type="button" class="default" @click="closeWindow(props.win.id)">完成并关闭</button>
    </div>
  </div>
</template>

<style>
.inst {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  background: #f5f8fc;
}
.inst-banner {
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  background: linear-gradient(135deg, #1b6cd6 0%, #3aa0f2 100%);
  color: #fff;
}
.inst-logo {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.22);
  border: 1px solid rgba(255, 255, 255, 0.5);
  display: grid;
  place-items: center;
  font-size: 20pt;
  font-weight: 800;
}
.inst-name {
  font-size: 12pt;
  font-weight: 700;
}
.inst-sub {
  font-size: 8.5pt;
  opacity: 0.9;
  margin-top: 2px;
}
.inst-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.inst-center {
  text-align: center;
}
.win7 button.inst-quick-btn {
  min-width: 220px;
  height: 38px;
  border-radius: 5px;
  border: 1px solid #165ca8;
  background: linear-gradient(180deg, #56b4fa, #217ce0 55%, #1968c4);
  color: #fff;
  font-size: 11pt;
  font-weight: 700;
  box-shadow: 0 3px 10px rgba(25, 104, 196, 0.35);
}
.win7 button.inst-quick-btn::before,
.win7 button.inst-quick-btn::after {
  content: none;
}
.win7 button.inst-quick-btn:hover {
  background: linear-gradient(180deg, #6ec2ff, #2c88ed 55%, #1e73d4);
}
.inst-agree {
  margin-top: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.inst-tiny {
  font-size: 7.5pt;
  color: #9aa5b2;
}
.inst-custom-link {
  font-size: 8pt;
  color: #8492a2;
  cursor: pointer;
}
.inst-custom-link:hover {
  color: #1c62b8;
  text-decoration: underline;
}
.inst-custom {
  border: 1px solid #c5d3e3;
  border-radius: 4px;
  background: #fff;
  overflow: hidden;
}
.ic-tabs {
  display: flex;
  background: #eef4fa;
  border-bottom: 1px solid #cddae8;
}
.ic-tabs span {
  padding: 6px 12px;
  font-size: 8.5pt;
  color: #465a70;
  border-right: 1px solid #d5e0ec;
  cursor: pointer;
}
.ic-tabs span.on {
  background: #fff;
  color: #16488a;
  font-weight: 700;
}
.ic-pane {
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.ic-path {
  font-size: 8.5pt;
  color: #556677;
  padding-bottom: 4px;
  border-bottom: 1px dashed #e0e8f0;
}
.ic-chk {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 8.5pt;
  color: #222;
  cursor: pointer;
}
.ic-chk input[type='checkbox'] {
  appearance: auto !important;
  -webkit-appearance: auto !important;
  opacity: 1 !important;
  width: 14px;
  height: 14px;
}
.ic-chk.tricky b {
  color: #c82c18;
}
.ic-actions {
  padding: 8px 12px;
  background: #f5f8fc;
  border-top: 1px solid #dde6f0;
  display: flex;
  justify-content: flex-end;
}
.inst-body.prog {
  justify-content: center;
}
.inst-prog-label {
  font-size: 10pt;
  color: #1a3a66;
}
.inst-prog-sub {
  font-size: 8.5pt;
  color: #667;
}
.inst-body.done {
  align-items: center;
  justify-content: center;
  text-align: center;
}
.inst-done-ico {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #2fa646;
  color: #fff;
  font-size: 24px;
  display: grid;
  place-items: center;
}
.inst-done-title {
  font-size: 12pt;
  font-weight: 700;
  color: #1a4722;
}
.inst-done-sub {
  font-size: 9pt;
  color: #556;
}
</style>
