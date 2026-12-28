// 图标有两种：
// - Windows 7 的原图标：src/assets/icons/<名字>-<尺寸>.png。文件名在这里自动整理成 { 尺寸: 地址 }，
//   AppIcon 用 srcset 让浏览器按清晰度挑合适的那个。
// - 自己画的 SVG：托盘小图标、网站标志、Office 文档这类 Windows 里没有的东西。

const PNG = {}
for (const [path, url] of Object.entries(import.meta.glob('../assets/icons/*.png', { eager: true, query: '?url', import: 'default' }))) {
  const m = path.match(/([^/]+)-(\d+)\.png$/)
  if (m) (PNG[m[1]] ??= {})[m[2]] = url
}

// ---------- 共用的渐变（只给 SVG 图标用） ----------
const lin = (id, stops, dir = 'v') => {
  const [x1, y1, x2, y2] = dir === 'v' ? [0, 0, 0, 1] : dir === 'h' ? [0, 0, 1, 0] : [0, 0, 1, 1]
  return `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${stops
    .map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`)
    .join('')}</linearGradient>`
}

export const DEFS =
  `<defs>` +
  lin('w7g-sky', [[0, '#b9e4fb'], [0.5, '#4aa3e0'], [1, '#1a6fb5']]) +
  lin('w7g-deep', [[0, '#6cc0f2'], [0.55, '#2178c6'], [1, '#0b4f90']]) +
  lin('w7g-frame', [[0, '#74828f'], [1, '#272f39']]) +
  lin('w7g-screen', [[0, '#2b4d78'], [1, '#0a1a30']]) +
  lin('w7g-paper', [[0, '#ffffff'], [1, '#e4eaf0']]) +
  `<radialGradient id="w7g-orb" cx="0.5" cy="0.38" r="0.72"><stop offset="0" stop-color="#f4fcff"/><stop offset="0.38" stop-color="#a9ddfa"/><stop offset="0.78" stop-color="#3092dd"/><stop offset="1" stop-color="#145a9f"/></radialGradient>` +
  `</defs>`

// Office / Adobe 文档图标：一张折角的白纸，左上角一块带字母的色标
const LETTER = 'Arial, "Microsoft YaHei", sans-serif'
const docSheet = (band, letter, extra) =>
  `<path d="M11 4h18l9 9v28c0 1.7-1.3 3-3 3H14c-1.7 0-3-1.3-3-3z" fill="url(#w7g-paper)" stroke="#8a96a3"/>` +
  `<path d="M29 4v7c0 1.1.9 2 2 2h7z" fill="#d5dde6" stroke="#8a96a3" stroke-linejoin="round"/>` +
  `<rect x="15" y="11" width="22" height="11" fill="${band}"/>` +
  `<text x="26" y="20" font-family="${LETTER}" font-size="10.5" font-weight="bold" fill="#fff" text-anchor="middle">${letter}</text>` +
  extra

export const ICONS = {}

for (const name of Object.keys(PNG)) ICONS[name] = { img: PNG[name] }

Object.assign(ICONS, {
  // 开始菜单和登录界面的头像（Win7 经典向日葵/雏菊默认用户头像）
  'user-tile': {
    vb: '0 0 64 64',
    svg:
      `<defs>` +
      `<linearGradient id="ut-bg" x1="0" y1="0" x2="0.2" y2="1"><stop offset="0" stop-color="#87c540"/><stop offset="0.55" stop-color="#4e9424"/><stop offset="1" stop-color="#2a5e14"/></linearGradient>` +
      `<radialGradient id="ut-sky" cx="0.25" cy="0.2" r="0.8"><stop offset="0" stop-color="#d4f07a" stop-opacity="0.7"/><stop offset="1" stop-color="#2a5e14" stop-opacity="0"/></radialGradient>` +
      `<radialGradient id="ut-center" cx="0.4" cy="0.35" r="0.65"><stop offset="0" stop-color="#ffd54f"/><stop offset="0.55" stop-color="#d97b12"/><stop offset="1" stop-color="#6b3006"/></radialGradient>` +
      `<linearGradient id="ut-petal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff8d6"/><stop offset="0.55" stop-color="#ffd038"/><stop offset="1" stop-color="#e38810"/></linearGradient>` +
      `</defs>` +
      `<rect x="0" y="0" width="64" height="64" fill="url(#ut-bg)"/>` +
      `<rect x="0" y="0" width="64" height="64" fill="url(#ut-sky)"/>` +
      `<g transform="translate(32 33)">` +
      `${Array.from({ length: 14 }, (_, i) => `<ellipse cx="0" cy="-16.5" rx="4.4" ry="11.5" fill="url(#ut-petal)" stroke="#c76e08" stroke-width="0.5" transform="rotate(${i * (360 / 14)})"/>`).join('')}` +
      `${Array.from({ length: 14 }, (_, i) => `<ellipse cx="0" cy="-14" rx="2.6" ry="8.5" fill="#fff6c2" opacity="0.55" transform="rotate(${i * (360 / 14) + 12.8})"/>`).join('')}` +
      `<circle cx="0" cy="0" r="10.2" fill="url(#ut-center)" stroke="#5c2804" stroke-width="0.8"/>` +
      `<circle cx="-2.5" cy="-2.8" r="4.2" fill="#ffe98a" opacity="0.35"/>` +
      `</g>` +
      `<path d="M0 0h64v22C46 30 18 30 0 22z" fill="#fff" opacity="0.18"/>`,
  },

  taskmgr:
    `<rect x="2.5" y="5.5" width="43" height="31" rx="2.8" fill="url(#w7g-frame)" stroke="#151a21"/>` +
    `<rect x="5.5" y="8.5" width="37" height="25" rx="0.6" fill="url(#w7g-screen)"/>` +
    `<path d="M5.5 14.8h37M5.5 21h37M5.5 27.3h37M14.8 8.5v25M24 8.5v25M33.3 8.5v25" stroke="#1f7a2a" stroke-width="0.7"/>` +
    `<path d="M6 28l6-6 5 3 6-11 5 7 5-4 6 5 3-9" fill="none" stroke="#4dff4d" stroke-width="1.8" stroke-linejoin="round"/>` +
    `<path d="M20 36.5h8l1.6 4H18.4z" fill="url(#w7g-frame)"/>` +
    `<rect x="12" y="40.4" width="24" height="4" rx="1.6" fill="url(#w7g-frame)"/>`,

  xlsx: docSheet('#1e7d3c', 'X', `<g fill="none" stroke="#4aa866" stroke-width="1.3"><rect x="15" y="26" width="22" height="13"/><path d="M22.3 26v13M29.6 26v13M15 30.3h22M15 34.6h22"/></g>`),
  docx: docSheet('#1f6fc2', 'W', `<path d="M15 28h18M15 32h18M15 36h11" stroke="#7aafe0" stroke-width="1.6" stroke-linecap="round"/>`),
  pdf: docSheet('#c8102e', 'PDF', `<path d="M15 28h18M15 32h18M15 36h11" stroke="#c9d2dc" stroke-width="1.6" stroke-linecap="round"/>`),

  // 工具栏和命令栏上的小图标（16×16）
  refresh: {
    vb: '0 0 16 16',
    svg:
      `<path d="M12.6 8.4a4.7 4.7 0 1 1-1.4-3.7" fill="none" stroke="#2c8fd6" stroke-width="1.8" stroke-linecap="round"/>` +
      `<path d="M13 2.2v3.5H9.5" fill="none" stroke="#2c8fd6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>`,
  },
  home: {
    vb: '0 0 16 16',
    svg:
      `<path d="M1.5 8L8 2.2 14.5 8h-1.8v5.8H9.5V9.8H6.5v4H3.3V8z" fill="#e6f2fc" stroke="#2f5a87" stroke-width="1.05" stroke-linejoin="round"/>` +
      `<path d="M1.5 8L8 2.2 14.5 8" fill="none" stroke="#28588a" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>`,
  },
  star: {
    vb: '0 0 16 16',
    svg:
      `<path d="M8 1.6l1.9 4.1 4.5.5-3.3 3.1.9 4.4L8 11.5l-4 2.2.9-4.4-3.3-3.1 4.5-.5z" fill="#ffe169" stroke="#b37a12" stroke-width="0.95" stroke-linejoin="round"/>`,
  },
  gear: {
    vb: '0 0 16 16',
    svg:
      `<circle cx="8" cy="8" r="2.3" fill="none" stroke="#355d86" stroke-width="1.5"/>` +
      `<path d="M8 1.8v1.6M8 12.6v1.6M1.8 8h1.6M12.6 8h1.6M3.6 3.6l1.1 1.1M11.3 11.3l1.1 1.1M12.4 3.6l-1.1 1.1M4.7 11.3l-1.1 1.1" stroke="#355d86" stroke-width="1.6" stroke-linecap="round"/>` +
      `<circle cx="8" cy="8" r="4.5" fill="none" stroke="#355d86" stroke-width="1.3"/>`,
  },
  view: {
    vb: '0 0 16 16',
    svg:
      `<rect x="1.5" y="2.5" width="12.5" height="11" rx="1.2" fill="#f7fbff" stroke="#5379a3" stroke-width="1"/>` +
      `<path d="M1.5 2.5h12.5v2.8H1.5z" fill="#7cb7eb"/>` +
      `<rect x="3.5" y="7" width="3" height="2.2" fill="#4f8cc9"/><rect x="8" y="7" width="4" height="1.2" fill="#7b99b8"/><rect x="8" y="9.2" width="3.2" height="1.2" fill="#9fb5cc"/>`,
  },
  preview: {
    vb: '0 0 16 16',
    svg:
      `<rect x="1.5" y="2.5" width="13" height="11" rx="1" fill="#f7fbff" stroke="#5379a3" stroke-width="1"/>` +
      `<path d="M9.2 2.5v11" stroke="#5379a3" stroke-width="1"/>` +
      `<rect x="9.7" y="3" width="4.3" height="10" fill="#c7e2f9"/>`,
  },
  help: {
    vb: '0 0 16 16',
    svg:
      `<circle cx="8" cy="8" r="6.5" fill="#2d7fd3" stroke="#185394" stroke-width="0.9"/>` +
      `<path d="M6.2 6.1a1.9 1.9 0 1 1 2.7 1.7c-.6.3-.9.7-.9 1.3v.5" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>` +
      `<circle cx="8" cy="11.8" r="0.9" fill="#fff"/>`,
  },

  // 托盘图标（16×16，Win7 精细白色/银白矢量）
  volume: {
    vb: '0 0 16 16',
    svg:
      `<path d="M2 6.2h2.7L8.2 3v10L4.7 9.8H2z" fill="#fff" stroke="rgba(0,0,0,0.35)" stroke-width="0.5" stroke-linejoin="round"/>` +
      `<path d="M10.2 5.9a3 3 0 0 1 0 4.2M12.1 4.1a5.4 5.4 0 0 1 0 7.8" fill="none" stroke="#fff" stroke-width="1.25" stroke-linecap="round"/>`,
  },
  'volume-muted': {
    vb: '0 0 16 16',
    svg:
      `<path d="M2 6.2h2.7L8.2 3v10L4.7 9.8H2z" fill="#fff" stroke="rgba(0,0,0,0.35)" stroke-width="0.5" stroke-linejoin="round"/>` +
      `<circle cx="12.2" cy="10.2" r="3.2" fill="#d93829" stroke="#fff" stroke-width="0.8"/>` +
      `<path d="M10.9 8.9l2.6 2.6M13.5 8.9l-2.6 2.6" stroke="#fff" stroke-width="1.1" stroke-linecap="round"/>`,
  },
  'tray-network': {
    vb: '0 0 16 16',
    svg:
      `<rect x="1.5" y="2.2" width="9.5" height="7" rx="0.8" fill="none" stroke="#fff" stroke-width="1.3"/>` +
      `<rect x="2.8" y="3.5" width="6.9" height="4.4" fill="#a8d8ff" opacity="0.55"/>` +
      `<path d="M4.2 11.2h4.2M6.3 9.4v1.8" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>` +
      `<rect x="11.5" y="7.5" width="3" height="5.5" rx="0.5" fill="#fff"/>` +
      `<path d="M12.2 5.4v2.1M13.8 5.4v2.1" stroke="#fff" stroke-width="1"/>`,
  },
  'tray-flag': {
    vb: '0 0 16 16',
    svg:
      `<path d="M3.2 2v12.2" stroke="#fff" stroke-width="1.35" stroke-linecap="round"/>` +
      `<path d="M3.8 2.6c2.6-1.2 4.8 1.2 8.7 0v5.8c-3.9 1.2-6.1-1.2-8.7 0z" fill="#fff" stroke="rgba(0,0,0,0.28)" stroke-width="0.45"/>`,
  },
  chevron: {
    vb: '0 0 16 16',
    svg: `<path d="M4.2 9.8L8 6l3.8 3.8" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>`,
  },

  // 关机后黑屏上的开机按钮
  power: {
    vb: '0 0 48 48',
    svg:
      `<path d="M16.5 12A15 15 0 1 0 31.5 12" fill="none" stroke="#9fd3f5" stroke-width="3.6" stroke-linecap="round"/>` +
      `<path d="M24 6.5v14" stroke="#9fd3f5" stroke-width="3.6" stroke-linecap="round"/>`,
  },

  // 网站用的白色小图形（16×16）
  'g-home': { vb: '0 0 16 16', svg: `<path d="M8 2.2l6 5.3h-1.8V13.5H9.6V9.8H6.4v3.7H3.8V7.5H2z" fill="#fff"/>` },
  'g-search': { vb: '0 0 16 16', svg: `<circle cx="6.6" cy="6.6" r="3.8" fill="none" stroke="#fff" stroke-width="1.7"/><path d="M9.6 9.6l3.9 3.9" stroke="#fff" stroke-width="1.9" stroke-linecap="round"/>` },
  'g-mail': { vb: '0 0 16 16', svg: `<rect x="1.6" y="3.6" width="12.8" height="8.8" rx="1" fill="none" stroke="#fff" stroke-width="1.5"/><path d="M2.2 4.4L8 8.8l5.8-4.4" fill="none" stroke="#fff" stroke-width="1.5"/>` },
  'g-download': { vb: '0 0 16 16', svg: `<path d="M8 2v7.6M4.8 6.8L8 10l3.2-3.2" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M2.6 13.4h10.8" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>` },
  'g-shop': { vb: '0 0 16 16', svg: `<path d="M2.6 5.2h10.8l-1 8.2H3.6z" fill="none" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/><path d="M5.6 6.2V4.6a2.4 2.4 0 0 1 4.8 0v1.6" fill="none" stroke="#fff" stroke-width="1.5"/>` },
  'g-news': { vb: '0 0 16 16', svg: `<rect x="2" y="3" width="12" height="10" rx="1" fill="none" stroke="#fff" stroke-width="1.5"/><path d="M4.6 6h4M4.6 8.6h6.8M4.6 11h6.8" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/>` },
  'g-cloud': { vb: '0 0 16 16', svg: `<path d="M5 12.4a2.9 2.9 0 0 1-0.4-5.8 4 4 0 0 1 7.8 1A2.5 2.5 0 0 1 12 12.4z" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>` },
  'g-video': { vb: '0 0 16 16', svg: `<circle cx="8" cy="8" r="6.2" fill="none" stroke="#fff" stroke-width="1.5"/><path d="M6.6 5.3l4.3 2.7-4.3 2.7z" fill="#fff"/>` },
})

// 写成一段字符串的（48×48 的）统一整理成 { vb, svg }
for (const k of Object.keys(ICONS)) {
  if (typeof ICONS[k] === 'string') ICONS[k] = { vb: '0 0 48 48', svg: ICONS[k] }
}
