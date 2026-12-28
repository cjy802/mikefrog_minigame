<script setup>
import { ref, computed, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { desk, closeWindow, activateWindow, ask, showMenu } from '../desktop/store'
import { adwareProcesses, killAdwareProcess } from '../game/engine'
import MenuBar from '../components/MenuBar.vue'
import AppIcon from '../components/AppIcon.vue'

const props = defineProps({ win: Object })
const tab = ref('apps') // apps | procs | perf
const selApp = ref(null)
const selProc = ref(null)
const cpuCanvas = ref(null)
const memCanvas = ref(null)

// 系统进程是摆样子的固定名单
const BASE = [
  ['System Idle Process', 'SYSTEM', 24, '空闲 CPU 百分比'],
  ['System', 'SYSTEM', 272, 'NT Kernel & System'],
  ['smss.exe', 'SYSTEM', 1028, 'Windows 会话管理器'],
  ['csrss.exe', 'SYSTEM', 4300, '客户端服务器运行时进程'],
  ['wininit.exe', 'SYSTEM', 3900, 'Windows 启动应用程序'],
  ['csrss.exe', 'SYSTEM', 4216, '客户端服务器运行时进程'],
  ['winlogon.exe', 'SYSTEM', 5300, 'Windows 登录应用程序'],
  ['services.exe', 'SYSTEM', 7100, '服务和控制器应用'],
  ['lsass.exe', 'SYSTEM', 9400, '本地安全机构进程'],
  ['lsm.exe', 'SYSTEM', 3300, '本地会话管理器服务'],
  ['svchost.exe', 'SYSTEM', 8200, 'Windows 服务主进程'],
  ['svchost.exe', 'NETWORK SERVICE', 4600, 'Windows 服务主进程'],
  ['svchost.exe', 'LOCAL SERVICE', 6100, 'Windows 服务主进程'],
  ['svchost.exe', 'SYSTEM', 11200, 'Windows 服务主进程'],
  ['audiodg.exe', 'LOCAL SERVICE', 18400, 'Windows 音频设备图形隔离'],
  ['dwm.exe', '陈', 48200, '桌面窗口管理器'],
  ['explorer.exe', '陈', 62400, 'Windows 资源管理器'],
  ['taskhost.exe', '陈', 5200, 'Windows 任务的主机进程'],
  ['SearchIndexer.exe', 'SYSTEM', 12400, 'Microsoft Windows Search 索引器'],
].map(([name, user, mem, desc]) => ({ name, user, mem, desc, sys: true }))

const APP_PROC = { explorer: 'explorer.exe', browser: 'iexplore.exe', notepad: 'notepad.exe', taskmgr: 'taskmgr.exe' }
const APP_MEM = { explorer: 31000, browser: 86000, notepad: 5400, taskmgr: 9800 }
const APP_DESC = {
  explorer: 'Windows 资源管理器',
  browser: 'Internet Explorer',
  notepad: '记事本',
  taskmgr: 'Windows 任务管理器',
}

const tasks = computed(() => desk.windows.filter((w) => w.appId !== 'dialog'))
const procs = computed(() => {
  const counts = {}
  for (const w of desk.windows) counts[w.appId] = (counts[w.appId] ?? 0) + 1
  const apps = Object.entries(counts)
    .filter(([id]) => APP_PROC[id])
    .map(([id, n]) => ({ name: APP_PROC[id], user: '陈', mem: APP_MEM[id] * n, desc: APP_DESC[id], app: id }))
  // 明面流氓进程置顶高亮；伪装成系统进程（svchost_helper/explorer_guard/csrss_update）混入正常列表，需靠「描述」列识破！
  const obvious = []
  const disguised = []
  for (const p of adwareProcesses.value) {
    const row = {
      name: p.name,
      user: p.user || '陈',
      mem: p.mem,
      desc: p.desc,
      adware: true,
      disguised: !!p.disguised,
      adwareCpu: p.cpu,
    }
    if (row.disguised) disguised.push(row)
    else obvious.push(row)
  }
  const sysMerged = [...BASE]
  for (const d of disguised) {
    let idx = sysMerged.length - 2
    if (d.name.startsWith('csrss')) idx = sysMerged.findIndex((x) => x.name === 'csrss.exe') + 1
    else if (d.name.startsWith('svchost')) idx = sysMerged.findIndex((x) => x.name === 'svchost.exe') + 2
    else if (d.name.startsWith('explorer')) idx = sysMerged.findIndex((x) => x.name === 'explorer.exe') + 1
    sysMerged.splice(Math.max(1, Math.min(sysMerged.length, idx)), 0, d)
  }
  return [...obvious, ...apps, ...sysMerged]
})
watch(tab, () => {
  selProc.value = null
  if (tab.value === 'perf') {
    nextTick(() => {
      drawGraph(cpuCanvas.value, cpuHist.value, '#00ff00')
      drawGraph(memCanvas.value, memHist.value, '#76ff45')
    })
  }
})
watch(
  () => desk.windows.length,
  () => {
    if (selApp.value != null && !tasks.value.some((w) => w.id === selApp.value)) selApp.value = null
    if (selProc.value != null && selProc.value >= procs.value.length) selProc.value = null
  }
)

const cpuTotal = ref(4)
const memTotal = ref(31)
const cpuHist = ref(Array(64).fill(4))
const memHist = ref(Array(64).fill(31))
const cpu = ref({})
const uptime = ref(193)

// Win7 性能页左侧经典绿色 LED 条格数（16 格）
const LED_ROWS = 16
const cpuLit = computed(() => Math.max(1, Math.round((cpuTotal.value / 100) * LED_ROWS)))
const memLit = computed(() => Math.max(1, Math.round((memTotal.value / 100) * LED_ROWS)))
const memUsedGB = computed(() => ((4.0 * memTotal.value) / 100).toFixed(2))
const memFreeMB = computed(() => Math.round(4096 * (1 - memTotal.value / 100)))
const memCachedMB = computed(() => Math.round(memFreeMB.value * 0.56))

function drawGraph(canvas, data, color) {
  if (!canvas) return
  const dpr = window.devicePixelRatio || 1
  const w = canvas.clientWidth
  const h = canvas.clientHeight
  if (!w || !h) return
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr)
    canvas.height = Math.round(h * dpr)
  }
  const c = canvas.getContext('2d')
  c.setTransform(dpr, 0, 0, dpr, 0, 0)
  c.fillStyle = '#000'
  c.fillRect(0, 0, w, h)
  c.strokeStyle = '#006e00'
  c.lineWidth = 1
  const s = 12
  for (let x = 0.5; x < w; x += s) {
    c.beginPath()
    c.moveTo(x, 0)
    c.lineTo(x, h)
    c.stroke()
  }
  for (let y = h - 0.5; y > 0; y -= s) {
    c.beginPath()
    c.moveTo(0, y)
    c.lineTo(w, y)
    c.stroke()
  }
  c.strokeStyle = color
  c.lineWidth = 1.4
  c.beginPath()
  const step = w / data.length
  data.forEach((v, i) => {
    const x = (i + 1) * step
    const y = h - (v / 100) * (h - 2) - 1
    i ? c.lineTo(x, y) : c.moveTo(x, y)
  })
  c.stroke()
}

