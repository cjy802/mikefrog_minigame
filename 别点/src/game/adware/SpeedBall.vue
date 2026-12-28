<script setup>
import { ref, computed } from 'vue'
import { stage, toStage } from '../../desktop/store'
import { hasSpeedBall, pollution, triggerTrap } from '../engine'
import { AD_IMG } from '../adAssets'

const pos = ref({ x: 800, y: 460 })
const expanded = ref(false)
let drag = null

const pct = computed(() => Math.min(99, 76 + Math.round(pollution.value * 0.24)))
const tone = computed(() => (pct.value >= 90 ? 'red' : pct.value >= 84 ? 'orange' : 'green'))

function onDown(e) {
  if (e.button !== 0) return
  const pt0 = toStage(e)
  const sx = pt0.x
  const sy = pt0.y
  const ox = pos.value.x
  const oy = pos.value.y
  let moved = false
  drag = true
  const move = (ev) => {
    const pt = toStage(ev)
    if (!moved && Math.abs(pt.x - sx) < 5 && Math.abs(pt.y - sy) < 5) return
    moved = true
    pos.value.x = Math.max(8, Math.min(stage.w - 86, ox + pt.x - sx))
    pos.value.y = Math.max(8, Math.min(stage.h - 90, oy + pt.y - sy))
  }
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
    drag = false
    if (!moved) triggerTrap('speedball_click')
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}
</script>

<template>
  <div
    v-if="hasSpeedBall"
    class="speedball-wrap"
    :style="{ left: `${pos.x}px`, top: `${pos.y}px` }"
    @mouseenter="expanded = true"
    @mouseleave="expanded = false"
    @contextmenu.prevent
  >
    <div v-if="expanded" class="sb-card" @click.stop="triggerTrap('speedball_click')">
      <div class="sb-card-head">3600 极速加速球</div>
      <div class="sb-card-body">
        <img :src="AD_IMG.safe3600Shield" alt="" class="sb-shield-img" />
        <div>
          <div class="sb-big">内存占用 <b>{{ pct }}%</b>！</div>
          <div class="sb-sub">点击发射小火箭立即提速 300%</div>
        </div>
      </div>
      <div class="sb-cta">一键极速清理并加速</div>
      <div class="sb-tip">3600 实时防护运行中 · 今日已加速 3 次</div>
    </div>

    <div class="sb-orb" :class="tone" @pointerdown="onDown" title="3600 加速球：点击一键加速">
      <div class="sb-water" :style="{ height: `${pct}%` }"></div>
      <div class="sb-gloss"></div>
      <span class="sb-num">{{ pct }}%</span>
      <span class="sb-tag">3600</span>
    </div>
  </div>
</template>

<style>
.speedball-wrap {
  position: fixed;
  z-index: 95000;
  user-select: none;
}
.sb-orb {
  position: relative;
  width: 62px;
  height: 62px;
  border-radius: 50%;
  overflow: hidden;
  border: 2px solid rgba(255, 255, 255, 0.88);
  background: radial-gradient(circle at 50% 35%, #2b3a2e, #121c15);
  box-shadow:
    0 4px 16px rgba(0, 0, 0, 0.45),
    0 0 12px rgba(68, 224, 92, 0.65);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  animation: sb-pulse 1.5s ease-in-out infinite alternate;
}
.sb-orb.orange {
  box-shadow:
    0 4px 16px rgba(0, 0, 0, 0.45),
    0 0 14px rgba(255, 165, 30, 0.8);
}
.sb-orb.red {
  box-shadow:
    0 4px 16px rgba(0, 0, 0, 0.5),
    0 0 16px rgba(255, 58, 40, 0.9);
}
@keyframes sb-pulse {
  from {
    transform: scale(1);
  }
  to {
    transform: scale(1.05);
  }
}
.sb-water {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(180deg, #56eb66, #1fb837);
  opacity: 0.88;
}
.sb-orb.orange .sb-water {
  background: linear-gradient(180deg, #ffbd42, #e87a10);
}
.sb-orb.red .sb-water {
  background: linear-gradient(180deg, #ff6c54, #d42014);
}
.sb-gloss {
  position: absolute;
  left: 6px;
  right: 6px;
  top: 4px;
  height: 24px;
  border-radius: 50%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.65), transparent);
  pointer-events: none;
}
.sb-num {
  position: relative;
  color: #fff;
  font-size: 13pt;
  font-weight: 700;
  line-height: 16px;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.75);
}
.sb-tag {
  position: relative;
  color: #fff;
  font-size: 7pt;
  opacity: 0.92;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8);
}
.sb-card {
  position: absolute;
  right: 70px;
  bottom: 0;
  width: 246px;
  border-radius: 6px;
  border: 1px solid #1d8a32;
  background: #fff;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.42);
  overflow: hidden;
  animation: fly-in 0.14s ease-out;
}
.sb-card-head {
  padding: 6px 10px;
  background: linear-gradient(180deg, #43ca56, #249e36);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.sb-card-body {
  padding: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.sb-shield-img {
  width: 34px;
  height: 34px;
  object-fit: contain;
  flex: none;
}
.sb-big {
  font-size: 10pt;
  color: #222;
}
.sb-big b {
  color: #d92616;
}
.sb-sub {
  font-size: 8.5pt;
  color: #666;
  margin-top: 2px;
}
.sb-cta {
  margin: 0 10px 8px;
  padding: 6px;
  text-align: center;
  border-radius: 3px;
  background: linear-gradient(180deg, #52d964, #28a63c);
  color: #fff;
  font-weight: 700;
  font-size: 9pt;
}
.sb-tip {
  padding: 4px 10px 7px;
  font-size: 7.5pt;
  color: #8a95a2;
  background: #f6f8fa;
  border-top: 1px solid #e6ebf0;
}
</style>
