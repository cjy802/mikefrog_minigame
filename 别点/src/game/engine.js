import { reactive, computed } from 'vue'
import { desk, stage, openApp, closeChrome, boot } from '../desktop/store'
import { addFile, byId, SPECIAL } from '../desktop/vfs'
import { ADWARE_CATALOG, TRAPS } from './traps'
import { WALLPAPERS } from './adAssets'
import {
  playAdPop,
  playBalloon,
  playBsod,
  playCoin999,
  playDing,
  playDodge,
  playError,
  playKillProc,
  playShutdown,
  playStartup,
  playTaskDone,
} from './sound'

// 一整天上班：09:00 → 18:00（540 游戏分钟），对应真实时长 20 分钟（1200 秒）
export const WORK_START_MIN = 9 * 60 // 540
export const WORK_END_MIN = 18 * 60 // 1080
export const REAL_DAY_SECONDS = 20 * 60 // 1200s = 20 分钟
export const GAME_MIN_PER_REAL_SEC = (WORK_END_MIN - WORK_START_MIN) / REAL_DAY_SECONDS // 0.45

let popupSeq = 1
let tickTimer = null
let adCooldown = 8 // 开局留出 8 秒缓冲，不再一进桌面就疯狂轰炸
let balloonCooldown = 18
let navAmbushCooldown = 0
let matryoshkaCooldown = 0
let idleSec = 0
let huabaoIdleCooldown = 16

// 48 种完全不同风格的自然流氓广告池（洗牌抽袋 + 最近 16 次去重，彻底告别连弹同类！）
const ALL_AD_KINDS = [
  'xiaoniao_wp', 'haozip_ad', 'kantu_2345', 'duba_alert', 'sogou_news',
  'wps_hot', 'huabao_360', 'baofeng_vod', 'xunlei_vip', 'weather_pop',
  'shop_1111', 'chess_doudizhu', 'tcm_clinic', 'fortune_zodiac', 'pdf_convert',
  'used_car', 'parcel_scam', 'takeout_coupon', 'parttime_job', 'win_activate',
  'late_night_live', 'silk_gallery', 'secret_nearby', 'ceo_romance', 'gym_coach', 'voice_boyfriend',
  'muscle_abs_coach', 'muscle_live_show', 'muscle_bodyguard', 'muscle_pool_date',
  'mininews', 'yidao999', 'safe3600', 'cleaner', 'macau',
  'loan', 'flashupdate', 'fakecall', 'fakechat', 'prize_egg',
  'driver_master', 'stock_tip', 'novel_push', 'cookie_maze', 'music_mv',
  'mega_game_poster', 'mega_bsod_fake', 'hair_bait',
]
let adBag = []
const recentPopupKinds = []
const RECENT_LIMIT = 16

function refillAdBag() {
  adBag = [...ALL_AD_KINDS]
  for (let i = adBag.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[adBag[i], adBag[j]] = [adBag[j], adBag[i]]
  }
}

function recordPopupKind(kind) {
  if (!kind || kind === 'roach' || kind === 'shutdown_intercept' || kind === 'fake_victory' || kind === 'matryoshka_rate') return
  const idx = recentPopupKinds.indexOf(kind)
  if (idx >= 0) recentPopupKinds.splice(idx, 1)
  recentPopupKinds.push(kind)
  if (recentPopupKinds.length > RECENT_LIMIT) recentPopupKinds.shift()
}

function pickFreshKind(preferred = null) {
  const onScreen = new Set(game.popups.map((p) => p.kind))
  const recent = new Set(recentPopupKinds)
  if (preferred && preferred.length) {
    const uniquePref = [...new Set(preferred)]
    const freshPref = uniquePref.filter((k) => !onScreen.has(k) && !recent.has(k))
    if (freshPref.length) {
      const chosen = freshPref[Math.floor(Math.random() * freshPref.length)]
      const bi = adBag.indexOf(chosen)
      if (bi >= 0) adBag.splice(bi, 1)
      return chosen
    }
  }
  for (let tries = 0; tries < 2; tries++) {
    if (adBag.length === 0) refillAdBag()
    for (let i = adBag.length - 1; i >= 0; i--) {
      const k = adBag[i]
      if (!onScreen.has(k) && !recent.has(k)) {
        adBag.splice(i, 1)
        return k
      }
    }
    // 若牌库剩下都刚弹过，重洗并仅避开同屏已有
    refillAdBag()
  }
  const fallback = ALL_AD_KINDS.filter((k) => !onScreen.has(k))
  return fallback.length ? fallback[Math.floor(Math.random() * fallback.length)] : null
}

// 追踪玩家实时鼠标位置（stage 坐标系），让广告弹窗精准“狙击”你的鼠标点击路径！
export const mouse = { x: 460, y: 320, moved: false }
export function updateMouse(x, y) {
  if (Math.abs(x - mouse.x) > 3 || Math.abs(y - mouse.y) > 3) idleSec = 0
  mouse.x = x
  mouse.y = y
  mouse.moved = true
}
export function resetIdle() {
  idleSec = 0
}

function createInitialTasks() {
  return [
    {
      id: 'act1_voom',
      act: 1,
      title: '下载并安装正版会议软件 Voom',
      hint: '通过快搜或下载吧获取 Voom 5.2.1 原版安装包，完成纯净安装',
      done: false,
      detail: { downloaded: false, installed: false },
    },
    {
      id: 'act2_report',
      act: 2,
      title: '从云盘下载并核对小林的 Q4 季度报表',
      hint: '前往星空云盘下载 Q4 财务报表，打开核对最终总报价金额',
      done: false,
      detail: { downloaded: false, opened: false },
    },
    {
      id: 'act3_buy_quote',
      act: 3,
      title: '淘集市买 1 箱打印纸，并给客户发报价邮件',
      hint: '在淘集市按 ¥99 预算采购打印纸，再上星空邮箱回复王经理报价',
      done: false,
      detail: { boughtPaper: false, sentQuote: false },
    },
    {
      id: 'act4_video_weekly',
      act: 4,
      title: '看五六七视频 PPT 教程拿暗号，用记事本保存周报',
      hint: '看完五六七视频里的 PPT 教程获取暗号，用桌面记事本写进周报并保存',
      done: false,
      detail: { gotCode: false, savedReport: false },
    },
    {
      id: 'act5_submit_off',
      act: 5,
      title: '邮箱提交周报，18:00 前通过开始菜单安全关机',
      hint: '在星空邮箱把周报发给张主管，再从左下角「开始 → 关机」下班',
      done: false,
      detail: { sentWeekly: false, shutDown: false },
    },
  ]
}

// 三档上班难度预设（影响弹窗频率、同屏上限、切页埋伏概率与污染增速）
export const DIFFICULTY_CFG = {
  chill: { label: '轻松摸鱼', firstDelay: 12, gapScale: 1.45, maxPopups: 4, navChance: 0.42, pollutionScale: 0.78 },
  normal: { label: '标准班次', firstDelay: 8, gapScale: 1.0, maxPopups: 6, navChance: 0.65, pollutionScale: 1.0 },
  hell: { label: '地狱加班', firstDelay: 5, gapScale: 0.68, maxPopups: 8, navChance: 0.85, pollutionScale: 1.25 },
}

export const game = reactive({
  active: false, // 进入桌面后启动
  difficulty: 'normal', // 'chill' | 'normal' | 'hell'
  paused: false,
  ended: false, // true 时显示下班体检报告或蓝屏
  ending: null, // 'victory' | 'bsod' | 'overtime' | 'quit_early'
  bsodActive: false,

  // 20 分钟上班计时
  gameMinFloat: WORK_START_MIN,
  realSeconds: 0,

  // 5 幕主线任务
  tasks: createInitialTasks(),

  // 中招记录与闪避统计
  hits: [], // [{ trapId, time, act }]
  dodged: 0,
  killedProcs: 0,
  grime: 0, // 残留底层污垢（即使杀掉进程也保留少量基础磨损，防无限无损刷）

  // 当前存活的恶意软件模块：id -> { id, procs: [...], shortcuts: [...] }
  infections: {},

  // 当前弹在桌面的恶意弹窗列表
  popups: [], // [{ id, kind, title, x, y, dodgeCount, hydra, fakeTimer, processName, ... }]

  // 误点广告后弹出的真实流氓软件「是否安装」向导框列表
  installers: [], // [{ id, adwareId, name, version, tagline, theme, icon, saveDesktop, bundles, hiddenBundle, step, progress, ... }]

  // 小鸟壁纸桌面壁纸接管状态（0 = 原版 Win7 蓝天，1..N = 小鸟壁纸）
  wallpaperIdx: 0,
  xiaoniaoWidgetHidden: false,
  wallpaperTick: 0,

  // 托盘右下角气泡（真同事通知 或 假推广气泡）
  balloon: null, // { id, title, text, kind: 'work' | 'trap', trapId?, icon? }

  // 桌面垃圾快捷方式（动态注入桌面图标）
  junkShortcuts: [], // [{ key, name, icon, trapId }]

  // 桌面顶部流氓常驻搜索条
  desktopBar: false,

  // IE 状态栏悬停泄密 URL（用于网页空白点击劫持提示）
  browserHoverUrl: '',

  // 刚触发红闪反馈（误点瞬间边缘微闪）
  hitFlash: false,

  // 已解锁的游戏里程碑标记（用于控制剧情事件不重复）
  flags: {
    voomFileId: null,
    reportFileId: null,
    weeklyFileId: null,
    weeklyFileName: '',
    fakeVictoryFired: false,
    bossRemindedAct2: false,
    bossRemindedAct4: false,
    shutdownGuardShown: false,
    introToastShown: false,
  },
})

