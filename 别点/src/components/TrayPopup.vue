<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'
import { desk } from '../desktop/store'
import AppIcon from './AppIcon.vue'

defineProps({ kind: { type: String, required: true } })

const now = ref(new Date())
const timer = setInterval(() => (now.value = new Date()), 1000)
onBeforeUnmount(() => clearInterval(timer))

const p = (n) => String(n).padStart(2, '0')
const DAYS = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
const time = computed(() => `${now.value.getHours()}:${p(now.value.getMinutes())}:${p(now.value.getSeconds())}`)
const date = computed(() => `${now.value.getFullYear()}年${now.value.getMonth() + 1}月${now.value.getDate()}日`)
const weekday = computed(() => DAYS[now.value.getDay()])

// 模拟时钟指针角度
const secDeg = computed(() => now.value.getSeconds() * 6)
const minDeg = computed(() => now.value.getMinutes() * 6 + now.value.getSeconds() * 0.1)
const hourDeg = computed(() => (now.value.getHours() % 12) * 30 + now.value.getMinutes() * 0.5)

// 日历：周一开始，固定 6 行，前后月日期淡灰显示（Win7 默认样式）
const month = ref(now.value.getMonth())
const year = ref(now.value.getFullYear())
const WEEK = ['一', '二', '三', '四', '五', '六', '日']
const cells = computed(() => {
  const lead = (new Date(year.value, month.value, 1).getDay() + 6) % 7
  const prevDays = new Date(year.value, month.value, 0).getDate()
  const days = new Date(year.value, month.value + 1, 0).getDate()
  const isThis = month.value === now.value.getMonth() && year.value === now.value.getFullYear()
  return Array.from({ length: 42 }, (_, i) => {
    const raw = i - lead + 1
    if (raw < 1) return { d: prevDays + raw, out: true, today: false }
    if (raw > days) return { d: raw - days, out: true, today: false }
    return { d: raw, out: false, today: isThis && raw === now.value.getDate() }
  })
})
function shift(n) {
  const d = new Date(year.value, month.value + n, 1)
  year.value = d.getFullYear()
  month.value = d.getMonth()
}
function resetToday() {
  year.value = now.value.getFullYear()
  month.value = now.value.getMonth()
}

