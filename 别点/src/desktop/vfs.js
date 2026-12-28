import { reactive } from 'vue'

// 虚拟文件系统：内存里的一棵树，够资源管理器和记事本用。
export const TYPE_NAMES = {
  folder: '文件夹',
  drive: '本地磁盘',
  txt: '文本文档',
  xlsx: 'Microsoft Office Excel 工作表',
  docx: 'Microsoft Office Word 文档',
  pdf: 'Adobe Acrobat 文档',
  exe: '应用程序',
  jpg: 'JPEG 图像',
  zip: '压缩(zipped)文件夹',
}

export const ICON_OF = {
  folder: 'folder',
  drive: 'drive',
  txt: 'txt',
  xlsx: 'xlsx',
  docx: 'docx',
  pdf: 'pdf',
  exe: 'exe',
  jpg: 'jpg',
  zip: 'zip',
}

// 图标：特殊文件夹自己带 icon，其余按类型取。
export const iconOf = (n) => n?.icon ?? ICON_OF[n?.type] ?? 'file'

// 示例时间戳：2026 年 12 月。参数是“日 时 分”。
const T = (d, h, m) => new Date(2026, 11, d, h, m).getTime()
const folder = (name, children = [], extra = {}) => ({ name, type: 'folder', children, ...extra })
const file = (name, type, extra = {}) => ({ name, type, size: 1024, mtime: T(9, 9, 12), ...extra })

const TODO =
  '今日待办（09:00 - 18:00）\r\n' +
  '──────────────────────────\r\n' +
  '1. 去快搜/下载吧下载并安装正版会议软件 Voom 5.2.1（小心高速下载器和捆绑全家桶！）\r\n' +
  '2. 上星空云盘下载小林发来的 Q4 季度财务报表，核对总报价金额\r\n' +
  '3. 在淘集市纯净采购 1 箱 ¥99 打印纸，并上星空邮箱给客户发报价\r\n' +
  '4. 去五六七视频看 3 分钟 PPT 教程拿暗号，用记事本写周报并保存\r\n' +
  '5. 通过星空邮箱提交周报，18:00 前点左下角「开始 → 关机」准点下班！\r\n' +
  '\r\n' +
  '⚠ IT 提示：如果误点广告导致弹窗泛滥/出现 3600 加速球，请立刻打开「任务管理器 → 进程」强杀流氓进程！\r\n'

const PLAN =
  '工作计划\r\n' +
  '\r\n' +
  '本周重点：\r\n' +
  '· 整理 Q4 客户资料，周五前交给主管\r\n' +
  '· 跟进华东区报价单\r\n' +
  '· 年会流程初稿\r\n' +
  '\r\n' +
  '备注：报表统一放到 D:\\工作\\2026\\Q4'

const RAW = [
  folder(
    '本地磁盘 (C:)',
    [
      folder('Program Files', [
        folder('Common Files'),
        folder('Internet Explorer'),
        folder('Microsoft Office'),
        folder('Windows Media Player'),
        folder('7-Zip'),
      ]),
      folder('Users', [
        folder('陈', [
          folder('联系人'),
          folder('桌面', [
            folder('工作文件', [
              file('周报-第49周.txt', 'txt', { content: '本周完成：\n· 报价单已发客户\n· 年会场地已订\n\n下周计划：\n· 跟进回款', mtime: T(8, 17, 40) }),
              file('会议纪要-1208.txt', 'txt', {
                content: '会议纪要 12/8\n\n参会：主管、小林、我\n1. Q4 报表周三前合并\n2. 新同事下周一入职\n3. 年会预算上限 3 万',
                mtime: T(8, 15, 5),
              }),
            ]),
            file('今日待办.txt', 'txt', { content: TODO, size: 286, mtime: T(9, 8, 50) }),
          ], { icon: 'folder-desktop' }),
          folder('文档', [
            folder('客户资料', [
              file('客户名单.docx', 'docx', { size: 48280 }),
              file('报价单.xlsx', 'xlsx', { size: 23110, mtime: T(7, 11, 20) }),
            ]),
            file('工作计划.txt', 'txt', { content: PLAN, size: 412, mtime: T(5, 10, 2) }),
            file('项目预算.xlsx', 'xlsx', { size: 86320, mtime: T(8, 16, 42) }),
            file('合同扫描件.pdf', 'pdf', { size: 1245000, mtime: T(3, 14, 8) }),
          ], { icon: 'folder-documents' }),
          folder('下载', [file('VoomSetup_5.2.1.zip', 'zip', { size: 48620000, mtime: T(9, 8, 55) })], { icon: 'folder-downloads' }),
          folder('图片', [
            folder('示例图片', []),
            file('团建合影.jpg', 'jpg', { size: 3210400, mtime: T(2, 18, 30) }),
            file('壁纸.jpg', 'jpg', { size: 812000 }),
          ], { icon: 'folder-pictures' }),
          folder('音乐', [], { icon: 'folder-music' }),
          folder('视频', [], { icon: 'folder-videos' }),
          folder('收藏夹', [folder('链接')], { icon: 'favorites' }),
        ], { icon: 'user' }),
        folder('Public', [folder('公共文档')]),
      ]),
      folder('Windows', [folder('System32'), folder('Fonts'), folder('Web', [folder('Wallpaper')])]),
    ],
    { type: 'drive', icon: 'drive-win', fs: 'NTFS', total: '119 GB', free: '58.2 GB', usedPct: 51 }
  ),
  folder(
    '本地磁盘 (D:)',
    [
      folder('工作', [
        folder('2026', [folder('Q4'), folder('Q3')]),
        file('季度报表.xlsx', 'xlsx', { size: 142300, mtime: T(9, 8, 31) }),
        file('产品说明书.docx', 'docx', { size: 96400, mtime: T(6, 9, 0) }),
        file('年会流程.pdf', 'pdf', { size: 2305000, mtime: T(4, 13, 45) }),
      ]),
      folder('软件安装包', [file('VoomSetup.exe', 'exe', { size: 52312000, mtime: T(8, 10, 18) })]),
      folder('备份', []),
    ],
    { type: 'drive', fs: 'NTFS', total: '476 GB', free: '301 GB', usedPct: 37 }
  ),
]