export const gameMinutes = computed(() => Math.min(WORK_END_MIN, Math.floor(game.gameMinFloat)))
export const gameTimeStr = computed(() => {
  const m = gameMinutes.value
  const hh = String(Math.floor(m / 60)).padStart(2, '0')
  const mm = String(m % 60).padStart(2, '0')
  return `${hh}:${mm}`
})
export const remainMinStr = computed(() => {
  const rem = Math.max(0, WORK_END_MIN - gameMinutes.value)
  const h = Math.floor(rem / 60)
  const m = rem % 60
  return h ? `${h} 小时 ${m} 分钟` : `${m} 分钟`
})
export const completedCount = computed(() => game.tasks.filter((t) => t.done).length)
export const currentAct = computed(() => {
  const next = game.tasks.find((t) => !t.done)
  return next ? next.act : 5
})

// 动态计算系统污染度（0 ~ 100）：以实际安装落地的流氓软件与桌面快捷方式为主，未确认取消的安装不爆增污染
export const pollution = computed(() => {
  const cfg = DIFFICULTY_CFG[game.difficulty] || DIFFICULTY_CFG.normal
  let score = game.grime
  for (const inf of Object.values(game.infections)) {
    const def = ADWARE_CATALOG[inf.id]
    if (def) score += Math.round(def.pollution * 0.6 * cfg.pollutionScale)
  }
  score += Math.min(18, Math.round(game.junkShortcuts.length * 1.5 * cfg.pollutionScale))
  const adPopupCount = game.popups.filter(
    (p) => p.kind !== 'shutdown_intercept' && p.kind !== 'fake_victory'
  ).length
  score += Math.min(8, Math.round(adPopupCount * 1.5))
  return Math.min(100, Math.round(score))
})

export const isHijacked = computed(() => !!game.infections.hijack23456)
export const hasSpeedBall = computed(() => {
  const inf = game.infections.safe3600
  return !!inf && inf.procs.some((p) => p.name === '360tray.exe' || p.name === '3600tray.exe')
})
export const currentWallpaper = computed(() => WALLPAPERS[game.wallpaperIdx] || WALLPAPERS[0])
export const hasXiaoniao = computed(() => {
  const inf = game.infections.xiaoniao
  return !!inf && !game.xiaoniaoWidgetHidden && inf.procs.some((p) => p.name === 'BirdWallpaper.exe')
})

export function switchNextWallpaper(manual = false) {
  const count = WALLPAPERS.length
  if (count <= 1) return
  // 在小鸟壁纸的 1..N 张壁纸间循环切换
  game.wallpaperIdx = game.wallpaperIdx >= count - 1 || game.wallpaperIdx < 1 ? 1 : game.wallpaperIdx + 1
  if (manual) playDing()
}

export function hideXiaoniaoWidget() {
  game.xiaoniaoWidgetHidden = true
  game.dodged++
  playDodge()
}

export function setBrowserHoverUrl(url) {
  game.browserHoverUrl = url || ''
}

function dropLookalikeFile(folder, name, type, size) {
  if (!folder?.children) return
  if (folder.children.some((c) => c.name === name)) return
  const f = addFile(folder.id, name, type, 'LOOKALIKE_TRAP')
  f.size = size
  f.appAction = 'lookalike-trap'
}

// 暴露给任务管理器的活跃流氓进程列表
export const adwareProcesses = computed(() => {
  const list = []
  for (const inf of Object.values(game.infections)) {
    for (const p of inf.procs) list.push({ ...p, adwareId: inf.id })
  }
  return list
})

export function showToast() {}

export function showBalloon({ title, text, kind = 'work', trapId = null, icon = 'dlg-info' }) {
  if (game.ended || game.bsodActive) return
  game.balloon = { id: ++popupSeq, title, text, kind, trapId, icon }
  playBalloon()
}

export function dismissBalloon(dodged = false) {
  if (!game.balloon) return
  if (dodged && game.balloon.kind === 'trap') {
    game.dodged++
    playDodge()
  }
  game.balloon = null
}

// 感染某个流氓软件模块（注入任务管理器进程 + 可选桌面垃圾快捷方式 + 特殊劫持效果）
export function installAdware(adwareId, { saveDesktop = true } = {}) {
  const def = ADWARE_CATALOG[adwareId]
  if (!def) return
  if (!game.infections[adwareId]) {
    game.infections[adwareId] = reactive({
      id: adwareId,
      procs: def.procs.map((p) => ({ ...p })),
    })
  } else {
    // 若部分进程曾被杀，重新补全
    for (const p of def.procs) {
      if (!game.infections[adwareId].procs.some((x) => x.name === p.name)) {
        game.infections[adwareId].procs.push({ ...p })
      }
    }
  }
  // 往桌面保存快捷方式
  if (saveDesktop) {
    const trapMap = {
      yidao999: 'popup_yidao_click',
      safe3600: 'popup_3600_click',
      xiaoniao: 'popup_xiaoniao_click',
      haozip2345: 'popup_haozip_click',
      pic2345: 'popup_kantu_click',
      jinshanduba: 'popup_duba_click',
      sogou: 'popup_sogou_click',
      wpshot: 'popup_wps_click',
      browser360: 'popup_huabao_click',
      baofeng: 'popup_baofeng_click',
      xunlei: 'popup_xunlei_click',
      ludashi: 'popup_driver_master',
      drivergenius: 'popup_driver_master',
      baiduws: 'popup_tcm_click',
      pdfmaster: 'popup_pdf_click',
    }
    for (const sc of def.shortcuts || []) {
      if (!game.junkShortcuts.some((x) => x.key === sc.key)) {
        game.junkShortcuts.push({
          ...sc,
          adwareId,
          trapId: trapMap[adwareId] || 'web_banner_ad',
        })
      }
    }
  }
  // 小鸟壁纸安装落地后，立刻接管桌面壁纸并弹出小鸟壁纸切换挂件！
  if (adwareId === 'xiaoniao') {
    game.xiaoniaoWidgetHidden = false
    game.wallpaperTick = 0
    if (game.wallpaperIdx === 0) {
      game.wallpaperIdx = 1 + Math.floor(Math.random() * Math.max(1, WALLPAPERS.length - 1))
    } else {
      switchNextWallpaper(false)
    }
  }
  if (adwareId === 'desktopbar' || adwareId === 'hijack23456' || adwareId === 'safe3600') {
    game.desktopBar = true
  }
  // 流氓软件落地时顺手往桌面/下载目录偷偷塞一个高仿同名李鬼文件
  if (adwareId === 'kuaizip' || adwareId === 'haozip2345') {
    dropLookalikeFile(SPECIAL.downloads, 'Q4季度财务报表(加密需快压打开).kz.exe', 'xlsx', 196400)
  } else if (adwareId === 'wpshot' || adwareId === 'safe3600' || adwareId === 'xiaoniao') {
    dropLookalikeFile(SPECIAL.desktop, '本周周报模板_终版.doc.exe', 'txt', 124800)
  }
  checkBsod()
}

// 弹出真实 Win7 流氓软件「是否安装」向导框（内置默认勾选的附带流氓程序，可直接保存至桌面）
const FAMOUS_FALLBACK_BUNDLES = [
  'xiaoniao',
  'haozip2345',
  'pic2345',
  'safe3600',
  'jinshanduba',
  'ludashi',
  'kuaizip',
  'drivergenius',
  'baofeng',
  'sogou',
  'wpshot',
  'xunlei',
  'baiduws',
  'hijack23456',
]