function tick() {
  uptime.value++
  const apps = desk.windows.length
  const badCpu = adwareProcesses.value.reduce((s, p) => s + (p.cpu || 15), 0)
  const badMem = adwareProcesses.value.length * 8
  const spike = Math.random() < 0.22 ? 4 + Math.random() * Math.min(40, 5 * apps + 6) : 0
  cpuTotal.value = Math.round(Math.min(99, 2 + Math.random() * 5 + spike + badCpu))
  memTotal.value = Math.round(Math.min(98, 28 + Math.min(34, apps * 2.2) + badMem + Math.random() * 0.6))
  cpuHist.value = [...cpuHist.value.slice(1), cpuTotal.value]
  memHist.value = [...memHist.value.slice(1), memTotal.value]
  const next = {}
  procs.value.forEach((p, i) => {
    if (p.adware) next[i] = Math.max(4, Math.round(p.adwareCpu + (Math.random() * 6 - 3)))
    else next[i] = p.sys ? (Math.random() < 0.3 ? Math.round(Math.random() * 2) : 0) : Math.round(Math.random() * 4)
  })
  cpu.value = next
  nextTick(() => {
    drawGraph(cpuCanvas.value, cpuHist.value, '#00ff00')
    drawGraph(memCanvas.value, memHist.value, '#76ff45')
  })
}

let timer
onMounted(() => {
  tick()
  timer = setInterval(tick, 1000)
})
onBeforeUnmount(() => clearInterval(timer))

const clock = computed(() => {
  const s = uptime.value
  const p = (n) => String(n).padStart(2, '0')
  return `0:${p(Math.floor(s / 3600))}:${p(Math.floor((s % 3600) / 60))}:${p(s % 60)}`
})

const pid = (i) => 412 * (procs.value.length - i) + 36
const memK = (n) => `${n.toLocaleString('en-US')} K`

