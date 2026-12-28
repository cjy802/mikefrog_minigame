import { markRaw } from 'vue'
import AboutTabs from './pages/AboutTabs.vue'
import ErrorPage from './pages/ErrorPage.vue'
import SitePage from './pages/SitePage.vue'
import KuaisouPage from './pages/KuaisouPage.vue'
import Xiazai8Page from './pages/Xiazai8Page.vue'
import YunpanPage from './pages/YunpanPage.vue'
import TaojishiPage from './pages/TaojishiPage.vue'
import MailPage from './pages/MailPage.vue'
import VideoPage from './pages/VideoPage.vue'
import HijackNavPage from './pages/HijackNavPage.vue'
import { isHijacked } from '../game/engine'

export const SITES = {
  'www.xingkong.cn': { name: '星空门户', glyph: 'g-home', color: '#2f7fd6', tagline: '上网，从这里开始。', comp: markRaw(SitePage) },
  'www.kuaisou.com': { name: '快搜', glyph: 'g-search', color: '#1fa2a6', kind: 'search', tagline: '搜一下，就知道。', comp: markRaw(KuaisouPage) },
  'mail.xingkong.cn': { name: '星空邮箱', glyph: 'g-mail', color: '#e8872b', tagline: '工作邮件都在这里。', comp: markRaw(MailPage) },
  'www.xiazai8.com': { name: '下载吧', glyph: 'g-download', color: '#7a55d6', tagline: '绿色软件，放心下载。', comp: markRaw(Xiazai8Page) },
  'www.taojishi.com': { name: '淘集市', glyph: 'g-shop', color: '#e04a3a', tagline: '好东西，不用挑。', comp: markRaw(TaojishiPage) },
  'news.xingkong.cn': { name: '星空新闻', glyph: 'g-news', color: '#33465c', tagline: '今天发生了什么。', comp: markRaw(SitePage) },
  'www.yunpan.cn': { name: '云盘', glyph: 'g-cloud', color: '#2fa360', tagline: '文件随身带。', comp: markRaw(YunpanPage) },
  'www.567shipin.com': { name: '五六七视频', glyph: 'g-video', color: '#c9439a', tagline: '正在热播。', comp: markRaw(VideoPage) },
}

export const HIJACK_URL = 'http://www.23456hao.cn/'
export const HOME_URL = 'http://www.xingkong.cn/'
const SEARCH = 'http://www.kuaisou.com/s?wd='
const hostOf = (url) => (url.match(/^https?:\/\/([^/?#]+)/) ?? [])[1]

export function resolveUrl(input) {
  const s = input.trim()
  if (!s) return 'about:tabs'
  if (/^about:/i.test(s)) return s.toLowerCase()
  const url = /^[a-z]+:\/\//i.test(s) ? s : `http://${s}`
  const host = hostOf(url)
  return host && !/\s/.test(host) && host.includes('.') ? url : SEARCH + encodeURIComponent(s)
}

export function pageInfo(url) {
  if (url === 'about:tabs') {
    if (isHijacked.value) {
      return { comp: markRaw(HijackNavPage), props: { url: HIJACK_URL }, title: '23456 极速上网导航' }
    }
    return { comp: markRaw(AboutTabs), props: {}, title: '新选项卡' }
  }
  const host = hostOf(url)
  if (host === 'www.23456hao.cn') {
    return { comp: markRaw(HijackNavPage), props: { url }, title: '23456 极速上网导航' }
  }
  const site = SITES[host]
  if (site) {
    const wd = url.match(/[?&]wd=([^&]+)/)
    const word = wd ? decodeURIComponent(wd[1]) : ''
    return {
      comp: site.comp,
      props: { url, site, wd: word },
      title: word ? `${word} - 快搜搜索` : site.name,
    }
  }
  return { comp: markRaw(ErrorPage), props: { url }, title: '无法显示该网页' }
}