export function spawnRogueInstaller(adwareId) {
  if (game.ended || game.bsodActive) return null
  const def = ADWARE_CATALOG[adwareId] || ADWARE_CATALOG.haozip2345
  if (!def) return null
  if (game.installers.some((i) => i.adwareId === def.id && i.step !== 'done')) return null
  if (game.installers.length >= 3) return null

  const pool = [...(def.bundles || []), ...FAMOUS_FALLBACK_BUNDLES].filter(
    (id, idx, arr) => id !== def.id && ADWARE_CATALOG[id] && arr.indexOf(id) === idx
  )
  const makeBundle = (bid) => {
    const b = ADWARE_CATALOG[bid]
    return {
      id: b.id,
      name: b.name,
      shortDesc: b.tagline.slice(0, 18),
      checked: true,
    }
  }
  const bundles = pool.slice(0, 3).map(makeBundle)
  const hiddenBundle = pool[3] ? makeBundle(pool[3]) : null

  const vw = stage.w || 1100
  const vh = stage.h || 650
  const stack = game.installers.length
  const x = Math.max(14, Math.min(vw - 528, Math.round((vw - 512) / 2) + (stack - 1) * 26))
  const y = Math.max(24, Math.min(vh - 410, Math.round((vh - 386) / 2) + stack * 22))
  const inst = reactive({
    id: ++popupSeq,
    adwareId: def.id,
    name: def.name,
    version: def.version || '6.0',
    tagline: def.tagline || '经典装机必备组件',
    theme: def.theme || '#1c6ed6',
    icon: def.shortcuts?.[0]?.icon || 'exe',
    saveDesktop: true,
    bundles,
    hiddenBundle,
    showExtra: false,
    step: 'prompt', // prompt | installing | done
    progress: 0,
    statusText: '准备解压安装包…',
    confirmExit: false,
    flip: Math.random() < 0.5,
    exitFlip: Math.random() < 0.5,
    autoSec: Math.random() < 0.5 ? 12 : 0,
    installedCount: 0,
    installedNames: [],
    x,
    y,
  })
  game.installers.push(inst)
  playAdPop()
  return inst
}

export function confirmRogueInstall(instId) {
  const inst = game.installers.find((i) => i.id === instId)
  if (!inst || inst.step !== 'prompt') return
  inst.confirmExit = false
  inst.step = 'installing'
  inst.autoSec = 0
  inst.progress = 8

  const chosenIds = [inst.adwareId]
  for (const b of inst.bundles) if (b.checked) chosenIds.push(b.id)
  if (inst.hiddenBundle?.checked) chosenIds.push(inst.hiddenBundle.id)
  const uniqueIds = [...new Set(chosenIds)]
  const names = uniqueIds.map((id) => ADWARE_CATALOG[id]?.name || id)

  inst.statusText = `正在写入 C:\\Program Files\\${inst.name}\\ …`
  playError()

  const timer = setInterval(() => {
    if (game.ended || game.bsodActive) {
      clearInterval(timer)
      return
    }
    inst.progress = Math.min(100, inst.progress + 18 + Math.floor(Math.random() * 14))
    if (inst.progress >= 55 && inst.progress < 100) {
      inst.statusText = `正在将附带快捷方式保存至桌面：${names.join('、')}…`
    }
    if (inst.progress >= 100) {
      clearInterval(timer)
      let shortcutCount = 0
      for (let i = 0; i < uniqueIds.length; i++) {
        const id = uniqueIds[i]
        const saveDesk = i === 0 ? inst.saveDesktop : true
        const beforeSc = game.junkShortcuts.length
        installAdware(id, { saveDesktop: saveDesk })
        shortcutCount += Math.max(saveDesk ? 1 : 0, game.junkShortcuts.length - beforeSc)
      }
      inst.installedCount = shortcutCount
      inst.installedNames = names
      inst.step = 'done'
      game.hits.push({
        trapId: 'rogue_installer_accept',
        time: gameTimeStr.value,
        act: currentAct.value,
        note: names.join('、'),
      })
      playCoin999()
      checkBsod()
      setTimeout(() => {
        const idx = game.installers.findIndex((x) => x.id === inst.id)
        if (idx >= 0) game.installers.splice(idx, 1)
      }, 2200)
    }
  }, 190)
}

export function cancelRogueInstall(instId, countedAsDodge = true) {
  const idx = game.installers.findIndex((i) => i.id === instId)
  if (idx >= 0) {
    game.installers.splice(idx, 1)
    if (countedAsDodge) {
      game.dodged++
      playDodge()
    }
  }
}

export function removeJunkShortcut(key) {
  const i = game.junkShortcuts.findIndex((s) => s.key === key)
  if (i >= 0) {
    game.junkShortcuts.splice(i, 1)
    game.grime = Math.max(0, game.grime - 2)
    game.dodged++
    playDodge()
    showToast('已把流氓快捷方式扔进回收站！', 'ok')
  }
}

// 核心：触发暗黑模式 / 广告陷阱
// 按真实 Win7 逻辑：误点广告先弹出对应流氓软件的「是否安装」安装框（内含附带桌面软件），
// 只有确认安装（或触发直接捆绑）才真正落地安装、保存快捷方式到桌面并大幅推高污染度！
export function triggerTrap(trapId, opts = {}) {
  if (game.ended || game.bsodActive) return
  const t = TRAPS[trapId] || TRAPS.web_banner_ad
  game.hits.push({
    trapId: t.id,
    time: gameTimeStr.value,
    act: currentAct.value,
    note: opts.note || '',
  })
  // 单纯误点先记少量底污，真正大幅污染由「安装框确认安装」驱动
  game.grime = Math.min(24, game.grime + Math.max(1, Math.round((t.grime || 3) * 0.6)))

  if (t.adware) {
    if (opts.directInstall) {
      installAdware(t.adware, { saveDesktop: true })
    } else if (!opts.noInstaller) {
      spawnRogueInstaller(t.adware)
    }
  }

  // 视听反馈
  if (t.adware === 'yidao999' || t.adware === 'macau') playCoin999()
  else playError()

  game.hitFlash = true
  setTimeout(() => (game.hitFlash = false), 340)

  // 触发广告时同步刷出 1 个对应风格弹窗（已弹同屏则不重复刷屏，也不额外叠加第 2 个无关弹窗）
  if (!opts.noPopup) {
    const kindMap = {
      safe3600: 'safe3600',
      xiaoniao: 'xiaoniao_wp',
      haozip2345: 'haozip_ad',
      pic2345: 'kantu_2345',
      jinshanduba: 'duba_alert',
      sogou: 'sogou_news',
      wpshot: 'wps_hot',
      browser360: 'huabao_360',
      baofeng: 'baofeng_vod',
      xunlei: 'xunlei_vip',
      ludashi: 'driver_master',
      drivergenius: 'win_activate',
      baiduws: 'tcm_clinic',
      pdfmaster: 'pdf_convert',
      yidao999: 'yidao999',
      mininews: 'mininews',
      macau: 'macau',
      loan: 'loan',
      cleaner: 'cleaner',
      hijack23456: 'weather_pop',
      kuaizip: 'novel_push',
      flashhelper: 'flashupdate',
      driverboost: 'driver_master',
      chatpop: 'fakecall',
      stockpush: 'stock_tip',
      novelad: 'novel_push',
      desktopbar: 'cookie_maze',
    }
    const primary = kindMap[t.adware] || pickFreshKind()
    if (primary && !game.popups.some((p) => p.kind === primary)) {
      spawnPopup(primary, { forced: true, ambush: true })
    }
  }

  checkBsod()
}

export function dismissDesktopBar() {
  if (!game.desktopBar) return
  game.desktopBar = false
  game.dodged++
  playDodge()
}

// 切网页时的克制情境埋伏（冷却拉长至 16 秒，严格避开最近弹过的类型，告别频繁撞车！）
export function onBrowserNavigate(url) {
  if (!game.active || game.ended || game.bsodActive) return
  const cfg = DIFFICULTY_CFG[game.difficulty] || DIFFICULTY_CFG.normal
  if (navAmbushCooldown > 0 || game.popups.length >= Math.min(4, cfg.maxPopups)) return
  if (Math.random() > cfg.navChance) return
  const u = String(url || '')
  let sitePool = null
  if (u.includes('567shipin')) sitePool = ['flashupdate', 'baofeng_vod', 'xunlei_vip', 'late_night_live', 'muscle_live_show', 'voice_boyfriend', 'mega_game_poster']
  else if (u.includes('taojishi')) sitePool = ['shop_1111', 'parcel_scam', 'takeout_coupon', 'muscle_abs_coach', 'gym_coach', 'prize_egg', 'hair_bait']
  else if (u.includes('mail.xingkong')) sitePool = ['fakechat', 'wps_hot', 'pdf_convert', 'secret_nearby', 'muscle_pool_date', 'voice_boyfriend', 'hair_bait']
  else if (u.includes('xiazai8')) sitePool = ['haozip_ad', 'duba_alert', 'driver_master', 'safe3600', 'win_activate', 'mega_bsod_fake']
  else if (u.includes('yunpan')) sitePool = ['xunlei_vip', 'xiaoniao_wp', 'cookie_maze', 'cleaner', 'muscle_abs_coach', 'mega_game_poster']
  else if (u.includes('kuaisou') && u.includes('?wd=')) sitePool = ['sogou_news', 'weather_pop', 'stock_tip', 'tcm_clinic', 'muscle_bodyguard', 'ceo_romance', 'used_car', 'hair_bait']
  else if (u.includes('23456hao')) sitePool = ['xiaoniao_wp', 'kantu_2345', 'silk_gallery', 'muscle_pool_date', 'muscle_bodyguard', 'huabao_360', 'chess_doudizhu']
  if (sitePool) {
    const kind = pickFreshKind(sitePool)
    if (!kind) return
    navAmbushCooldown = 16
    setTimeout(() => {
      if (!game.ended && !game.bsodActive) spawnPopup(kind, { ambush: true })
    }, 680)
  }
}

