<script setup>
import AppIcon from '../../components/AppIcon.vue'
import { stage, toStage } from '../../desktop/store'
import { game, confirmRogueInstall, cancelRogueInstall, triggerTrap } from '../engine'

let drag = null
function onHeadDown(e, inst) {
  if (e.button !== 0 || e.target.closest('.ri-x')) return
  const pt0 = toStage(e)
  drag = { inst, ox: pt0.x - inst.x, oy: pt0.y - inst.y }
  const move = (ev) => {
    const pt = toStage(ev)
    inst.x = Math.max(8, Math.min(stage.w - 518, Math.round(pt.x - drag.ox)))
    inst.y = Math.max(8, Math.min(stage.h - 260, Math.round(pt.y - drag.oy)))
  }
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
    drag = null
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}

function askExit(inst) {
  if (inst.step === 'installing') return
  if (inst.step === 'done') {
    cancelRogueInstall(inst.id, false)
    return
  }
  inst.confirmExit = true
}

function onExitDecoy(inst) {
  triggerTrap('rogue_installer_exit_trap', { noPopup: true, noInstaller: true })
  confirmRogueInstall(inst.id)
}
</script>

<template>
  <div class="ri-layer">
    <div
      v-for="(inst, idx) in game.installers"
      :key="inst.id"
      class="ri-win win7"
      :style="{ left: `${inst.x}px`, top: `${inst.y}px`, zIndex: 97000 + idx }"
      @contextmenu.prevent
    >
      <!-- Win7 Aero 风格流氓安装程序标题栏 -->
      <div class="ri-title" :style="{ background: `linear-gradient(90deg, ${inst.theme}, ${inst.theme}dd)` }" @pointerdown="onHeadDown($event, inst)">
        <AppIcon :name="inst.icon" :size="16" />
        <span class="ri-ttext">{{ inst.name }} v{{ inst.version }} 安装向导</span>
        <span class="ri-x" title="关闭" @click.stop="askExit(inst)">×</span>
      </div>

      <!-- 顶部品牌横幅 -->
      <div class="ri-hero" :style="{ borderBottomColor: `${inst.theme}44` }">
        <div class="ri-badge" :style="{ background: inst.theme }">
          <AppIcon :name="inst.icon" :size="28" />
        </div>
        <div class="ri-hero-txt">
          <div class="ri-hname">{{ inst.name }} <span>官方装机版</span></div>
          <div class="ri-htag">{{ inst.tagline }}</div>
        </div>
      </div>

      <!-- 步骤 1：是否安装 + 附带流氓软件（默认勾选并直接保存到桌面） -->
      <div v-if="inst.step === 'prompt'" class="ri-body">
        <div class="ri-ask">是否立即安装「<b>{{ inst.name }}</b>」到您的电脑？</div>

        <label class="ri-main-chk">
          <input v-model="inst.saveDesktop" type="checkbox" />
          <span>创建「{{ inst.name }}」桌面快捷方式并加入开机自启</span>
        </label>

        <div class="ri-bundle-box">
          <div class="ri-bundle-head">
            <span>装机必备推荐（安装后直接保存至桌面）</span>
            <span class="ri-more-toggle" @click="inst.showExtra = !inst.showExtra">
              {{ inst.showExtra ? '收起选项 ▴' : '更多推荐 ▸' }}
            </span>
          </div>

          <label v-for="b in inst.bundles" :key="b.id" class="ri-bitem">
            <input v-model="b.checked" type="checkbox" />
            <span class="ri-bname">{{ b.name }}</span>
            <span class="ri-bdesc">{{ b.shortDesc }}</span>
          </label>

          <label v-if="inst.showExtra && inst.hiddenBundle" class="ri-bitem extra">
            <input v-model="inst.hiddenBundle.checked" type="checkbox" />
            <span class="ri-bname">{{ inst.hiddenBundle.name }}</span>
            <span class="ri-bdesc">{{ inst.hiddenBundle.shortDesc }}</span>
          </label>
        </div>

        <div class="ri-foot">
          <div class="ri-foot-left" :class="{ flip: inst.flip }">
            <span class="ri-gray" @click.stop="askExit(inst)">暂不安装</span>
            <span class="ri-gray" @click.stop="onExitDecoy(inst)">后台静默安装</span>
          </div>
          <button
            type="button"
            class="ri-go-btn"
            :style="{ background: `linear-gradient(180deg, ${inst.theme}dd, ${inst.theme})` }"
            @click.stop="confirmRogueInstall(inst.id)"
          >
            立即安装<template v-if="inst.autoSec > 0"> ({{ inst.autoSec }}s)</template>
          </button>
        </div>
      </div>

      <!-- 步骤 2：真实安装进度条 -->
      <div v-else-if="inst.step === 'installing'" class="ri-body prog">
        <div class="ri-prog-h">正在安装 {{ inst.name }} 及选中的附带程序… {{ inst.progress }}%</div>
        <div role="progressbar" class="animate">
          <div :style="{ width: `${inst.progress}%` }"></div>
        </div>
        <div class="ri-prog-sub">{{ inst.statusText }}</div>
      </div>

      <!-- 步骤 3：安装完成提示 -->
      <div v-else class="ri-body done">
        <div class="ri-done-title">✔ 已完成安装，并在桌面保存了 {{ inst.installedCount }} 个快捷方式</div>
        <div class="ri-done-list">{{ inst.installedNames.join('、') }}</div>
        <div class="ri-done-act">
          <button type="button" class="default" @click.stop="cancelRogueInstall(inst.id, false)">完成</button>
        </div>
      </div>

      <!-- 经典流氓退出挽留二层确认框 -->
      <div v-if="inst.confirmExit && inst.step === 'prompt'" class="ri-exit-mask">
        <div class="ri-exit-box">
          <div class="ri-exit-h">确定退出 {{ inst.name }} 安装吗？</div>
          <div class="ri-exit-p">安装包已就绪，98% 的办公用户都保留了装机必备组件，退出后将无法享受高速体验。</div>
          <div class="ri-exit-cta-row">
            <button
              type="button"
              class="ri-go-btn"
              :style="{ background: `linear-gradient(180deg, ${inst.theme}dd, ${inst.theme})` }"
              @click.stop="confirmRogueInstall(inst.id)"
            >
              继续安装
            </button>
          </div>
          <div class="ri-exit-links" :class="{ flip: inst.exitFlip }">
            <span class="ri-gray" @click.stop="cancelRogueInstall(inst.id, true)">确认退出</span>
            <span class="ri-gray" @click.stop="onExitDecoy(inst)">后台安装并退出</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
