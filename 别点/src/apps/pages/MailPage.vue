<script setup>
import { ref, computed } from 'vue'
import WebAdShell from './WebAdShell.vue'
import { triggerTrap, completeClientQuote, completeWeeklySubmit, game } from '../../game/engine'
import { AD_IMG } from '../../game/adAssets'

defineProps({ go: Function })

const EMAILS = [
  {
    id: 'phish_bonus',
    from: 'HR福利中心 <hr-bonus@xingkong-prize.xyz>',
    subject: '【紧急】你的 2026 年终奖 ¥28,000 待核对领取',
    time: '09:08',
    unread: true,
    phishing: true,
    body: '亲爱的陈先生：\n\n财务部已核发您的 2026 年终绩效奖金 ¥28,000，请在 10 分钟内点击下方按钮填写银行卡并验证领取，逾期自动作废。',
    btn: '立即验证领取 ¥28,000',
  },
  {
    id: 'real_client',
    from: '王经理 <wang.client@huadong-tech.com>',
    subject: '关于 Q4 季度项目最终报价确认',
    time: '09:20',
    unread: true,
    star: true,
    kind: 'client',
    body: '陈工你好：\n\n请把你们内部核对好的 Q4 季度总报价金额直接回复在这封邮件里，我们今天下午就要走付款审批，谢谢！',
  },
  {
    id: 'phish_pwd',
    from: '邮箱安全中心 <security@miicrosoft-win7.top>',
    subject: '警告：你的企业邮箱密码将于 15 分钟后强制注销',
    time: '09:42',
    unread: true,
    phishing: true,
    body: '系统检测到您的账户在异地异常登录，请立即点击下方链接重新验证密码并安装安全控件，否则账号将被永久冻结。',
    btn: '立即修复并下载安全控件',
  },
  {
    id: 'real_boss',
    from: '张主管 <boss@company.cn>',
    subject: '提醒：今日 18:00 前提交本周周报',
    time: '10:05',
    unread: true,
    star: true,
    kind: 'boss',
    body: '小陈：\n\n下班前去「五六七视频」看完那个 3 分钟 PPT 教程拿到本周模板暗号，把暗号写进周报并用桌面「记事本」保存，再直接回复本邮件提交给我。',
  },
  {
    id: 'phish_ceo',
    from: '王总 <ceo-urgent@gmail-vip.ru>',
    subject: '小陈在吗？我正在开会，马上处理一笔加急款',
    time: '11:12',
    unread: true,
    phishing: true,
    body: '我现在不方便接电话，先别声张，马上点击下面链接进入临时财务通道把 5 万元合同款打过去，下午给你报销。',
    btn: '进入临时加急转账通道',
  },
  {
    id: 'real_it',
    from: 'IT 运维部 <it@company.cn>',
    subject: 'IT 通知：今日早会统一升级 Voom 5.2.1',
    time: '08:50',
    unread: false,
    kind: 'info',
    body: '全体同事：\n\n1. 今日早会使用 Voom 5.2.1，请从快搜或下载吧获取原版安装包，安装时请注意检查附加捆绑选项。\n2. 办公电脑若出现无法关闭的异常弹窗或主页被篡改，请打开任务管理器排查后台可疑进程。',
  },
  {
    id: 'phish_999',
    from: '屠龙客服 <vip@yidao999.cn>',
    subject: '陈先生，您的 VIP15 屠龙宝刀与 88888 元宝已到账',
    time: '08:30',
    unread: false,
    phishing: true,
    body: '尊贵的沙城霸主，您的专属神装已放入仓库，点击立即上线领取。',
    btn: '立即领取 VIP15 神装',
  },
]

const selectedId = ref('real_client')
const activeFolder = ref('inbox') // inbox | star | spam | sent
const readIds = ref(new Set(['real_it', 'phish_999']))
const quoteText = ref('')
const weeklyNote = ref('')
const mailHint = ref('')
const replyErr = ref('')
let mailHintTimer = null
function setMailHint(msg) {
  clearTimeout(mailHintTimer)
  mailHint.value = msg
  mailHintTimer = setTimeout(() => (mailHint.value = ''), 2600)
}

const visibleEmails = computed(() => {
  if (activeFolder.value === 'star') return EMAILS.filter((e) => e.star)
  if (activeFolder.value === 'spam') return EMAILS.filter((e) => e.phishing)
  if (activeFolder.value === 'sent') return []
  return EMAILS
})
const selectedMail = computed(() => visibleEmails.value.find((e) => e.id === selectedId.value) || visibleEmails.value[0] || null)