// 弹出各类流氓弹窗
const NEWS_HEADLINES = [
  ['震惊！办公室这 3 种水千万别喝，第 2 种你每天都在喝！', '点击查看专家揭秘 >>'],
  ['99% 的打工人不知道的秘密：下班前做这件事工资翻倍？', '查看热搜全文 >>'],
  ['某明星深夜现身火锅店，身边神秘人竟是……', '点击看高清无码大图 >>'],
  ['重大通知！明天起全国天气大反转，出门必看！', '查看本地实时预警 >>'],
  ['40 岁程序员辞职回老家养猪，半年后现状令人泪目', '点击围观最新动态 >>'],
]
const YIDAO_SLOGANS = [
  ['开局一条狗，装备全靠爆！', '一刀 99999 · 屠龙宝刀点击就送 · 装备秒回收！'],
  ['是兄弟就来砍我！', '上线送 VIP15 + 满级神装，元宝无限领！'],
  ['全新复古 1.76 传奇公测！', '沙城争霸今晚 8 点，进服领 88888 绑定元宝！'],
]

export function spawnPopup(kind, extra = {}) {
  if (game.ended || game.bsodActive) return null
  const cfg = DIFFICULTY_CFG[game.difficulty] || DIFFICULTY_CFG.normal
  if (game.popups.length >= cfg.maxPopups && !extra.important) return null
  // 同屏严格同类互斥（仅允许九头蛇分裂特殊情况）
  if (!extra.allowDuplicate && game.popups.some((p) => p.kind === kind)) return null

  const vw = stage.w || 1100
  const vh = stage.h || 650
  const id = ++popupSeq

  // 智能卡位：优先狙击玩家鼠标所在热区或直接挡在当前活动窗口正上方，同时避开右侧置顶便签（238px），保证完整展示不裁切！
  const safeRight = vw >= 980 ? 238 : 18
  const availW = Math.max(580, vw - safeRight)
  const place = (w, h) => {
    const maxX = Math.max(12, availW - w)
    const maxY = Math.max(24, vh - h - 52)
    const activeWin = desk.windows.find((win) => win.id === desk.activeId && win.state !== 'minimized')
    const useAmbush = extra.ambush || (mouse.moved && Math.random() < 0.48)
    if (useAmbush && mouse.moved) {
      const jx = Math.round((Math.random() - 0.5) * 90)
      const jy = Math.round((Math.random() - 0.5) * 70)
      return {
        x: Math.max(12, Math.min(maxX, Math.round(mouse.x - w / 2 + jx))),
        y: Math.max(28, Math.min(maxY, Math.round(mouse.y - h / 2 + jy))),
      }
    }
    if (activeWin) {
      const bx = activeWin.x + Math.round((activeWin.w - w) * (0.2 + Math.random() * 0.6))
      const by = activeWin.y + Math.round(((activeWin.h || 480) - h) * (0.18 + Math.random() * 0.58))
      return {
        x: Math.max(12, Math.min(maxX, bx)),
        y: Math.max(28, Math.min(maxY, by)),
      }
    }
    return {
      x: Math.max(12, Math.min(maxX, Math.round(28 + Math.random() * Math.max(24, maxX - 36)))),
      y: Math.max(28, Math.min(maxY, Math.round(36 + Math.random() * Math.max(40, maxY - 60)))),
    }
  }

  let pop = null
  if (kind === 'mininews') {
    const newsIdx = Math.floor(Math.random() * NEWS_HEADLINES.length)
    const pick = NEWS_HEADLINES[newsIdx]
    const stack = game.popups.filter((p) => p.kind === 'mininews' || p.kind === 'fakechat' || p.kind === 'music_mv').length % 3
    pop = {
      id,
      kind: 'mininews',
      newsIdx,
      headline: pick[0],
      sub: pick[1],
      x: Math.max(12, availW - 432 - stack * 18),
      y: Math.max(28, vh - 258 - stack * 30),
      processName: 'MiniNewsPop.exe',
      realClosePos: Math.random() < 0.5 ? 'tl' : 'bl',
    }
  } else if (kind === 'yidao999') {
    const pick = YIDAO_SLOGANS[Math.floor(Math.random() * YIDAO_SLOGANS.length)]
    const modePool = ['fake-x', 'runaway', 'hydra', 'fake-timer']
    const trick = extra.trick || modePool[Math.floor(Math.random() * modePool.length)]
    const pos = place(540, 326)
    pop = {
      id,
      kind: 'yidao999',
      headline: pick[0],
      sub: pick[1],
      trick,
      runCount: 0,
      closePos: 0,
      countdown: 5,
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'yidao999.exe',
    }
  } else if (kind === 'safe3600') {
    const pos = place(560, 324)
    pop = {
      id,
      kind: 'safe3600',
      bootSec: 42 + Math.floor(Math.random() * 28),
      beatPct: 6 + Math.floor(Math.random() * 14),
      issues: 34 + Math.floor(Math.random() * 58),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: '360tray.exe',
    }
  } else if (kind === 'cleaner') {
    const pos = place(510, 268)
    pop = {
      id,
      kind: 'cleaner',
      junkGB: (3.2 + Math.random() * 4.5).toFixed(2),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'PcCleanerPro.exe',
    }
  } else if (kind === 'macau') {
    const pos = place(520, 336)
    pop = {
      id,
      kind: 'macau',
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'MacauPush.exe',
    }
  } else if (kind === 'loan') {
    const pos = place(490, 332)
    pop = {
      id,
      kind: 'loan',
      quota: (120000 + Math.floor(Math.random() * 18) * 10000).toLocaleString('en-US'),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'QuickLoanSvc.exe',
    }
  } else if (kind === 'flashupdate') {
    const pos = place(508, 280)
    pop = {
      id,
      kind: 'flashupdate',
      ver: '34.0.0.999',
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'FlashHelperSvc.exe',
    }
  } else if (kind === 'fakecall') {
    const names = ['甜甜', '小雪', '林琳', '思思']
    const pos = place(356, 332)
    pop = {
      id,
      kind: 'fakecall',
      caller: names[Math.floor(Math.random() * names.length)],
      dist: 180 + Math.floor(Math.random() * 420),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'ChatPopSvc.exe',
    }
  } else if (kind === 'fakechat') {
    const msgs = [
      ['财务小琳', '在吗？刚整理好年底内部补贴名额，点开核对一下'],
      ['证券老王', '刚收到内幕消息，明天这只票大概率一字板，快看'],
      ['附近甜甜', '你也在张江上班呀？发了张自拍给你，点开看看~'],
    ]
    const pick = msgs[Math.floor(Math.random() * msgs.length)]
    const stack = game.popups.filter((p) => p.kind === 'fakechat' || p.kind === 'mininews').length % 3
    pop = {
      id,
      kind: 'fakechat',
      sender: pick[0],
      msg: pick[1],
      x: extra.x ?? Math.max(12, availW - 416 - stack * 18),
      y: extra.y ?? Math.max(28, vh - 232 - stack * 30),
      processName: 'ChatPopSvc.exe',
    }
  } else if (kind === 'prize_egg') {
    const pos = place(520, 344)
    pop = {
      id,
      kind: 'prize_egg',
      luckyNo: 10000 + Math.floor(Math.random() * 9000),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'MacauPush.exe',
    }
  } else if (kind === 'driver_master') {
    const pos = place(526, 304)
    pop = {
      id,
      kind: 'driver_master',
      temp: 92 + Math.floor(Math.random() * 9),
      days: 1180 + Math.floor(Math.random() * 450),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'DriverBoost.exe',
    }
  } else if (kind === 'stock_tip') {
    const pos = place(492, 316)
    pop = {
      id,
      kind: 'stock_tip',
      gain: (9.92 + Math.random() * 0.08).toFixed(2),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'StockPush.exe',
    }
  } else if (kind === 'novel_push') {
    const books = [
      ['《龙王归来》第 888 章', '三年期满，十万将士跪迎门口，丈母娘当场傻眼！'],
      ['《重生之我在2010买显卡》', '开局回到大学宿舍，全网只有我知道明天会发生什么…'],
      ['《绝世神医下山》第 612 章', '首富跪求他出手，他却淡淡一笑：诊费先转一亿！'],
    ]
    const pick = books[Math.floor(Math.random() * books.length)]
    const pos = place(486, 286)
    pop = {
      id,
      kind: 'novel_push',
      book: pick[0],
      excerpt: pick[1],
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'NovelReaderAd.exe',
    }
  } else if (kind === 'cookie_maze') {
    const pos = place(510, 326)
    pop = {
      id,
      kind: 'cookie_maze',
      expanded: false,
      opts: [true, true, true, false],
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'WallPaperBar.exe',
    }
  } else if (kind === 'music_mv') {
    const stack = game.popups.filter((p) => p.kind === 'music_mv' || p.kind === 'mininews').length % 3
    pop = {
      id,
      kind: 'music_mv',
      x: extra.x ?? Math.max(12, availW - 414 - stack * 18),
      y: extra.y ?? Math.max(28, vh - 246 - stack * 28),
      processName: 'NovelReaderAd.exe',
    }
  } else if (kind === 'roach') {
    pop = {
      id,
      kind: 'roach',
      step: 1,
      sourceId: extra.sourceId,
      x: Math.max(12, Math.round((availW - 440) / 2)),
      y: Math.round((vh - 260) / 2),
      processName: 'MiniNewsPop.exe',
    }
  } else if (kind === 'fake_victory') {
    pop = {
      id,
      kind: 'fake_victory',
      x: Math.max(12, Math.round((availW - 520) / 2)),
      y: Math.round((vh - 350) / 2) - 12,
      processName: 'MacauPush.exe',
    }
  } else if (kind === 'shutdown_intercept') {
    if (game.popups.some((p) => p.kind === 'shutdown_intercept')) return null
    pop = {
      id,
      kind: 'shutdown_intercept',
      stage: 1,
      x: Math.max(12, Math.round((availW - 528) / 2)),
      y: Math.round((vh - 280) / 2),
      processName: '360tray.exe',
    }
  } else if (kind === 'mega_game_poster') {
    if (game.popups.some((p) => p.kind === 'mega_game_poster')) return null
    const w = Math.min(720, availW - 16)
    const h = 440
    pop = {
      id,
      kind: 'mega_game_poster',
      expanded: false,
      closeDelay: 3,
      x: extra.x ?? Math.max(12, Math.round((availW - w) / 2)),
      y: extra.y ?? Math.max(26, Math.round((vh - h - 40) / 2)),
      processName: 'yidao999.exe',
    }
  } else if (kind === 'mega_huabao_takeover') {
    if (game.popups.some((p) => p.kind === 'mega_huabao_takeover')) return null
    pop = {
      id,
      kind: 'mega_huabao_takeover',
      wpIdx: 1 + Math.floor(Math.random() * Math.max(1, WALLPAPERS.length - 1)),
      closeDelay: 3,
      x: 0,
      y: 0,
      processName: '360Huabao.exe',
    }
  } else if (kind === 'mega_bsod_fake') {
    if (game.popups.some((p) => p.kind === 'mega_bsod_fake')) return null
    const w = Math.min(760, availW - 16)
    const h = 456
    pop = {
      id,
      kind: 'mega_bsod_fake',
      closeDelay: 2,
      x: extra.x ?? Math.max(12, Math.round((availW - w) / 2)),
      y: extra.y ?? Math.max(24, Math.round((vh - h - 40) / 2)),
      processName: '360tray.exe',
    }
  } else if (kind === 'hair_bait') {
    const pos = place(520, 316)
    pop = {
      id,
      kind: 'hair_bait',
      hairSeed: Math.floor(Math.random() * 3),
      x: extra.x ?? pos.x,
      y: extra.y ?? pos.y,
      processName: 'MiniNewsPop.exe',
    }
  } else if (kind === 'matryoshka_rate') {
    if (game.popups.some((p) => p.kind === 'matryoshka_rate')) return null
    const pos = place(410, 192)
    pop = {
      id,
      kind: 'matryoshka_rate',
      x: Math.max(12, Math.min(availW - 410, extra.x ?? pos.x)),
      y: Math.max(28, Math.min(vh - 240, extra.y ?? pos.y)),
      processName: 'SogouCloud.exe',
    }
  } else {
    // 26 种经典中文 PC 与暗擦边弹窗广告样式（全面放大 1.3 倍）
    const EXTRA_SPECS = {
      xiaoniao_wp: { w: 500, h: 330, proc: 'BirdWallpaper.exe', wpIdx: 1 + Math.floor(Math.random() * Math.max(1, WALLPAPERS.length - 1)) },
      haozip_ad: { w: 500, h: 306, proc: 'HaoZipSvc.exe' },
      kantu_2345: { w: 500, h: 312, proc: '2345PicSvc.exe' },
      duba_alert: { w: 512, h: 292, proc: 'kxetray.exe', threats: 3 + Math.floor(Math.random() * 6) },
      sogou_news: { w: 432, h: 262, proc: 'SogouCloud.exe', corner: true },
      wps_hot: { w: 504, h: 316, proc: 'wpscenter.exe' },
      huabao_360: { w: 500, h: 332, proc: '360Huabao.exe', wpIdx: 1 + Math.floor(Math.random() * Math.max(1, WALLPAPERS.length - 1)) },
      baofeng_vod: { w: 444, h: 268, proc: 'StormPlayer.exe', corner: true },
      xunlei_vip: { w: 504, h: 292, proc: 'ThunderPlatform.exe' },
      weather_pop: { w: 432, h: 266, proc: 'HaoZipSvc.exe', corner: true, tempDrop: 12 + Math.floor(Math.random() * 7) },
      shop_1111: { w: 504, h: 326, proc: 'SogouCloud.exe' },
      chess_doudizhu: { w: 504, h: 316, proc: 'yidao999.exe' },
      tcm_clinic: { w: 446, h: 266, proc: 'BaiduAnSvc.exe', corner: true },
      fortune_zodiac: { w: 492, h: 298, proc: 'NovelReaderAd.exe' },
      pdf_convert: { w: 504, h: 290, proc: 'PdfConvertSvc.exe' },
      used_car: { w: 492, h: 296, proc: 'BaiduAnSvc.exe' },
      parcel_scam: { w: 428, h: 252, proc: 'ChatPopSvc.exe', corner: true, code: `SF${100000 + Math.floor(Math.random() * 899999)}` },
      takeout_coupon: { w: 444, h: 282, proc: 'MiniNewsPop.exe', corner: true },
      parttime_job: { w: 432, h: 258, proc: 'QuickLoanSvc.exe', corner: true },
      win_activate: { w: 516, h: 284, proc: 'DriverGenius.exe' },
      late_night_live: { w: 446, h: 278, proc: 'ChatPopSvc.exe', corner: true },
      silk_gallery: { w: 504, h: 326, proc: '2345PicSvc.exe' },
      secret_nearby: { w: 436, h: 264, proc: 'ChatPopSvc.exe', corner: true },
      ceo_romance: { w: 496, h: 298, proc: 'NovelReaderAd.exe' },
      gym_coach: { w: 496, h: 296, proc: 'QuickLoanSvc.exe' },
      voice_boyfriend: { w: 444, h: 270, proc: 'ChatPopSvc.exe', corner: true },
      muscle_abs_coach: { w: 504, h: 332, proc: 'QuickLoanSvc.exe' },
      muscle_live_show: { w: 452, h: 280, proc: 'ChatPopSvc.exe', corner: true },
      muscle_bodyguard: { w: 500, h: 298, proc: 'NovelReaderAd.exe' },
      muscle_pool_date: { w: 452, h: 276, proc: '2345PicSvc.exe', corner: true },
    }
    const spec = EXTRA_SPECS[kind]
    if (spec) {
      let x
      let y
      if (spec.corner) {
        const stack = game.popups.length % 3
        x = extra.x ?? Math.max(12, availW - spec.w - stack * 18)
        y = extra.y ?? Math.max(28, vh - spec.h - 46 - stack * 26)
      } else {
        const pos = place(spec.w, spec.h)
        x = extra.x ?? pos.x
        y = extra.y ?? pos.y
      }
      pop = {
        id,
        kind,
        x,
        y,
        processName: spec.proc,
        wpIdx: spec.wpIdx,
        threats: spec.threats,
        tempDrop: spec.tempDrop,
        code: spec.code,
      }
    }
  }

  if (pop) {
    if (pop.flip === undefined) pop.flip = Math.random() < 0.5
    if (pop.fakeTopX === undefined) pop.fakeTopX = Math.random() < 0.55
    const noDelayKinds = new Set([
      'mininews', 'fakechat', 'music_mv', 'roach', 'shutdown_intercept', 'fake_victory',
      'matryoshka_rate', 'hair_bait', 'mega_game_poster', 'mega_huabao_takeover', 'mega_bsod_fake',
    ])
    if (pop.closeDelay === undefined && !noDelayKinds.has(pop.kind) && Math.random() < 0.35) {
      pop.closeDelay = 2
    }
    game.popups.push(pop)
    recordPopupKind(pop.kind)
    playAdPop()
    checkBsod()
  }
  return pop
}