function endTask() {
  if (selApp.value != null) closeWindow(selApp.value)
}
function switchTo() {
  if (selApp.value != null) activateWindow(selApp.value)
}
async function endProc() {
  const p = procs.value[selProc.value]
  if (!p) return
  if (p.adware) {
    killAdwareProcess(p.name)
    selProc.value = null
    return
  }
  if (p.sys) {
    selProc.value = null
    return
  }
  const ok = await ask({
    title: 'Windows 任务管理器',
    icon: 'warn',
    text: '是否要结束“' + p.name + '”的进程?',
    detail: '结束进程会导致该程序的所有窗口立即关闭，未保存的数据将会丢失。',
    buttons: [
      { label: '结束进程', value: true },
      { label: '取消', value: null },
    ],
  })
  if (!ok) return
  for (const w of desk.windows.filter((w) => w.appId === p.app)) closeWindow(w.id)
}

const menus = computed(() => [
  { label: '文件(F)', items: [{ label: '新建任务(运行...)', disabled: true }, { divider: true }, { label: '退出任务管理器(X)', action: () => closeWindow(props.win.id) }] },
  { label: '选项(O)', items: [{ label: '前端显示(A)', disabled: true }, { label: '使用时最小化(M)', disabled: true }, { label: '最小化时隐藏(H)', disabled: true }] },
  { label: '查看(V)', items: [{ label: '立即刷新(R)', action: tick }] },
  {
    label: '帮助(H)',
    items: [
      {
        label: '关于任务管理器(A)',
        action: () =>
          ask({ title: '关于任务管理器', text: 'Windows 任务管理器', detail: '别点！桌面里的 Windows 7 任务管理器。', buttons: [{ label: '确定', value: true }] }),
      },
    ],
  },
])
</script>

