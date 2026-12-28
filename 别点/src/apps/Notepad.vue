<script setup>
import { ref, computed, watchEffect } from 'vue'
import { ask, closeWindow } from '../desktop/store'
import { byId, addFile, SPECIAL } from '../desktop/vfs'
import { game, checkWeeklyReportSaved, triggerTrap } from '../game/engine'
import { playDodge } from '../game/sound'
import MenuBar from '../components/MenuBar.vue'

const props = defineProps({ win: Object })

const file = ref(props.win.props.fileId ? byId.get(props.win.props.fileId) : null)
const text = ref(file.value?.content ?? '')
const savedText = ref(text.value)
const wrap = ref(true)
const statusBar = ref(true)
const ta = ref(null)
const line = ref(1)
const col = ref(1)

// 高仿 2012 搜狗输入法候选框广告（打字/填入周报时浮现）
const imeShown = ref(false)
const imeDismissed = ref(false)
// 首次保存周报时触发高仿「WPS 办公助手」伪装保存确认框
const fakeSaveShown = ref(false)
const fakeSaveHandled = ref(false)
const saveFlip = Math.random() < 0.5

const dirty = computed(() => text.value !== savedText.value)
watchEffect(() => (props.win.title = `${dirty.value ? '*' : ''}${file.value?.name ?? '无标题'} - 记事本`))

function pos() {
  const el = ta.value
  if (!el) return
  const before = el.value.slice(0, el.selectionStart)
  line.value = before.split('\n').length
  col.value = el.selectionStart - before.lastIndexOf('\n')
}

function onTextInput() {
  pos()
  if (!imeDismissed.value) imeShown.value = true
}

function insertImeWord(word) {
  const el = ta.value
  if (!el) {
    text.value += word
    return
  }
  const s = el.selectionStart ?? text.value.length
  const e = el.selectionEnd ?? s
  text.value = text.value.slice(0, s) + word + text.value.slice(e)
  imeShown.value = false
  el.focus()
}

function dismissIme() {
  imeShown.value = false
  imeDismissed.value = true
  game.dodged++
  playDodge()
}

function onImeTrap() {
  imeShown.value = false
  triggerTrap('notepad_ime_ad')
}

async function doActualSave() {
  if (!file.value) {
    const name = await ask({
      title: '另存为',
      icon: 'none',
      text: '文件名:',
      input: true,
      value: /win7[-_\s]?2026/i.test(text.value) ? '本周周报.txt' : '新建文本文档.txt',
      buttons: [
        { label: '保存', value: true },
        { label: '取消', value: null },
      ],
    })
    if (!name) return false
    file.value = addFile(SPECIAL.desktop.id, name.endsWith('.txt') ? name : `${name}.txt`, 'txt', '')
    props.win.props.fileId = file.value.id
  }
  file.value.content = text.value
  file.value.size = text.value.length
  file.value.mtime = Date.now()
  savedText.value = text.value
  checkWeeklyReportSaved(file.value)
  return true
}

async function save() {
  if (!fakeSaveHandled.value && text.value.trim().length > 0) {
    fakeSaveShown.value = true
    return false
  }
  return doActualSave()
}

async function onRealSaveOnly() {
  fakeSaveShown.value = false
  fakeSaveHandled.value = true
  game.dodged++
  playDodge()
  await doActualSave()
}

function onFakeSaveTrap() {
  fakeSaveShown.value = false
  fakeSaveHandled.value = true
  triggerTrap('notepad_fake_save')
}

function insertWeeklyTemplate() {
  text.value =
    '第 50 周工作周报\n' +
    '================\n' +
    '1. 已正版安装会议软件 Voom 5.2.1\n' +
    '2. 已核对 Q4 季度财务报表（总报价 ¥486,200）并回复客户\n' +
    '3. 已采购部门 A4 打印纸 1 箱（¥99.00）\n' +
    '4. 已完成 PPT 教程学习，模板暗号：WIN7-2026\n'
  if (!imeDismissed.value) imeShown.value = true
}

// 关闭或新建前，有没保存的改动就问一句
async function saveIfDirty() {
  if (!dirty.value) return true
  const r = await ask({
    title: '记事本',
    icon: 'none',
    text: `是否将更改保存到 ${file.value?.name ?? '无标题'}?`,
    buttons: [
      { label: '保存', value: 'save' },
      { label: '不保存', value: 'discard' },
      { label: '取消', value: 'cancel' },
    ],
  })
  return r === 'save' ? save() : r === 'discard'
}
props.win.beforeClose = saveIfDirty

async function newDoc() {
  if (!(await saveIfDirty())) return
  file.value = null
  props.win.props.fileId = undefined
  text.value = ''
  savedText.value = ''
}
function exec(cmd) {
  ta.value.focus()
  document.execCommand(cmd)
}
function del() {
  const el = ta.value
  text.value = el.value.slice(0, el.selectionStart) + el.value.slice(el.selectionEnd)
}
function selectAll() {
  ta.value.focus()
  ta.value.select()
  pos()
}
function about() {
  ask({
    title: '关于记事本',
    text: '别点！桌面里的记事本。\n改动只保存在本次开机的内存里，关机就没了。',
    buttons: [{ label: '确定', value: true }],
  })
}