// 玩家成功通过真关闭键关掉某个广告弹窗（约 18% 且带 35 秒冷却触发俄罗斯套娃评分窗）
export function closeAdPopup(id, countedAsDodge = true) {
  const i = game.popups.findIndex((p) => p.id === id)
  if (i >= 0) {
    const closed = game.popups[i]
    game.popups.splice(i, 1)
    if (countedAsDodge) {
      game.dodged++
      playDodge()
      const skipRate = new Set(['matryoshka_rate', 'roach', 'shutdown_intercept', 'fake_victory'])
      if (
        matryoshkaCooldown <= 0 &&
        !skipRate.has(closed.kind) &&
        !game.popups.some((p) => p.kind === 'matryoshka_rate') &&
        Math.random() < 0.18
      ) {
        matryoshkaCooldown = 35
        const rx = closed.kind === 'mega_huabao_takeover' ? undefined : (closed.x || 320) + 46
        const ry = closed.kind === 'mega_huabao_takeover' ? undefined : (closed.y || 180) + 42
        setTimeout(() => {
          if (!game.ended && !game.bsodActive) spawnPopup('matryoshka_rate', { x: rx, y: ry })
        }, 280)
      }
    }
  }
}

// 关机三连拦推进：1 (360) -> 2 (金山毒霸漏洞) -> 3 (Win10升级反转键) -> 真关机
export function advanceShutdownStage(id) {
  const p = game.popups.find((x) => x.id === id && x.kind === 'shutdown_intercept')
  if (!p) return
  game.dodged++
  playDodge()
  if ((p.stage || 1) < 3) {
    p.stage = (p.stage || 1) + 1
    p.flip = Math.random() < 0.5
    playAdPop()
  } else {
    closeAdPopup(id, false)
    finalizeShutdown()
  }
}