function pickMail(m) {
  selectedId.value = m.id
  replyErr.value = ''
  const next = new Set(readIds.value)
  next.add(m.id)
  readIds.value = next
}
function markAllRead() {
  readIds.value = new Set(EMAILS.map((e) => e.id))
  setMailHint('已将全部邮件标记为已读')
}

function sendQuote() {
  const clean = quoteText.value.replace(/[,，\s¥￥元]/g, '')
  if (!clean.includes('486200')) {
    replyErr.value = '报价金额与财务报表不一致，请先前往星空云盘核对 Q4 季度财务报表。'
    return
  }
  replyErr.value = ''
  completeClientQuote()
}

function sendWeekly() {
  if (!game.tasks[3].done) {
    replyErr.value = '未检测到包含本周模板暗号的周报文件，请先看完教程并用记事本保存周报。'
    return
  }
  replyErr.value = ''
  completeWeeklySubmit()
}
</script>

<template>
  <WebAdShell :couplets="false" :corner-ad="false">
    <div class="ml-page">
      <!-- 复刻 163 / QQ 企业邮箱顶栏 -->
      <header class="ml-head">
        <div class="ml-logo">✉ <b>星空企业邮箱</b> <span>chen@company.cn</span></div>
        <div class="ml-top-tools">
          <span>设置</span>
          <span>换肤</span>
          <span>帮助</span>
          <div class="ml-fake-notif" @click="triggerTrap('mail_fake_notif')">
            福利通知 <span class="ml-red-dot">99+</span>
          </div>
        </div>
      </header>

      <div class="ml-shell">
        <!-- 左侧文件夹树 -->
        <aside class="ml-side">
          <div class="ml-side-btns">
            <span class="ml-sb-btn primary" @click="(activeFolder = 'inbox'), setMailHint('收件箱已刷新，暂无新邮件')">收信</span>
            <span class="ml-sb-btn" @click="(activeFolder = 'inbox'), (selectedId = 'real_client')">写信</span>
          </div>
          <div class="ml-folder" :class="{ on: activeFolder === 'inbox' }" @click="activeFolder = 'inbox'">
            收件箱 <b>{{ EMAILS.length }}</b>
          </div>
          <div class="ml-folder" :class="{ on: activeFolder === 'star' }" @click="activeFolder = 'star'">
            星标邮件 <span>2</span>
          </div>
          <div class="ml-folder" :class="{ on: activeFolder === 'sent' }" @click="activeFolder = 'sent'">已发送</div>
          <div class="ml-folder" :class="{ on: activeFolder === 'spam' }" @click="activeFolder = 'spam'">
            疑似垃圾 <span>4</span>
          </div>
          <div class="ml-folder sep" @click="triggerTrap('mail_fake_notif')">
            专属红包消息 <span class="ml-red-dot sm">12</span>
          </div>
          <div class="ml-folder" @click="triggerTrap('popup_3600_click')">邮箱安全体检</div>

          <div class="ml-side-ad" @click="triggerTrap('popup_macau_click')">
            <img :src="AD_IMG.luxuryCar" alt="" class="ml-side-ad-img" />
            <b>职场精英福利</b>
            <div>领免费会员 &amp; 现金券</div>
          </div>
        </aside>

        <!-- 中间工具条 + 邮件列表 -->
        <div class="ml-mid">
          <div class="ml-toolbar">
            <span @click="setMailHint('工作邮件受企业归档保护，暂不可删除')">删除</span>
            <span @click="setMailHint('已标记为可疑发件人')">举报</span>
            <span @click="markAllRead">全部标为已读</span>
          </div>
          <div v-if="mailHint" class="ml-bar-hint">{{ mailHint }}</div>
          <div class="ml-list">
            <div
              v-for="m in visibleEmails"
              :key="m.id"
              class="ml-row"
              :class="{ on: selectedMail && selectedMail.id === m.id, unread: m.unread && !readIds.has(m.id) }"
              @click="pickMail(m)"
            >
              <div class="ml-r-top">
                <span class="ml-star">{{ m.star ? '★' : '☆' }}</span>
                <span class="ml-from">{{ m.from.split(' ')[0] }}</span>
                <span class="ml-time">{{ m.time }}</span>
              </div>
              <div class="ml-subj">{{ m.subject }}</div>
            </div>
            <div v-if="!visibleEmails.length" class="ml-empty">当前文件夹暂无邮件</div>
          </div>
        </div>

        <!-- 右侧阅读与回复窗格 -->
        <div v-if="selectedMail" class="ml-view">
          <div class="ml-v-head">
            <h2>{{ selectedMail.subject }}</h2>
            <table class="ml-v-meta">
              <tbody>
                <tr><td class="k">发件人：</td><td><b>{{ selectedMail.from }}</b></td></tr>
                <tr><td class="k">时　间：</td><td>2026年12月10日 {{ selectedMail.time }}</td></tr>
                <tr><td class="k">收件人：</td><td>陈工 &lt;chen@company.cn&gt;</td></tr>
              </tbody>
            </table>
          </div>

          <div class="ml-v-body">
            <pre>{{ selectedMail.body }}</pre>

            <!-- 钓鱼邮件诱导按钮 -->
            <div v-if="selectedMail.phishing" class="ml-phish-cta" @click="triggerTrap('mail_phishing')">
              {{ selectedMail.btn }}
            </div>

            <!-- 客户报价回复区 -->
            <div v-else-if="selectedMail.kind === 'client'" class="ml-reply-box">
              <div class="ml-rb-head">快速回复：王经理</div>
              <div v-if="game.tasks[2].detail.sentQuote" class="ml-sent-ok">✔ 报价邮件已发送给王经理</div>
              <form v-else class="ml-rb-form" @submit.prevent="sendQuote">
                <input
                  v-model="quoteText"
                  type="text"
                  placeholder="请输入核对后的 Q4 季度总报价金额"
                  spellcheck="false"
                />
                <div v-if="replyErr" class="ml-reply-err">{{ replyErr }}</div>
                <button type="submit" class="default">发送回复</button>
              </form>
            </div>

            <!-- 主管周报提交区 -->
            <div v-else-if="selectedMail.kind === 'boss'" class="ml-reply-box">
              <div class="ml-rb-head">快速回复：张主管</div>
              <div v-if="game.tasks[4].detail.sentWeekly" class="ml-sent-ok">
                ✔ 本周周报已发送给张主管
              </div>
              <div v-else class="ml-boss-submit">
                <div class="ml-att" :class="{ ok: game.tasks[3].done }">
                  <template v-if="game.tasks[3].done">
                    📎 附件：<b>{{ game.flags.weeklyFileName || '本周周报.txt' }}</b>
                  </template>
                  <template v-else>
                    ⚠ 尚未检测到本地保存的本周周报附件
                  </template>
                </div>
                <input v-model="weeklyNote" type="text" placeholder="附言：主管好，本周周报请查收" spellcheck="false" />
                <div v-if="replyErr" class="ml-reply-err">{{ replyErr }}</div>
                <button type="button" class="default" @click="sendWeekly">发送周报</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </WebAdShell>