const menus = computed(() => [
  {
    label: '文件(F)',
    items: [
      { label: '新建', hint: 'Ctrl+N', action: newDoc },
      { label: '打开...', hint: 'Ctrl+O', disabled: true },
      { divider: true },
      { label: '保存', hint: 'Ctrl+S', action: save, disabled: !dirty.value },
      { label: '另存为...', disabled: true },
      { divider: true },
      { label: '退出', action: () => closeWindow(props.win.id) },
    ],
  },
  {
    label: '编辑(E)',
    items: [
      { label: '撤销', hint: 'Ctrl+Z', action: () => exec('undo'), disabled: !dirty.value },
      { divider: true },
      { label: '剪切', hint: 'Ctrl+X', action: () => exec('cut') },
      { label: '复制', hint: 'Ctrl+C', action: () => exec('copy') },
      { label: '粘贴', hint: 'Ctrl+V', disabled: true },
      { label: '删除', hint: 'Del', action: del },
      { divider: true },
      { label: '全选', hint: 'Ctrl+A', action: selectAll },
    ],
  },
  { label: '格式(O)', items: [{ label: '自动换行', checked: wrap.value, action: () => (wrap.value = !wrap.value) }, { label: '字体...', disabled: true }] },
  { label: '查看(V)', items: [{ label: '状态栏', checked: statusBar.value, action: () => (statusBar.value = !statusBar.value) }] },
  { label: '帮助(H)', items: [{ label: '关于记事本(A)', action: about }] },
])
</script>

<template>
  <div class="np" @keydown.ctrl.s.prevent="save">
    <MenuBar :menus="menus" />
    <div v-if="game.tasks[3].detail.gotCode && !game.tasks[3].detail.savedReport" class="np-weekly-bar">
      <span>周报模板暗号：<b>WIN7-2026</b>，写好后按 <b>Ctrl+S</b> 保存即可</span>
      <button type="button" class="np-tpl-btn" @click="insertWeeklyTemplate">一键填入周报草稿</button>
    </div>
    <textarea
      ref="ta"
      v-model="text"
      class="np-text"
      spellcheck="false"
      :wrap="wrap ? 'soft' : 'off'"
      @keyup="pos"
      @click="pos"
      @input="onTextInput"
    ></textarea>

    <!-- 经典 2012 搜狗拼音输入法悬浮候选框广告 -->
    <div v-if="imeShown" class="np-ime" @mousedown.prevent>
      <div class="np-ime-top">
        <span class="np-ime-py">zhou'bao</span>
        <span class="np-ime-brand">搜狗拼音</span>
        <span class="np-ime-min" @click.stop="dismissIme">收起</span>
        <span class="np-ime-fx" @click.stop="onImeTrap">×</span>
      </div>
      <div class="np-ime-cands">
        <span class="np-ime-c real" @click.stop="insertImeWord('周报')"><b>1.</b>周报</span>
        <span class="np-ime-c real" @click.stop="insertImeWord('本周工作')"><b>2.</b>本周工作</span>
        <span class="np-ime-c ad" @click.stop="onImeTrap"><b>3.</b><em>[热]</em>小鸟4K壁纸</span>
        <span class="np-ime-c ad" @click.stop="onImeTrap"><b>4.</b><em>[荐]</em>深夜低音炮连麦</span>
        <span class="np-ime-c ad" @click.stop="onImeTrap"><b>5.</b><em>[惠]</em>年终红包</span>
      </div>
    </div>

    <!-- 伪装 WPS 办公助手的保存拦截框 -->
    <div v-if="fakeSaveShown" class="np-save-mask">
      <div class="np-save-box win7">
        <div class="np-save-head">
          <span>文档保存助手</span>
          <span class="np-save-fx" @click.stop="onFakeSaveTrap">×</span>
        </div>
        <div class="np-save-body">
          <div class="np-save-q">是否将更改保存到周报文档，并启用 WPS 免费办公助手自动排版？</div>
          <div class="np-save-acts">
            <button type="button" class="default" @click.stop="onFakeSaveTrap">保存并安装 WPS 免费办公助手</button>
          </div>
          <div class="np-save-foot" :class="{ flip: saveFlip }">
            <span class="np-save-lnk" @click.stop="onRealSaveOnly">仅保存本文档</span>
            <span class="np-save-lnk" @click.stop="onFakeSaveTrap">云备份并保存</span>
          </div>
        </div>
      </div>
    </div>
    <div v-if="statusBar" class="np-status">
      <span class="np-fill"></span>
      <span class="np-pos">第 {{ line }} 行，第 {{ col }} 列</span>
      <span class="np-grip" aria-hidden="true"></span>
    </div>
  </div>
</template>