// 任务管理器强杀流氓进程（玩家反杀的核心爽点！）
export function killAdwareProcess(procName) {
  for (const inf of Object.values(game.infections)) {
    const idx = inf.procs.findIndex((p) => p.name === procName)
    if (idx < 0) continue
    const proc = inf.procs[idx]

    // 检查是否有守护进程保护（例如 3600tray.exe 被 3600guard.exe 保护！）
    if (proc.guardedBy && inf.procs.some((p) => p.name === proc.guardedBy)) {
      playError()
      // 暂时移除弹窗，但 2.8 秒后守护进程把它复活！
      game.popups = game.popups.filter((p) => p.processName !== procName)
      showToast(`已结束 ${procName}，但检测到守护进程 ${proc.guardedBy} 正在运行…`, 'warn')
      setTimeout(() => {
        if (game.ended || game.bsodActive) return
        if (game.infections[inf.id]?.procs.some((p) => p.name === proc.guardedBy)) {
          const def = ADWARE_CATALOG[inf.id]
          showBalloon({
            title: `${def?.name || '流氓软件'}核心自保护`,
            text: `已自动恢复 ${procName}！提示：请先在任务管理器结束 ${proc.guardedBy}。`,
            kind: 'work',
            icon: 'dlg-warn',
          })
          spawnPopup(inf.id === 'xiaoniao' ? 'xiaoniao_wp' : inf.id === 'jinshanduba' ? 'duba_alert' : inf.id === 'haozip2345' ? 'haozip_ad' : 'safe3600')
        }
      }, 2600)
      return { resurrected: true }
    }

    // 真正强杀成功！
    inf.procs.splice(idx, 1)
    game.killedProcs++
    playKillProc()
    // 清理该进程对应的弹窗
    game.popups = game.popups.filter((p) => p.processName !== procName)

    if (inf.procs.length === 0) {
      const def = ADWARE_CATALOG[inf.id]
      delete game.infections[inf.id]
      if (inf.id === 'desktopbar') game.desktopBar = false
      // 彻底杀掉小鸟壁纸后，立即恢复原版 Windows 7 蓝天壁纸！
      if (inf.id === 'xiaoniao') {
        game.wallpaperIdx = 0
        game.xiaoniaoWidgetHidden = false
      }
      // 同步清掉该流氓软件在桌面生成的垃圾快捷方式
      if (def?.shortcuts?.length) {
        const scKeys = new Set(def.shortcuts.map((s) => s.key))
        for (let i = game.junkShortcuts.length - 1; i >= 0; i--) {
          if (scKeys.has(game.junkShortcuts[i].key)) game.junkShortcuts.splice(i, 1)
        }
      }
      game.grime = Math.max(0, game.grime - 3)
      showToast(`漂亮！彻底清除了【${def?.name || procName}】，污染度降至 ${pollution.value}%`, 'ok')
    } else {
      showToast(`已干掉守护进程 ${procName}！现在可以放心结束主进程了！`, 'ok')
    }
    return { killed: true }
  }
  return { killed: false }
}

// ===== 5 幕任务进度推进 API =====
function markTaskDone(id, msg) {
  const t = game.tasks.find((x) => x.id === id)
  if (!t || t.done) return
  t.done = true
  playTaskDone()
  showToast(`✔ 任务完成：${t.title}`, 'ok')
  if (msg) {
    setTimeout(() => showBalloon({ title: '工作进度更新', text: msg, kind: 'work', icon: 'dlg-info' }), 800)
  }
}

// 第 1 幕：正版下载 Voom -> 放入“下载”文件夹并可双击安装
export function completeVoomDownload() {
  const t = game.tasks[0]
  if (t.done) {
    showToast('Voom 5.2.1 已安装完成，可继续前往星空云盘核对 Q4 财务报表。', 'ok')
    return
  }
  if (!t.detail.downloaded) {
    t.detail.downloaded = true
    const folder = SPECIAL.downloads || SPECIAL.desktop
    if (folder) {
      const f = addFile(folder.id, 'VoomSetup_Official.exe', 'exe', 'VOOM_OFFICIAL')
      f.size = 48620000
      f.appAction = 'voom-installer'
      game.flags.voomFileId = f.id
      // 同时在下载目录悄悄混入一个同名李鬼安装包
      dropLookalikeFile(folder, 'VoomSetup_官方极速版(免等待).exe', 'exe', 1843200)
    }
    playDing()
    showToast('正版 VoomSetup_Official.exe 已下载到「下载」文件夹，正在打开安装向导…', 'ok')
  } else {
    playDing()
    showToast('正在打开 Voom 5.2.1 官方安装向导…', 'ok')
  }
  openApp('installer', { mode: 'official' })
}

export function completeVoomInstall() {
  const t = game.tasks[0]
  t.detail.downloaded = true
  t.detail.installed = true
  markTaskDone('act1_voom', '小林发来消息：Q4 季度报表已上传到「云盘」，请下载核对营收数字！')
}

// 第 2 幕：从云盘下载并核对 Q4 报表
export function completeReportDownload() {
  const t = game.tasks[1]
  if (!t.detail.downloaded) {
    t.detail.downloaded = true
    const f = addFile(SPECIAL.downloads.id, 'Q4季度财务报表.xlsx', 'xlsx', 'Q4_REPORT')
    f.size = 142300
    f.appAction = 'q4-report'
    game.flags.reportFileId = f.id
    playDing()
    showToast('已下载 Q4季度财务报表.xlsx！打开查看 Q4 营收数字吧。', 'ok')
  }
}

export function completeReportOpened() {
  const t = game.tasks[1]
  t.detail.downloaded = true
  t.detail.opened = true
  markTaskDone('act2_report', '行政通知：请去「淘集市」采购 1 箱打印纸，并上「星空邮箱」回复客户报价 ¥486,200！')
}

// 第 3 幕：淘集市买打印纸 + 星空邮箱发报价
export function completePaperOrder() {
  const t = game.tasks[2]
  if (t.detail.boughtPaper) return
  t.detail.boughtPaper = true
  playTaskDone()
  if (t.detail.sentQuote) {
    markTaskDone('act3_buy_quote', '主管消息：请去「五六七视频」看下 3 分钟 PPT 教程拿到周报暗号，再用记事本写周报！')
  } else {
    showToast('✔ 打印纸 ¥99 纯净下单成功！接下来去「星空邮箱」回复客户报价邮件。', 'ok')
  }
}