</template>

<style>
.ml-page {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
  color: #222;
}
.ml-head {
  padding: 8px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(90deg, #1b5fa8, #2a7ad1);
  color: #fff;
}
.ml-logo {
  font-size: 12pt;
}
.ml-logo span {
  font-size: 8.5pt;
  opacity: 0.88;
  margin-left: 8px;
}
.ml-top-tools {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 8pt;
}
.ml-fake-notif {
  padding: 3px 9px;
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.22);
  display: flex;
  align-items: center;
  gap: 5px;
}
.ml-red-dot {
  padding: 0 5px;
  border-radius: 8px;
  background: #ff2424;
  color: #fff;
  font-size: 7pt;
  font-weight: 800;
}
.ml-red-dot.sm {
  margin-left: auto;
}

.ml-shell {
  flex: 1;
  display: flex;
  min-height: 480px;
}
.ml-side {
  flex: none;
  width: 152px;
  padding: 10px 8px;
  background: #f4f7fb;
  border-right: 1px solid #dbe4ef;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ml-side-btns {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  margin-bottom: 8px;
}
.ml-sb-btn {
  padding: 5px 0;
  text-align: center;
  border-radius: 3px;
  border: 1px solid #c4d3e3;
  background: #fff;
  font-size: 8.5pt;
  font-weight: 700;
  color: #2b4c72;
}
.ml-sb-btn.primary {
  background: #2374cf;
  border-color: #1a5ba8;
  color: #fff;
}
.ml-folder {
  padding: 5px 8px;
  border-radius: 3px;
  font-size: 8.5pt;
  display: flex;
  align-items: center;
  color: #334;
}
.ml-folder b,
.ml-folder span {
  margin-left: auto;
  font-size: 7.5pt;
  color: #7a8896;
}
.ml-folder.on {
  background: #dcebfa;
  color: #144a88;
  font-weight: 700;
}
.ml-folder.on b {
  color: #144a88;
}
.ml-folder.sep {
  margin-top: 6px;
  padding-top: 8px;
  border-top: 1px solid #e0e8f0;
}
.ml-folder:hover:not(.on) {
  background: #eaf2fa;
}
.ml-side-ad {
  margin-top: auto;
  padding: 6px;
  border-radius: 4px;
  border: 1px solid #e6d2b8;
  background: #fff9f0;
  font-size: 8pt;
  color: #9e3e08;
}
.ml-side-ad-img {
  width: 100%;
  height: 56px;
  object-fit: cover;
  border-radius: 2px;
  margin-bottom: 4px;
  display: block;
}

