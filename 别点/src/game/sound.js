import { desk } from '../desktop/store'

// 纯 Web Audio API 合成轻量复古 Windows 7 与广告弹窗音效，实时联动任务栏音量与静音状态。
let ctx = null

function getCtx() {
  if (typeof window === 'undefined') return null
  try {
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext
      if (!AudioCtx) return null
      ctx = new AudioCtx()
    }
    if (ctx.state === 'suspended') ctx.resume().catch(() => {})
    return ctx
  } catch {
    return null
  }
}

function vol(scale = 1) {
  if (desk.muted) return 0
  return Math.max(0, Math.min(1, (desk.volume / 100) * 0.28 * scale))
}

function tone(c, { freq = 440, freqEnd = null, type = 'sine', start = 0, dur = 0.18, gain = 1, attack = 0.008 }) {
  try {
    const gVal = vol(gain)
    if (gVal <= 0.001) return
    const t0 = c.currentTime + start
    const osc = c.createOscillator()
    const g = c.createGain()
    osc.type = type
    osc.frequency.setValueAtTime(freq, t0)
    if (freqEnd != null) osc.frequency.exponentialRampToValueAtTime(Math.max(20, freqEnd), t0 + dur)
    g.gain.setValueAtTime(0.0001, t0)
    g.gain.linearRampToValueAtTime(gVal, t0 + attack)
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur)
    osc.connect(g)
    g.connect(c.destination)
    osc.start(t0)
    osc.stop(t0 + dur + 0.02)
  } catch {
    // 忽略浏览器音频策略限制，绝不阻塞游戏交互
  }
}

// Win7 风格通透和弦开机音
export function playStartup() {
  const c = getCtx()
  if (!c) return
  const notes = [
    { freq: 392.0, start: 0.0, dur: 0.55, gain: 0.65 }, // G4
    { freq: 587.33, start: 0.14, dur: 0.6, gain: 0.7 }, // D5
    { freq: 493.88, start: 0.3, dur: 0.65, gain: 0.7 }, // B4
    { freq: 783.99, start: 0.48, dur: 1.05, gain: 0.8 }, // G5
    { freq: 987.77, start: 0.5, dur: 0.95, gain: 0.45 }, // B5
  ]
  for (const n of notes) tone(c, { ...n, type: 'triangle', attack: 0.02 })
}

// Win7 经典清脆提醒“叮”
export function playDing() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 1046.5, start: 0, dur: 0.35, gain: 0.7, type: 'sine' })
  tone(c, { freq: 1567.98, start: 0.02, dur: 0.38, gain: 0.38, type: 'triangle' })
}

// Win7 托盘气泡提示音
export function playBalloon() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 620, freqEnd: 920, start: 0, dur: 0.09, gain: 0.5, type: 'sine' })
  tone(c, { freq: 980, start: 0.08, dur: 0.14, gain: 0.45, type: 'sine' })
}

// 中招 / 错误警示低沉双音（Win7 Critical Stop 质感）
export function playError() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 210, freqEnd: 175, start: 0, dur: 0.24, gain: 1.0, type: 'sawtooth' })
  tone(c, { freq: 155, freqEnd: 130, start: 0.02, dur: 0.28, gain: 0.85, type: 'triangle' })
}

// 流氓弹窗冒出来时的魔性提示音
export function playAdPop() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 380, freqEnd: 740, start: 0, dur: 0.11, gain: 0.65, type: 'square' })
  tone(c, { freq: 880, freqEnd: 660, start: 0.1, dur: 0.12, gain: 0.55, type: 'triangle' })
}

// 一刀999 / 屠龙宝刀 / 抽奖红包魔性金币音效
export function playCoin999() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 987.77, start: 0, dur: 0.09, gain: 0.8, type: 'square' })
  tone(c, { freq: 1318.51, start: 0.08, dur: 0.12, gain: 0.8, type: 'square' })
  tone(c, { freq: 1567.98, start: 0.17, dur: 0.26, gain: 0.75, type: 'square' })
}

// 顺利完成工作任务 / 成功躲过关键陷阱
export function playTaskDone() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 523.25, start: 0, dur: 0.16, gain: 0.7, type: 'triangle' })
  tone(c, { freq: 659.25, start: 0.12, dur: 0.18, gain: 0.72, type: 'triangle' })
  tone(c, { freq: 783.99, start: 0.24, dur: 0.36, gain: 0.8, type: 'sine' })
}

// 任务管理器强杀流氓进程爽感音效
export function playKillProc() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 860, freqEnd: 220, start: 0, dur: 0.15, gain: 0.75, type: 'sawtooth' })
  tone(c, { freq: 1180, start: 0.12, dur: 0.14, gain: 0.55, type: 'sine' })
}

// 成功关闭流氓弹窗的轻快“嗒”声
export function playDodge() {
  const c = getCtx()
  if (!c) return
  tone(c, { freq: 720, freqEnd: 960, start: 0, dur: 0.07, gain: 0.4, type: 'sine' })
}

// Win7 蓝屏死机卡音爆震声
export function playBsod() {
  const c = getCtx()
  if (!c) return
  for (let i = 0; i < 6; i++) {
    tone(c, { freq: 115 + (i % 2) * 18, start: i * 0.08, dur: 0.075, gain: 1.0, type: 'sawtooth', attack: 0.002 })
  }
  tone(c, { freq: 72, freqEnd: 54, start: 0.48, dur: 0.65, gain: 0.9, type: 'sawtooth' })
}

// Win7 经典下降和弦关机音
export function playShutdown() {
  const c = getCtx()
  if (!c) return
  const notes = [
    { freq: 783.99, start: 0.0, dur: 0.35, gain: 0.65 },
    { freq: 659.25, start: 0.18, dur: 0.35, gain: 0.65 },
    { freq: 587.33, start: 0.36, dur: 0.4, gain: 0.65 },
    { freq: 392.0, start: 0.56, dur: 0.85, gain: 0.72 },
  ]
  for (const n of notes) tone(c, { ...n, type: 'triangle', attack: 0.015 })
}