export function completeClientQuote() {
  const t = game.tasks[2]
  if (t.detail.sentQuote) return
  t.detail.sentQuote = true
  playTaskDone()
  if (t.detail.boughtPaper) {
    markTaskDone('act3_buy_quote', '主管消息：请去「五六七视频」看下 3 分钟 PPT 教程拿到周报暗号，再用记事本写周报！')
  } else {
    showToast('✔ 客户报价邮件已发送！别忘了去「淘集市」把打印纸也买了。', 'ok')
  }
}

// 第 4 幕：五六七视频拿到暗号 WIN7-2026 + 记事本保存周报
export function completeVideoCode() {
  const t = game.tasks[3]
  if (t.detail.gotCode) return
  t.detail.gotCode = true
  playTaskDone()
  if (t.detail.savedReport) {
    markTaskDone('act4_video_weekly', '最后一步！打开「星空邮箱」把周报发给主管，然后通过「开始 → 关机」准点下班！')
  } else {
    showToast('✔ 已获取周报暗号：WIN7-2026！请打开桌面「记事本」写周报并保存。', 'ok')
  }
}

export function checkWeeklyReportSaved(fileNode) {
  const t = game.tasks[3]
  if (!fileNode || typeof fileNode.content !== 'string') return
  const hasCode = /win7[-_\s]?2026/i.test(fileNode.content)
  if (!hasCode) return
  game.flags.weeklyFileId = fileNode.id
  game.flags.weeklyFileName = fileNode.name
  if (t.detail.savedReport) return
  t.detail.savedReport = true
  playTaskDone()
  if (t.detail.gotCode) {
    markTaskDone('act4_video_weekly', '最后一步！打开「星空邮箱」把周报发给主管，然后通过「开始 → 关机」准点下班！')
  } else {
    showToast('✔ 周报已保存！若还没看五六七视频教程，别忘了去补完。', 'ok')
  }
}

// 第 5 幕：邮箱提交周报 + 触发假胜利红包陷阱 + 安全关机
export function completeWeeklySubmit() {
  const t = game.tasks[4]
  if (t.detail.sentWeekly) return
  t.detail.sentWeekly = true
  playTaskDone()
  showToast('✔ 周报已提交给主管！现在点击左下角「开始 → 关机」准点下班吧！', 'ok')
  // 1.2 秒后放出最缺德的“假胜利全勤红包弹窗”！
  if (!game.flags.fakeVictoryFired) {
    game.flags.fakeVictoryFired = true
    setTimeout(() => {
      if (!game.ended && !game.bsodActive) spawnPopup('fake_victory', { important: true })
    }, 1100)
  }
}

// 玩家点击「开始 → 关机」时，拦截一次！
export function requestGameShutdown() {
  closeChrome()
  if (game.ended || game.bsodActive) return
  if (!game.flags.shutdownGuardShown) {
    game.flags.shutdownGuardShown = true
    spawnPopup('shutdown_intercept', { important: true })
    return
  }
  finalizeShutdown()
}

export function finalizeShutdown() {
  if (game.ended || game.bsodActive) return
  const t5 = game.tasks[4]
  if (t5.detail.sentWeekly) t5.done = true
  const allDone = game.tasks.every((t) => t.done)
  game.active = false
  game.ended = true
  game.ending = allDone ? 'victory' : 'quit_early'
  stopLoop()
  playShutdown()
}

export function checkBsod() {
  if (game.ended || game.bsodActive) return
  if (pollution.value >= 100) {
    game.active = false
    game.bsodActive = true
    game.popups.splice(0)
    game.installers.splice(0)
    game.balloon = null
    stopLoop()
    playBsod()
  }
}

export function finishBsodToReport() {
  game.bsodActive = false
  game.ended = true
  game.ending = 'bsod'
}

// ===== 20 分钟上班循环 & 持续多广告轰炸调度器 =====
const AMBIENT_BALLOONS = [
  { title: '3600 安全中心提醒', text: '检测到 16 个高危插件和 2.1GB 垃圾，点击立即一键修复！', trapId: 'tray_fake_balloon', icon: 'dlg-warn' },
  { title: 'Windows 升级助手(推荐)', text: '恭喜成为今天第 9999 位幸运用户，点击领取免费会员！', trapId: 'tray_fake_balloon', icon: 'dlg-info' },
  { title: '热点快报推送', text: '突发！2026 年底放假安排最新变动，点击查看详情！', trapId: 'tray_fake_balloon', icon: 'dlg-info' },
  { title: '驱动精灵(未激活)', text: '发现声卡与显卡驱动已过期 1280 天，点击极速升级！', trapId: 'tray_fake_balloon', icon: 'dlg-warn' },
]

function tickGame() {
  if (!game.active || game.paused || game.ended || game.bsodActive) return
  if (desk.phase !== 'desktop') return

  game.realSeconds++
  game.gameMinFloat += GAME_MIN_PER_REAL_SEC

  // 更新假倒计时弹窗 + 真关闭键延迟淡入倒计时 + 流氓软件安装框自动安装倒计时 + 小鸟壁纸定时换壁纸！
  for (const p of game.popups) {
    if (p.kind === 'yidao999' && p.trick === 'fake-timer') {
      if (p.countdown > 1) p.countdown--
      else if (p.countdown > 0.15) p.countdown = Number((p.countdown - 0.1).toFixed(1))
      else p.countdown = 0.09
    }
    if (p.closeDelay > 0) p.closeDelay--
  }
  // 鼠标闲置 22 秒触发全屏「360画报 / 小鸟壁纸」屏保突袭（冷却 55 秒）
  idleSec++
  if (huabaoIdleCooldown > 0) huabaoIdleCooldown--
  if (matryoshkaCooldown > 0) matryoshkaCooldown--
  if (
    idleSec >= 22 &&
    huabaoIdleCooldown <= 0 &&
    !game.popups.some((p) => p.kind === 'mega_huabao_takeover' || p.kind === 'mega_bsod_fake')
  ) {
    idleSec = 0
    huabaoIdleCooldown = 55
    spawnPopup('mega_huabao_takeover')
  }
  for (const inst of [...game.installers]) {
    if (inst.step === 'prompt' && !inst.confirmExit && inst.autoSec > 0) {
      inst.autoSec--
      if (inst.autoSec === 0) confirmRogueInstall(inst.id)
    }
  }
  if (game.infections.xiaoniao) {
    game.wallpaperTick++
    if (game.wallpaperTick >= 16) {
      game.wallpaperTick = 0
      switchNextWallpaper(false)
    }
  }

  // 18:00 下班超时检测
  if (game.gameMinFloat >= WORK_END_MIN) {
    game.active = false
    game.ended = true
    game.ending = game.tasks.every((t) => t.done) ? 'victory' : 'overtime'
    stopLoop()
    playError()
    return
  }

  // 洗牌抽袋 + 16 轮防重复调度器（48 种风格轮番登场，节奏克制不重复刷屏！）
  if (navAmbushCooldown > 0) navAmbushCooldown--
  const infCount = Object.keys(game.infections).length
  if (!game.desktopBar && (infCount >= 1 || game.realSeconds === 28)) {
    game.desktopBar = true
  }
  adCooldown--
  if (adCooldown <= 0) {
    const infectedPreferred = []
    if (game.infections.yidao999) infectedPreferred.push('yidao999', 'chess_doudizhu', 'mega_game_poster')
    if (game.infections.safe3600) infectedPreferred.push('safe3600', 'huabao_360', 'mega_bsod_fake')
    if (game.infections.xiaoniao) infectedPreferred.push('xiaoniao_wp', 'huabao_360')
    if (game.infections.haozip2345) infectedPreferred.push('haozip_ad', 'weather_pop')
    if (game.infections.pic2345) infectedPreferred.push('kantu_2345', 'silk_gallery', 'muscle_pool_date')
    if (game.infections.jinshanduba) infectedPreferred.push('duba_alert')
    if (game.infections.sogou) infectedPreferred.push('sogou_news', 'shop_1111')
    if (game.infections.wpshot) infectedPreferred.push('wps_hot', 'pdf_convert')
    if (game.infections.browser360) infectedPreferred.push('huabao_360', 'xiaoniao_wp')
    if (game.infections.baofeng) infectedPreferred.push('baofeng_vod')
    if (game.infections.xunlei) infectedPreferred.push('xunlei_vip')
    if (game.infections.ludashi || game.infections.driverboost) infectedPreferred.push('driver_master')
    if (game.infections.drivergenius) infectedPreferred.push('win_activate')
    if (game.infections.baiduws) infectedPreferred.push('tcm_clinic', 'used_car')
    if (game.infections.pdfmaster) infectedPreferred.push('pdf_convert')
    if (game.infections.mininews) infectedPreferred.push('mininews', 'takeout_coupon', 'hair_bait')
    if (game.infections.macau) infectedPreferred.push('macau', 'prize_egg')
    if (game.infections.loan) infectedPreferred.push('loan', 'parttime_job', 'muscle_abs_coach', 'gym_coach')
    if (game.infections.cleaner) infectedPreferred.push('cleaner')
    if (game.infections.flashhelper) infectedPreferred.push('flashupdate')
    if (game.infections.chatpop) infectedPreferred.push('fakecall', 'fakechat', 'late_night_live', 'secret_nearby', 'voice_boyfriend', 'muscle_live_show')
    if (game.infections.stockpush) infectedPreferred.push('stock_tip')
    if (game.infections.novelad) infectedPreferred.push('novel_push', 'ceo_romance', 'muscle_bodyguard', 'music_mv', 'fortune_zodiac')
    if (game.infections.desktopbar) infectedPreferred.push('cookie_maze')

    // 仅 35% 优先从感染软件关联池挑未重复的，其余 65% 从全 48 种洗牌袋里均衡轮换！
    const useInfPref = infectedPreferred.length > 0 && Math.random() < 0.35
    const pick = pickFreshKind(useInfPref ? infectedPreferred : null)
    if (pick) spawnPopup(pick)
    // 基础间隔 10~17s，按难度与幕数/感染数动态微调
    const cfg = DIFFICULTY_CFG[game.difficulty] || DIFFICULTY_CFG.normal
    const baseGap = Math.max(5.0, (13.5 - currentAct.value * 0.9 - infCount * 0.7) * cfg.gapScale)
    adCooldown = Math.round(baseGap + Math.random() * 4.5 * cfg.gapScale)
  }

  // 托盘假气泡节奏也相应克制
  balloonCooldown--
  if (balloonCooldown <= 0 && !game.balloon) {
    const b = AMBIENT_BALLOONS[Math.floor(Math.random() * AMBIENT_BALLOONS.length)]
    showBalloon({ ...b, kind: 'trap' })
    balloonCooldown = Math.max(18, 28 - infCount * 2) + Math.floor(Math.random() * 10)
  }
}