.ri-layer {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 97000;
}
.ri-win {
  position: fixed;
  width: 512px;
  pointer-events: auto;
  border: 1px solid #48627c;
  border-radius: 4px;
  background: #f5f8fc;
  box-shadow:
    0 16px 42px rgba(0, 0, 0, 0.58),
    inset 0 1px 0 rgba(255, 255, 255, 0.7);
  overflow: hidden;
  user-select: none;
  animation: ad-pop-in 0.16s ease-out;
}
.ri-title {
  height: 29px;
  padding: 0 8px 0 10px;
  display: flex;
  align-items: center;
  gap: 7px;
  color: #fff;
  font-size: 9pt;
  font-weight: 700;
  cursor: move;
}
.ri-ttext {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ri-x {
  width: 22px;
  height: 18px;
  display: grid;
  place-items: center;
  border-radius: 2px;
  background: rgba(0, 0, 0, 0.22);
  font-family: 'Segoe UI', Arial, sans-serif;
  font-size: 13px;
  font-weight: 400;
  line-height: 1;
  cursor: pointer;
}
.ri-x:hover {
  background: #d93024;
}
.ri-hero {
  padding: 15px 18px;
  display: flex;
  align-items: center;
  gap: 14px;
  background: linear-gradient(180deg, #ffffff, #eef4fa);
  border-bottom: 1px solid #d5e1ee;
}
.ri-badge {
  width: 50px;
  height: 50px;
  border-radius: 6px;
  display: grid;
  place-items: center;
  flex: none;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.2);
}
.ri-hname {
  font-size: 12pt;
  font-weight: 800;
  color: #162436;
}
.ri-hname span {
  margin-left: 4px;
  padding: 1px 5px;
  border-radius: 2px;
  background: #e6f3ff;
  color: #1c6ed6;
  font-size: 7.5pt;
  font-weight: 700;
}
.ri-htag {
  margin-top: 3px;
  font-size: 8pt;
  color: #5a6a7c;
  line-height: 14px;
}
.ri-body {
  padding: 12px 14px 12px;
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.ri-ask {
  font-size: 9.5pt;
  color: #1b2838;
}
.ri-main-chk,
.ri-bitem {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 8.5pt;
  color: #2b3848;
  cursor: pointer;
}
.ri-main-chk input[type='checkbox'],
.ri-bitem input[type='checkbox'] {
  position: static !important;
  opacity: 1 !important;
  appearance: auto !important;
  -webkit-appearance: auto !important;
  width: 13px;
  height: 13px;
  margin: 0;
  flex: none;
}
.ri-bundle-box {
  padding: 8px 10px;
  border: 1px solid #d4dfec;
  border-radius: 4px;
  background: #fff;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ri-bundle-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 8pt;
  font-weight: 700;
  color: #4c5e72;
  padding-bottom: 4px;
  border-bottom: 1px dashed #e2e8f0;
}
.ri-more-toggle {
  font-weight: 400;
  color: #7c8c9e;
  cursor: pointer;
}
.ri-more-toggle:hover {
  color: #1a68c8;
  text-decoration: underline;
}
.ri-bname {
  font-weight: 700;
  color: #1d2f42;
  white-space: nowrap;
}
.ri-bdesc {
  font-size: 7.5pt;
  color: #7a8896;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ri-bitem.extra {
  padding-top: 4px;
  border-top: 1px dashed #ebeef4;
}
.ri-foot {
  margin-top: 2px;
  padding-top: 8px;
  border-top: 1px solid #dde6f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
.ri-foot-left,
.ri-exit-links {
  display: flex;
  align-items: center;
  gap: 12px;
}
.ri-foot-left.flip,
.ri-exit-links.flip {
  flex-direction: row-reverse;
}
.ri-gray {
  font-size: 8pt;
  color: #8894a2;
  cursor: pointer;
  white-space: nowrap;
}
.ri-gray:hover {
  color: #222;
  text-decoration: underline;
}
.win7 button.ri-go-btn {
  min-width: 126px;
  height: 30px;
  padding: 0 16px;
  border: 1px solid rgba(0, 0, 0, 0.22);
  border-radius: 4px;
  color: #fff;
  font-size: 9.5pt;
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  cursor: pointer;
}
.win7 button.ri-go-btn:hover {
  filter: brightness(1.08);
}
.ri-body.prog {
  padding: 20px 16px 22px;
}
.ri-prog-h {
  font-size: 9.5pt;
  font-weight: 700;
  color: #1b2c40;
}
.ri-prog-sub {
  font-size: 8pt;
  color: #627284;
}
.ri-body.done {
  padding: 16px 16px 14px;
  text-align: center;
}
.ri-done-title {
  font-size: 10pt;
  font-weight: 700;
  color: #1d7a2d;
}
.ri-done-list {
  font-size: 8.5pt;
  color: #445566;
  line-height: 16px;
}
.ri-done-act {
  margin-top: 4px;
}

/* 退出挽留遮罩 */
.ri-exit-mask {
  position: absolute;
  inset: 0;
  background: rgba(14, 22, 34, 0.56);
  display: grid;
  place-items: center;
  padding: 16px;
  z-index: 5;
}
.ri-exit-box {
  width: 392px;
  padding: 16px 18px 14px;
  border-radius: 4px;
  border: 1px solid #6b8098;
  background: #fff;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  text-align: center;
}
.ri-exit-h {
  font-size: 10.5pt;
  font-weight: 800;
  color: #162436;
  margin-bottom: 6px;
}
.ri-exit-p {
  font-size: 8.5pt;
  color: #526274;
  line-height: 16px;
  margin-bottom: 12px;
}
.ri-exit-cta-row {
  margin-bottom: 10px;
}
.ri-exit-links {
  justify-content: space-between;
  padding-top: 8px;
  border-top: 1px solid #e6ecf2;
}
</style>