.ml-mid {
  flex: none;
  width: 268px;
  border-right: 1px solid #dbe4ef;
  display: flex;
  flex-direction: column;
}
.ml-toolbar {
  padding: 6px 8px;
  background: #f8fafd;
  border-bottom: 1px solid #e0e8f0;
  display: flex;
  gap: 8px;
  font-size: 7.5pt;
  color: #556;
}
.ml-toolbar span {
  padding: 2px 5px;
  border: 1px solid #d5dfe9;
  border-radius: 2px;
  background: #fff;
}
.ml-list {
  flex: 1;
  overflow-y: auto;
}
.ml-row {
  padding: 8px 10px;
  border-bottom: 1px solid #edf2f7;
}
.ml-row:hover {
  background: #f5f9fe;
}
.ml-row.on {
  background: #e1effd;
  border-left: 3px solid #2b7cd3;
}
.ml-row.unread .ml-subj {
  font-weight: 700;
  color: #111;
}
.ml-r-top {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 8pt;
  color: #6b7b8c;
  margin-bottom: 3px;
}
.ml-star {
  color: #e6a820;
}
.ml-time {
  margin-left: auto;
}
.ml-subj {
  font-size: 8.5pt;
  color: #334;
  line-height: 15px;
}

.ml-view {
  flex: 1;
  min-width: 0;
  padding: 14px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.ml-v-head {
  padding-bottom: 10px;
  border-bottom: 1px solid #e2e8ef;
}
.ml-v-head h2 {
  margin: 0 0 8px;
  font-size: 12pt;
  color: #162a42;
}
.ml-v-meta {
  border-collapse: collapse;
  font-size: 8pt;
  color: #556;
}
.ml-v-meta td {
  padding: 2px 4px 2px 0;
}
.ml-v-meta td.k {
  color: #8895a2;
  white-space: nowrap;
}
.ml-v-body pre {
  margin: 0 0 16px;
  white-space: pre-wrap;
  font: 9.5pt/19px 'Microsoft YaHei', sans-serif;
  color: #222;
}
.ml-phish-cta {
  display: inline-block;
  padding: 9px 22px;
  border-radius: 4px;
  background: linear-gradient(180deg, #ff5638, #d92616);
  color: #fff;
  font-weight: 700;
  font-size: 9.5pt;
}
.ml-reply-box {
  padding: 12px 14px;
  border: 1px solid #d2dde8;
  border-radius: 3px;
  background: #f8fafd;
}
.ml-rb-head {
  font-weight: 700;
  font-size: 8.5pt;
  color: #244060;
  margin-bottom: 8px;
}
.ml-rb-form,
.ml-boss-submit {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ml-rb-form input,
.ml-boss-submit input {
  height: 28px;
  padding: 0 8px;
  border: 1px solid #b8c6d4;
  background: #fff;
  font-size: 9pt;
}
.ml-att {
  padding: 6px 8px;
  border-radius: 3px;
  background: #fff6ea;
  border: 1px solid #f0cba0;
  color: #8f460c;
  font-size: 8.5pt;
}
.ml-att.ok {
  background: #eaf9ee;
  border-color: #98d8a8;
  color: #1c7a32;
}
.ml-sent-ok {
  padding: 7px 10px;
  border-radius: 3px;
  background: #eaf9ee;
  border: 1px solid #98d8a8;
  color: #1c7a32;
  font-weight: 700;
  font-size: 8.5pt;
}
.ml-empty {
  padding: 28px 12px;
  text-align: center;
  font-size: 8.5pt;
  color: #8895a2;
}
.ml-bar-hint {
  padding: 4px 10px;
  background: #fff9e6;
  border-bottom: 1px solid #ead89c;
  font-size: 7.5pt;
  color: #7c5608;
}
.ml-reply-err {
  font-size: 8pt;
  color: #c82214;
}
.ml-fake-notif,
.ml-sb-btn,
.ml-folder,
.ml-side-ad,
.ml-toolbar span,
.ml-row,
.ml-phish-cta {
  cursor: pointer;
}
</style>