<template>
  <div class="tm">
    <MenuBar :menus="menus" />
    <div class="tabs" role="tablist">
      <button type="button" class="tab" role="tab" :aria-selected="tab === 'apps'" @click="tab = 'apps'">应用程序</button>
      <button type="button" class="tab" role="tab" :aria-selected="tab === 'procs'" @click="tab = 'procs'">进程</button>
      <button type="button" class="tab" role="tab" :aria-selected="tab === 'perf'" @click="tab = 'perf'">性能</button>
    </div>

    <div role="tabpanel" class="tm-panel">
      <!-- 应用程序：真实 Win7 双列表格（任务 + 图标 | 状态） -->
      <template v-if="tab === 'apps'">
        <div class="tm-apps-wrap">
          <table>
            <colgroup>
              <col />
              <col style="width: 96px" />
            </colgroup>
            <thead>
              <tr>
                <th>任务</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="w in tasks"
                :key="w.id"
                :class="{ highlighted: selApp === w.id }"
                @click="selApp = w.id"
                @dblclick="activateWindow(w.id)"
              >
                <td><AppIcon :name="w.icon" :size="16" class="tm-app-ico" />{{ w.title }}</td>
                <td>正在运行</td>
              </tr>
              <tr v-if="!tasks.length">
                <td colspan="2" class="tm-none">没有正在运行的应用程序。</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="tm-btns">
          <button :disabled="selApp == null" @click="endTask">结束任务(E)</button>
          <button :disabled="selApp == null" @click="switchTo">切换至(S)</button>
          <button disabled>新任务(N)...</button>
        </div>
      </template>

      <!-- 进程 -->
      <template v-else-if="tab === 'procs'">
        <div class="tm-procs">
          <table>
            <colgroup>
              <col style="width: 30%" />
              <col style="width: 11%" />
              <col style="width: 9%" />
              <col style="width: 21%" />
              <col style="width: 15%" />
              <col />
            </colgroup>
            <thead>
              <tr>
                <th class="highlighted">映像名称</th>
                <th>PID</th>
                <th>CPU</th>
                <th>内存(专用工作集)</th>
                <th>用户名</th>
                <th>描述</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(p, i) in procs"
                :key="i"
                :class="{ highlighted: selProc === i, 'is-adware': p.adware && !p.disguised }"
                @click="selProc = i"
                @contextmenu.prevent.stop="
                  selProc = i;
                  showMenu($event.clientX, $event.clientY, [
                    { label: '结束进程(E)...', disabled: selProc == null, action: endProc },
                    { divider: true },
                    { label: '属性', disabled: true },
                  ])
                "
              >
                <td>{{ p.name }}</td>
                <td>{{ pid(i) }}</td>
                <td>{{ String(cpu[i] ?? 0).padStart(2, '0') }}</td>
                <td>{{ memK(p.mem) }}</td>
                <td>{{ p.user }}</td>
                <td>{{ p.desc }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="tm-btns">
          <label class="tm-check"><input type="checkbox" disabled /><span>显示所有用户的进程(S)</span></label>
          <span class="tm-spacer"></span>
          <button :disabled="selProc == null" @click="endProc">结束进程(E)</button>
        </div>
      </template>

      <!-- 性能：Win7 标志性黑底绿条 LED 柱状表 + CRT 网格曲线 + 物理内存表 -->
      <template v-else>
        <div class="perf">
          <div class="perf-row">
            <fieldset class="perf-box stat">
              <legend>CPU 使用率</legend>
              <div class="crt-meter">
                <div class="led-bars">
                  <div v-for="n in LED_ROWS" :key="n" class="led-row" :class="{ lit: LED_ROWS - n < cpuLit }">
                    <i></i><i></i>
                  </div>
                </div>
                <div class="crt-val">{{ cpuTotal }}%</div>
              </div>
            </fieldset>
            <fieldset class="perf-box graph">
              <legend>CPU 使用记录</legend>
              <div class="crt-canvas-wrap">
                <canvas ref="cpuCanvas"></canvas>
              </div>
            </fieldset>
          </div>

          <div class="perf-row">
            <fieldset class="perf-box stat">
              <legend>内存</legend>
              <div class="crt-meter">
                <div class="led-bars">
                  <div v-for="n in LED_ROWS" :key="n" class="led-row" :class="{ lit: LED_ROWS - n < memLit }">
                    <i></i><i></i>
                  </div>
                </div>
                <div class="crt-val">{{ memUsedGB }} GB</div>
              </div>
            </fieldset>
            <fieldset class="perf-box graph">
              <legend>物理内存使用记录</legend>
              <div class="crt-canvas-wrap">
                <canvas ref="memCanvas"></canvas>
              </div>
            </fieldset>
          </div>

          <div class="perf-stats-grid">
            <fieldset class="perf-mini">
              <legend>物理内存 (MB)</legend>
              <div class="pm-row"><span>总计</span><b>4096</b></div>
              <div class="pm-row"><span>已缓存</span><b>{{ memCachedMB }}</b></div>
              <div class="pm-row"><span>可用</span><b>{{ memFreeMB }}</b></div>
              <div class="pm-row"><span>空闲</span><b>{{ Math.max(120, memFreeMB - memCachedMB) }}</b></div>
            </fieldset>
            <fieldset class="perf-mini">
              <legend>系统</legend>
              <div class="pm-row"><span>句柄</span><b>{{ 14280 + procs.length * 112 }}</b></div>
              <div class="pm-row"><span>线程</span><b>{{ 418 + procs.length * 6 }}</b></div>
              <div class="pm-row"><span>进程</span><b>{{ procs.length }}</b></div>
              <div class="pm-row"><span>正常运行时间</span><b>{{ clock }}</b></div>
            </fieldset>
          </div>
        </div>
      </template>
    </div>

    <!-- 真实 Win7 凹槽分割状态栏 -->
    <div class="tm-status">
      <span>进程: {{ procs.length }}</span>
      <span>CPU 使用率: {{ cpuTotal }}%</span>
      <span>物理内存: {{ memTotal }}%</span>
    </div>
  </div>
</template>

<style>
.tm {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: #f0f0f0;
}
/* Win7 SysTabControl32 标签页 */
.win7 .tabs {
  flex: none;
  display: flex;
  align-items: flex-end;
  margin: 6px 8px 0;
  padding-left: 2px;
}
.win7 .tabs .tab {
  position: relative;
  z-index: 0;
  flex: none;
  width: auto;
  height: 21px;
  min-width: 0;
  min-height: 0;
  margin: 0 1px 0 0;
  padding: 0 10px;
  border: 1px solid #898c95;
  border-bottom: 0;
  border-radius: 2px 2px 0 0;
  background: linear-gradient(180deg, #f3f3f3 0%, #ebebeb 48%, #dddddd 52%, #cfcfcf 100%);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8);
  color: #000;
  font: 9pt var(--w7-font);
}
.win7 .tabs .tab::before,
.win7 .tabs .tab::after {
  content: none;
}
.win7 .tabs .tab:hover:not([aria-selected='true']) {
  background: linear-gradient(180deg, #eaf6fd 0%, #d9f0fc 48%, #bee6fd 52%, #a7d9f5 100%);
  border-color: #3c7fb1;
}
.win7 .tabs .tab[aria-selected='true'] {
  z-index: 3;
  height: 23px;
  margin-bottom: -1px;
  padding: 0 11px 1px;
  background: #ffffff;
  border-color: #898c95;
  box-shadow: none;
}
.tm [role='tabpanel'] {
  flex: 1 1 auto;
  min-height: 0;
  margin: 0 8px 6px;
  padding: 9px;
  background: #fff;
  border: 1px solid #898c95;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.tm-apps-wrap,
.tm-procs {
  flex: 1 1 auto;
  min-height: 0;
  overflow: auto;
  border: 1px solid #828790;
  background: #fff;
}
.tm-apps-wrap table,
.tm-procs table {
  width: 100%;
  border: 0;
}
.tm-apps-wrap table > tbody > tr > td,
.tm-procs table > tbody > tr > td {
  height: 20px;
  padding: 1px 7px;
  border-right: 0;
}
.tm-apps-wrap tbody tr.highlighted,
.tm-procs tbody tr.highlighted {
  background: #3399ff;
  color: #fff;
  border-color: transparent;
}
.tm-procs tbody tr.is-adware:not(.highlighted) {
  background: #fff1ee;
  color: #b51f10;
  font-weight: 600;
}
.tm-app-ico {
  margin: 0 6px -3px 0;
}
.tm-none {
  color: #838383;
  padding: 8px;
}
.tm-btns {
  flex: none;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
  padding-top: 9px;
}
.tm-btns button {
  min-width: 82px;
}
.tm-spacer {
  flex: 1;
}
.tm-check {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #666;
  font-size: 9pt;
}
.tm-check input[type='checkbox'] {
  appearance: auto;
  -webkit-appearance: auto;
  opacity: 1;
  width: 13px;
  height: 13px;
}

/* 性能页 */
.perf {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: #f0f0f0;
  margin: -9px;
  padding: 8px 9px;
}
.perf-row {
  flex: 1 1 0;
  min-height: 92px;
  display: flex;
  gap: 8px;
}
.win7 .perf-box {
  margin: 0;
  padding: 4px 7px 7px;
  border: 1px solid #d5dfe5;
  border-radius: 3px;
  box-shadow: inset 0 0 0 1px #fff;
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.win7 .perf-box legend {
  padding: 0 3px;
  color: #0046d5;
  font-size: 8.5pt;
}
.perf-box.stat {
  flex: none;
  width: 96px;
}
.perf-box.graph {
  flex: 1 1 auto;
  min-width: 0;
}
.crt-meter {
  flex: 1;
  min-height: 0;
  background: #000;
  border: 1px solid;
  border-color: #696969 #fff #fff #696969;
  box-shadow: inset 1px 1px 0 #333;
  padding: 6px 8px 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
}
.led-bars {
  flex: 1;
  width: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 1.5px;
  padding: 0 6px;
  box-sizing: border-box;
}
.led-row {
  flex: 1;
  display: flex;
  gap: 3px;
}
.led-row i {
  flex: 1;
  background: #005800;
}
.led-row.lit i {
  background: #00ff00;
  box-shadow: 0 0 3px rgba(0, 255, 0, 0.55);
}
.crt-val {
  flex: none;
  margin-top: 4px;
  font: 9.5pt/12px 'Segoe UI', Tahoma, sans-serif;
  color: #00ff00;
  letter-spacing: 0.3px;
}
.crt-canvas-wrap {
  flex: 1;
  min-height: 0;
  border: 1px solid;
  border-color: #696969 #fff #fff #696969;
  background: #000;
  display: flex;
}
.crt-canvas-wrap canvas {
  flex: 1;
  min-height: 0;
  width: 100%;
  display: block;
}
.perf-stats-grid {
  flex: none;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.win7 .perf-mini {
  margin: 0;
  padding: 4px 8px 6px;
  border: 1px solid #d5dfe5;
  border-radius: 3px;
  box-shadow: inset 0 0 0 1px #fff;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.win7 .perf-mini legend {
  padding: 0 3px;
  color: #0046d5;
  font-size: 8.5pt;
}
.pm-row {
  display: flex;
  justify-content: space-between;
  font-size: 8.5pt;
  color: #222;
}
.pm-row b {
  font-weight: 400;
}

/* Win7 任务管理器凹槽状态栏 */
.tm-status {
  flex: none;
  height: 22px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  background: #f0f0f0;
  border-top: 1px solid #d7d7d7;
  box-shadow: inset 0 1px 0 #fff;
  color: #222;
  font-size: 8.5pt;
}
.tm-status span {
  flex: 1;
  height: 100%;
  padding: 0 8px;
  display: flex;
  align-items: center;
  border-right: 1px solid #cfcfcf;
  box-shadow: inset -1px 0 0 #fff;
  white-space: nowrap;
}
.tm-status span:last-child {
  border-right: 0;
  box-shadow: none;
}
</style>
