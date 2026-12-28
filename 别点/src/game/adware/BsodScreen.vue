<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { finishBsodToReport } from '../engine'

const dump = ref(0)
let timer = null

onMounted(() => {
  timer = setInterval(() => {
    dump.value = Math.min(100, dump.value + 7 + Math.floor(Math.random() * 9))
    if (dump.value >= 100) {
      clearInterval(timer)
      setTimeout(() => finishBsodToReport(), 900)
    }
  }, 240)
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <div class="bsod" @click="finishBsodToReport" @contextmenu.prevent>
    <pre class="bsod-text">A problem has been detected and Windows has been shut down to prevent damage
to your computer.

ADWARE_OVERLOAD_QUANJIATONG_EXCEPTION

If this is the first time you've seen this Stop error screen,
restart your computer. If this screen appears again, follow
these steps:

Stop clicking every flashing green "HIGH SPEED DOWNLOAD" button and
close "YIDAO_999.EXE" via Task Manager before your RAM melts.

If problems continue, disable 3600guard.exe, 3600tray.exe and 23456Helper.exe
before attempting to work another 9-to-6 shift.

Technical information:

*** STOP: 0x00000999 (0x3600SAFE, 0x23456HAO, 0x00099999, 0xDEADBEEF)

*** yidao999.sys - Address FFFFF88004A99999 base at FFFFF88004A00000

Collecting data for crash dump ...
Initializing disk for crash dump ...
Beginning dump of physical memory.
Dumping physical memory to disk:  {{ dump }}%

(点击屏幕任意位置查看今日下班体检报告)</pre>
  </div>
</template>

<style>
.bsod {
  position: fixed;
  inset: 0;
  z-index: 300000;
  background: #0000aa;
  color: #ffffff;
  padding: 26px 42px;
  box-sizing: border-box;
  overflow: hidden;
  user-select: none;
}
.bsod-text {
  margin: 0;
  font: 13.5px/20px 'Lucida Console', 'Consolas', 'Courier New', monospace;
  white-space: pre-wrap;
  color: #f0f0ff;
}
</style>