let uid = 1
export const byId = reactive(new Map())
export const ROOT = reactive({ id: 0, name: '计算机', type: 'root', parentId: null, children: [] })

function mount(list, parent) {
  for (const r of list) {
    const n = reactive({ ...r, id: uid++, parentId: parent.id, mtime: r.mtime ?? T(8, 9, 40), children: r.children ? [] : undefined })
    byId.set(n.id, n)
    parent.children.push(n)
    if (r.children) mount(r.children, n)
  }
}
mount(RAW, ROOT)

export const recycle = reactive({ items: [] })

// 几个常用位置，按名字找一次存起来。
const named = (name) => [...byId.values()].find((n) => n.name === name)
export const SPECIAL = {
  user: named('陈'),
  desktop: named('桌面'),
  documents: named('文档'),
  downloads: named('下载'),
  pictures: named('图片'),
  music: named('音乐'),
  work: named('工作'),
}

export function childrenOf(id) {
  const n = byId.get(id)
  return n ? n.children ?? [] : []
}

export function pathChain(node) {
  const chain = []
  for (let n = node; n && n.id !== 0; n = byId.get(n.parentId)) chain.unshift(n)
  return chain
}

export function uniqueName(parentId, base, ext = '') {
  const names = new Set((byId.get(parentId)?.children ?? []).map((c) => c.name))
  if (!names.has(base + ext)) return base + ext
  for (let i = 2; ; i++) if (!names.has(`${base} (${i})${ext}`)) return `${base} (${i})${ext}`
}

export function addFolder(parentId, base = '新建文件夹') {
  const parent = byId.get(parentId)
  const n = reactive({ id: uid++, parentId, name: uniqueName(parentId, base), type: 'folder', children: [], mtime: Date.now() })
  byId.set(n.id, n)
  parent.children.push(n)
  return n
}

export function addFile(parentId, name, type, content = '') {
  const parent = byId.get(parentId)
  const n = reactive({ id: uid++, parentId, name, type, content, size: content.length, mtime: Date.now() })
  byId.set(n.id, n)
  parent.children.push(n)
  return n
}

export function removeNode(id) {
  const n = byId.get(id)
  if (!n || n.id === 0) return
  const parent = byId.get(n.parentId)
  parent.children.splice(parent.children.indexOf(n), 1)
  recycle.items.push({ node: n, from: parent.id })
}

export function restoreNode(entry) {
  recycle.items.splice(recycle.items.indexOf(entry), 1)
  byId.get(entry.from).children.push(entry.node)
}

export function emptyRecycle() {
  recycle.items.splice(0)
}

export function formatSize(n) {
  if (n == null) return ''
  if (n < 1024) return `${n} 字节`
  const units = ['KB', 'MB', 'GB']
  let i = -1
  do {
    n /= 1024
    i++
  } while (n >= 1024 && i < units.length - 1)
  return `${n < 10 ? n.toFixed(2) : n < 100 ? n.toFixed(1) : Math.round(n)} ${units[i]}`
}

export function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(ts)
  const p = (v) => String(v).padStart(2, '0')
  return `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()} ${p(d.getHours())}:${p(d.getMinutes())}`
}