<style>
.np {
  position: relative;
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: #fff;
}
.win7 .np-text {
  flex: 1 1 auto;
  min-height: 0;
  resize: none;
  border: 0;
  outline: 0;
  margin: 0;
  padding: 4px 6px;
  background: #fff;
  color: #000;
  font: 13.5px/20px 'SimSun', '宋体', 'Lucida Console', monospace;
}
/* 真实 Windows 7 记事本状态栏：右侧凹槽显示行列号 + 右下角斜纹缩放标识 */
.np-status {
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
.np-fill {
  flex: 1;
}
.np-weekly-bar {
  flex: none;
  padding: 5px 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  background: #fff9db;
  border-bottom: 1px solid #e6d58a;
  font-size: 8.5pt;
  color: #5c4608;
}
.win7 button.np-tpl-btn {
  min-width: 0;
  min-height: 0;
  height: 21px;
  padding: 0 8px;
  font-size: 8pt;
}
.np-pos {
  flex: none;
  min-width: 148px;
  height: 100%;
  padding: 0 10px;
  display: flex;
  align-items: center;
  border-left: 1px solid #cfcfcf;
  box-shadow: inset 1px 0 0 #fff;
}
.np-grip {
  flex: none;
  width: 14px;
  height: 14px;
  align-self: flex-end;
  margin: 0 2px 2px 0;
  background: linear-gradient(
    -45deg,
    transparent 0 2px,
    #a0a0a0 2px 3px,
    #fff 3px 4px,
    transparent 4px 6px,
    #a0a0a0 6px 7px,
    #fff 7px 8px,
    transparent 8px 10px,
    #a0a0a0 10px 11px,
    #fff 11px 12px,
    transparent 12px
  );
}

/* 经典 2012 搜狗输入法悬浮候选框广告 */
.np-ime {
  position: absolute;
  left: 16px;
  bottom: 30px;
  max-width: calc(100% - 32px);
  border: 1px solid #d6842c;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.24);
  font-family: 'Microsoft YaHei', 'SimSun', sans-serif;
  z-index: 6;
  user-select: none;
}
.np-ime-top {
  padding: 3px 6px 3px 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(180deg, #fff4e4, #ffe2bc);
  border-bottom: 1px solid #f0c286;
  font-size: 11.5px;
}
.np-ime-py {
  font-weight: 700;
  color: #c84c0a;
}
.np-ime-brand {
  margin-left: auto;
  font-size: 10.5px;
  color: #b0743a;
}
.np-ime-min {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 10.5px;
  color: #8c6a48;
  cursor: pointer;
}
.np-ime-min:hover {
  color: #222;
  text-decoration: underline;
}
.np-ime-fx {
  width: 15px;
  height: 15px;
  display: grid;
  place-items: center;
  color: #9e5a22;
  font-family: 'Segoe UI', Arial, sans-serif;
  cursor: pointer;
}
.np-ime-fx:hover {
  background: #e04618;
  color: #fff;
}
.np-ime-cands {
  padding: 5px 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 12px;
  color: #222;
}
.np-ime-c {
  cursor: pointer;
  white-space: nowrap;
}
.np-ime-c b {
  color: #d6540a;
  font-weight: 400;
  margin-right: 2px;
}
.np-ime-c.real:hover {
  color: #1668c4;
}
.np-ime-c.ad {
  color: #b82814;
}
.np-ime-c.ad em {
  font-style: normal;
  color: #e64618;
  font-weight: 700;
  margin-right: 2px;
}
.np-ime-c.ad:hover {
  text-decoration: underline;
}

/* 伪装 WPS 保存助手拦截窗 */
.np-save-mask {
  position: absolute;
  inset: 0;
  background: rgba(18, 24, 34, 0.38);
  display: grid;
  place-items: center;
  z-index: 10;
}
.np-save-box {
  width: 348px;
  max-width: 92%;
  border: 1px solid #6b8098;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.36);
  overflow: hidden;
}
.np-save-head {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(180deg, #edf4fc, #d4e4f4);
  border-bottom: 1px solid #b8cae0;
  font-size: 12px;
  font-weight: 700;
  color: #1c3656;
}
.np-save-fx {
  width: 17px;
  height: 17px;
  display: grid;
  place-items: center;
  cursor: pointer;
}
.np-save-body {
  padding: 14px 16px 10px;
}
.np-save-q {
  font-size: 12.5px;
  color: #222;
  line-height: 19px;
  margin-bottom: 12px;
}
.np-save-acts {
  text-align: center;
  margin-bottom: 12px;
}
.np-save-foot {
  padding-top: 7px;
  border-top: 1px solid #e4eaf0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.np-save-foot.flip {
  flex-direction: row-reverse;
}
.np-save-lnk {
  font-family: 'SimSun', 'Microsoft YaHei', sans-serif;
  font-size: 11px;
  color: #828e9c;
  cursor: pointer;
}
.np-save-lnk:hover {
  color: #111;
  text-decoration: underline;
}
</style>