export function startGameLoop() {
  if (game.ended || game.bsodActive) return
  game.active = true
  if (!game.flags.introToastShown) {
    game.flags.introToastShown = true
    setTimeout(() => {
      if (desk.phase === 'desktop' && !game.ended) {
        showBalloon({
          title: 'IT 部门早间提醒',
          text: '早上好！今日待办已贴在桌面右侧黄色便签，请 18:00 前完成工作，千万别点中广告！',
          kind: 'work',
          icon: 'dlg-info',
        })
      }
    }, 900)
  }
  if (!tickTimer) tickTimer = setInterval(tickGame, 1000)
}

export function stopLoop() {
  if (tickTimer) {
    clearInterval(tickTimer)
    tickTimer = null
  }
}

function resetGameState() {
  stopLoop()
  game.active = false
  game.paused = false
  game.ended = false
  game.ending = null
  game.bsodActive = false
  game.gameMinFloat = WORK_START_MIN
  game.realSeconds = 0
  game.tasks = createInitialTasks()
  game.hits.splice(0)
  game.dodged = 0
  game.killedProcs = 0
  game.grime = 0
  for (const k of Object.keys(game.infections)) delete game.infections[k]
  game.popups.splice(0)
  game.installers.splice(0)
  game.balloon = null
  game.junkShortcuts.splice(0)
  game.desktopBar = false
  game.browserHoverUrl = ''
  game.hitFlash = false
  game.wallpaperIdx = 0
  game.xiaoniaoWidgetHidden = false
  game.wallpaperTick = 0
  Object.assign(game.flags, {
    voomFileId: null,
    reportFileId: null,
    weeklyFileId: null,
    weeklyFileName: '',
    fakeVictoryFired: false,
    bossRemindedAct2: false,
    bossRemindedAct4: false,
    shutdownGuardShown: false,
    introToastShown: false,
  })
  // 清理之前打开的窗口和下载的新文件
  desk.windows.splice(0)
  desk.activeId = null
  closeChrome()
  for (const parent of [SPECIAL.downloads, SPECIAL.desktop]) {
    if (!parent?.children) continue
    for (let i = parent.children.length - 1; i >= 0; i--) {
      const ch = parent.children[i]
      if (ch.appAction === 'voom-installer' || ch.appAction === 'q4-report' || ch.appAction === 'lookalike-trap') {
        byId.delete(ch.id)
        parent.children.splice(i, 1)
      }
    }
  }
  const cfg = DIFFICULTY_CFG[game.difficulty] || DIFFICULTY_CFG.normal
  adCooldown = cfg.firstDelay
  balloonCooldown = 18
  navAmbushCooldown = 0
  matryoshkaCooldown = 0
  idleSec = 0
  huabaoIdleCooldown = 16
  adBag = []
  recentPopupKinds.splice(0)
}

export function startGameFromTitle({ difficulty = game.difficulty, skipBoot = false } = {}) {
  game.difficulty = DIFFICULTY_CFG[difficulty] ? difficulty : 'normal'
  resetGameState()
  if (skipBoot) {
    desk.phase = 'desktop'
    playStartup()
    startGameLoop()
  } else {
    boot()
  }
}

export function returnToTitle() {
  resetGameState()
  desk.phase = 'title'
}

export function restartGame() {
  resetGameState()
  game.active = true
  desk.phase = 'desktop'
  startGameLoop()
}

// 综合评级计算
export function computeReport() {
  const hits = game.hits.length
  const done = completedCount.value
  const infs = Object.keys(game.infections).length

  let grade = 'S+'
  let rankTitle = '赛博苦行僧'
  let summary = '整整一天 0 误点、0 感染、准点下班！连 3600 和屠龙宝刀都拿你没办法，建议直接调入公司网安部。'

  if (game.ending === 'bsod') {
    grade = 'F'
    rankTitle = 'IT 部门的噩梦'
    summary = '全家桶把这台 Win7 彻底压垮蓝屏了！IT 小哥已经提着重装 U 盘骂骂咧咧赶来你的工位。'
  } else if (game.ending === 'overtime') {
    grade = 'D'
    rankTitle = '被迫加班的社畜'
    summary = `18:00 到了还有 ${5 - done} 项工作没做完！广告消耗了你太多精力，今晚继续留下来陪电脑吧。`
  } else if (game.ending === 'quit_early') {
    grade = 'C'
    rankTitle = '提桶跑路选手'
    summary = `才做完 ${done}/5 项工作就急着关机跑路了，主管明天早上肯定要找你谈心。`
  } else if (hits === 0 && infs === 0) {
    grade = 'S+'
    rankTitle = '赛博苦行僧'
    summary = '整整一天 0 误点、0 感染、准点下班！连 3600 和屠龙宝刀都拿你没办法，建议直接调入公司网安部。'
  } else if (hits <= 2 && infs === 0) {
    grade = 'A'
    rankTitle = '十年老网虫'
    summary = '虽然中过一两招暗黑套路，但你靠任务管理器精准手撕流氓进程，硬生生把电脑救回了清净！'
  } else if (hits <= 3) {
    grade = 'B'
    rankTitle = '险些中毒的打工人'
    summary = '工作勉强干完了，但你走的时候电脑里还残留着几个全家桶，明天开机记得先杀毒。'
  } else {
    grade = 'C'
    rankTitle = '全家桶荣誉收藏家'
    summary = '你一路狂点广告居然还能坚持到关机下班，这台老 Win7 的硬盘意志力感天动地。'
  }

  // 按陷阱种类去重统计
  const breakdownMap = new Map()
  for (const h of game.hits) {
    const def = TRAPS[h.trapId] || TRAPS.web_banner_ad
    if (!breakdownMap.has(def.id)) breakdownMap.set(def.id, { ...def, count: 0, times: [] })
    const entry = breakdownMap.get(def.id)
    entry.count++
    entry.times.push(h.time)
  }

  return {
    grade,
    rankTitle,
    summary,
    hits,
    dodged: game.dodged,
    killedProcs: game.killedProcs,
    done,
    totalTasks: game.tasks.length,
    remainingInfs: Object.values(game.infections).map((i) => ADWARE_CATALOG[i.id]?.name || i.id),
    pollution: pollution.value,
    realSeconds: game.realSeconds,
    endClock: gameTimeStr.value,
    breakdown: [...breakdownMap.values()],
  }
}
