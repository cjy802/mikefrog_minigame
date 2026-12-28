<script setup>
import { desk, boot, skipBoot } from '../desktop/store'
import logon from '../assets/logon.jpg'
import AppIcon from './AppIcon.vue'

const ORBS = ['#f35325', '#81bc06', '#05a6f0', '#ffba08']
</script>

<template>
  <div class="boot" :class="desk.phase" tabindex="0" @click="skipBoot" @keydown="skipBoot">
    <!-- 欢迎界面和关机画面用 Win7 登录背景图 -->
    <img v-if="desk.phase === 'logon' || desk.phase === 'shutdown'" class="boot-bg" :src="logon" alt="" draggable="false" />
    <div class="boot-inner">
      <template v-if="desk.phase === 'boot'">
        <div class="boot-orbs">
          <i v-for="(c, i) in ORBS" :key="c" :style="{ background: c, color: c, transform: `rotate(${i * 90}deg) translateY(-24px)` }"></i>
        </div>
        <div class="boot-text">正在启动 Windows</div>
        <div class="boot-copy">© Microsoft Corporation</div>
      </template>

      <template v-else-if="desk.phase === 'logon'">
        <div class="boot-avatar-frame">
          <AppIcon name="user-tile" :size="96" class="boot-avatar" />
        </div>
        <div class="boot-row">
          <div class="spinner"></div>
          <div class="boot-welcome">欢迎</div>
        </div>
      </template>

      <template v-else-if="desk.phase === 'shutdown'">
        <div class="boot-row">
          <div class="spinner"></div>
          <div class="boot-text light">{{ desk.phaseText }}</div>
        </div>
      </template>

      <template v-else>
        <button class="power-btn" title="开机" @click.stop="boot()"><AppIcon name="power" :size="120" /></button>
      </template>
    </div>

    <!-- 经典 Windows 7 登录/关机底部品牌水印 -->
    <div v-if="desk.phase === 'logon' || desk.phase === 'shutdown'" class="boot-brand" aria-hidden="true">
      <svg width="30" height="26" viewBox="0 0 36 32">
        <path d="M2 6.5C7 3.5 12 2.8 16.5 4.2v10.2C12 13 7 13.8 2 16.8z" fill="#f35325" />
        <path d="M18.5 4.7C23 6.2 28 6.8 33 4.2v10.2c-5 2.6-10 2-14.5.5z" fill="#81bc06" />
        <path d="M2 18.8C7 15.8 12 15.2 16.5 16.6v10.2C12 25.4 7 26.2 2 29.2z" fill="#05a6f0" />
        <path d="M18.5 17.1c4.5 1.5 9.5 2.1 14.5-.5v10.2c-5 2.6-10 2-14.5.5z" fill="#ffba08" />
      </svg>
      <span>Windows <b>7</b><sub>旗舰版</sub></span>
    </div>
  </div>
</template>