// 音量：竖向滑块，按住拖动
const track = ref(null)
function setFromEvent(e) {
  const r = track.value.getBoundingClientRect()
  desk.volume = Math.round(Math.min(1, Math.max(0, 1 - (e.clientY - r.top) / r.height)) * 100)
  desk.muted = false
}
function onVolDown(e) {
  setFromEvent(e)
  const move = (ev) => setFromEvent(ev)
  const up = () => {
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
    window.removeEventListener('pointercancel', up)
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
  window.addEventListener('pointercancel', up)
}
</script>

<template>
  <div class="flyout" :class="'fly-' + kind" @contextmenu.prevent>
    <div class="fly-inner">
      <template v-if="kind === 'clock'">
        <div class="fly-date-link" @click="resetToday">{{ date }}</div>
        <div class="cal-split">
          <div class="cal-col">
            <div class="cal-head">
              <button class="cal-nav prev" title="上个月" @click="shift(-1)"></button>
              <span class="cal-ym">{{ year }}年{{ month + 1 }}月</span>
              <button class="cal-nav next" title="下个月" @click="shift(1)"></button>
            </div>
            <div class="cal-grid">
              <span v-for="w in WEEK" :key="w" class="cal-wk">{{ w }}</span>
              <div v-for="(c, i) in cells" :key="i" class="cal-day" :class="{ out: c.out, today: c.today }">
                {{ c.d }}
              </div>
            </div>
          </div>
          <div class="clk-col">
            <!-- 真实 Windows 7 模拟时钟表盘 -->
            <svg class="analog-clock" width="128" height="128" viewBox="0 0 128 128" aria-hidden="true">
              <defs>
                <linearGradient id="clk-rim" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stop-color="#87a6c4" />
                  <stop offset="0.45" stop-color="#d8e7f5" />
                  <stop offset="0.55" stop-color="#5d7f9f" />
                  <stop offset="1" stop-color="#a8c3dd" />
                </linearGradient>
                <radialGradient id="clk-face" cx="50%" cy="42%" r="58%">
                  <stop offset="0" stop-color="#ffffff" />
                  <stop offset="0.82" stop-color="#f2f6fb" />
                  <stop offset="1" stop-color="#d8e3ef" />
                </radialGradient>
                <linearGradient id="clk-gloss" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0" stop-color="#ffffff" stop-opacity="0.72" />
                  <stop offset="1" stop-color="#ffffff" stop-opacity="0" />
                </linearGradient>
              </defs>
              <circle cx="64" cy="64" r="61" fill="url(#clk-rim)" stroke="#4c6b8a" stroke-width="1.2" />
              <circle cx="64" cy="64" r="55" fill="url(#clk-face)" stroke="#88a2bd" stroke-width="1" />
              <!-- 12 刻度 -->
              <g stroke="#2c435a" stroke-linecap="round">
                <line
                  v-for="i in 12"
                  :key="'h' + i"
                  x1="64"
                  :y1="i % 3 === 0 ? 14 : 15"
                  x2="64"
                  :y2="i % 3 === 0 ? 22 : 19.5"
                  :stroke-width="i % 3 === 0 ? 2.2 : 1.2"
                  :transform="`rotate(${i * 30} 64 64)`"
                />
              </g>
              <g stroke="#92a7bd">
                <line
                  v-for="i in 60"
                  :key="'m' + i"
                  v-show="i % 5 !== 0"
                  x1="64"
                  y1="15"
                  x2="64"
                  y2="17"
                  stroke-width="0.7"
                  :transform="`rotate(${i * 6} 64 64)`"
                />
              </g>
              <!-- 顶部玻璃反光 -->
              <path d="M18 46 A48 48 0 0 1 110 46 Q64 64 18 46 Z" fill="url(#clk-gloss)" />
              <!-- 时针 -->
              <line
                x1="64"
                y1="68"
                x2="64"
                y2="34"
                stroke="#1d2f42"
                stroke-width="3.2"
                stroke-linecap="round"
                :transform="`rotate(${hourDeg} 64 64)`"
              />
              <!-- 分针 -->
              <line
                x1="64"
                y1="70"
                x2="64"
                y2="22"
                stroke="#263c54"
                stroke-width="2.1"
                stroke-linecap="round"
                :transform="`rotate(${minDeg} 64 64)`"
              />
              <!-- 秒针 -->
              <line
                x1="64"
                y1="74"
                x2="64"
                y2="19"
                stroke="#2b84c8"
                stroke-width="1.15"
                stroke-linecap="round"
                :transform="`rotate(${secDeg} 64 64)`"
              />
              <circle cx="64" cy="64" r="3.4" fill="#3a6a99" stroke="#eef6ff" stroke-width="1" />
            </svg>
            <div class="clk-digital">{{ time }}</div>
            <div class="clk-weekday">{{ weekday }}</div>
          </div>
        </div>
        <div class="fly-foot"><span>更改日期和时间设置...</span></div>
      </template>

      <template v-else-if="kind === 'volume'">
        <div class="vol-head">
          <AppIcon name="volume" :size="18" class="vol-top-ico" />
          <span class="vol-val">{{ desk.muted ? 0 : desk.volume }}</span>
        </div>
        <div class="vol-body">
          <div class="vol-slider-wrap">
            <div ref="track" class="vol-track" @pointerdown="onVolDown">
              <div class="vol-fill" :style="{ height: (desk.muted ? 0 : desk.volume) + '%' }"></div>
              <div class="vol-thumb" :style="{ bottom: (desk.muted ? 0 : desk.volume) + '%' }"></div>
            </div>
            <div class="vol-ticks" aria-hidden="true">
              <i v-for="n in 11" :key="n"></i>
            </div>
          </div>
          <button class="vol-mute" :class="{ muted: desk.muted }" title="静音扬声器" @click="desk.muted = !desk.muted">
            <AppIcon :name="desk.muted ? 'volume-muted' : 'volume'" :size="16" />
          </button>
        </div>
        <div class="fly-foot center"><span>合成器</span></div>
      </template>

      <template v-else-if="kind === 'network'">
        <div class="fly-section">当前已连接到:</div>
        <div class="net-item">
          <div class="net-ico-box"><AppIcon name="network" :size="28" /></div>
          <div>
            <div class="net-name">网络</div>
            <div class="fly-sub">Internet 访问</div>
          </div>
        </div>
        <div class="fly-foot"><span>打开网络和共享中心</span></div>
      </template>

      <template v-else>
        <div class="fly-section">未检测到当前问题</div>
        <div class="ac-item">
          <AppIcon name="dlg-info" :size="20" />
          <div>
            <div>操作中心</div>
            <div class="fly-sub">Windows 防火墙和更新运行正常。</div>
          </div>
        </div>
        <div class="fly-foot"><span>打开操作中心</span></div>
      </template>
    </div>
  </div>
</template>
