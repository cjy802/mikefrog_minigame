<script setup>
import { ref, computed, onMounted } from 'vue'
import { openApp, openNode, shutdown } from '../desktop/store'
import { requestGameShutdown } from '../game/engine'
import { APPS, START_ITEMS } from '../desktop/apps'
import { SPECIAL } from '../desktop/vfs'
import AppIcon from './AppIcon.vue'
import MenuList from './MenuList.vue'

const all = ref(false) // 显示“所有程序”还是最近使用的程序
const q = ref('')
const powerOpen = ref(false)
const previewIcon = ref(null) // 悬停右侧常用位置时，顶部玻璃相框实时切换对应图标（Win7 标志特性）

const list = computed(() => {
  const ids = all.value ? Object.keys(APPS).filter((id) => id !== 'dialog' && id !== 'installer') : START_ITEMS
  const k = q.value.trim().toLowerCase()
  return ids
    .map((id) => ({ id, name: APPS[id].name, icon: APPS[id].icon }))
    .filter((it) => !k || it.name.toLowerCase().includes(k) || it.id.includes(k))
})
const searching = computed(() => q.value.trim().length > 0)

const rightGroups = [
  [
    { name: '陈', icon: 'user', run: () => openNode(SPECIAL.user) },
    { name: '文档', icon: 'lib-documents', run: () => openNode(SPECIAL.documents) },
    { name: '图片', icon: 'lib-pictures', run: () => openNode(SPECIAL.pictures) },
    { name: '音乐', icon: 'lib-music', run: () => openNode(SPECIAL.music) },
  ],
  [{ name: '计算机', icon: 'computer', run: () => openApp('explorer', { loc: 'computer' }) }],
  [
    { name: '控制面板', icon: 'control', disabled: true },
    { name: '设备和打印机', icon: 'computer', disabled: true },
    { name: '默认程序', icon: 'exe', disabled: true },
    { name: '帮助和支持', icon: 'dlg-info', disabled: true },
  ],
]

const powerItems = [
  { label: '切换用户', disabled: true },
  { label: '注销', action: () => shutdown('logoff') },
  { label: '锁定', disabled: true },
  { label: '重新启动', action: () => shutdown('restart') },
  { label: '睡眠', disabled: true },
]

const input = ref(null)
onMounted(() => input.value?.focus())
</script>

<template>
  <div class="start-menu" @contextmenu.prevent>
    <div class="sm-left-col">
      <div class="sm-left">
        <div class="sm-list">
          <div v-for="it in list" :key="it.id" class="sm-item" @click="openApp(it.id)">
            <AppIcon :name="it.icon" :size="32" />
            <span class="sm-name">{{ it.name }}</span>
          </div>
          <div v-if="!list.length" class="sm-empty">没有与搜索条件匹配的项目。</div>
        </div>

        <div v-if="!searching" class="sm-all" @click="all = !all">
          <span class="sm-all-arrow" :class="{ back: all }"></span>
          <span>{{ all ? '返回' : '所有程序' }}</span>
        </div>
      </div>

      <div class="sm-search">
        <label class="sm-search-box">
          <input
            ref="input"
            v-model="q"
            type="text"
            placeholder="搜索程序和文件"
            spellcheck="false"
            @keydown.enter="list[0] && openApp(list[0].id)"
          />
          <span class="sm-search-ico" aria-hidden="true">
            <svg width="14" height="14" viewBox="0 0 16 16">
              <circle cx="9.6" cy="6.2" r="4.3" fill="none" stroke="#2568a8" stroke-width="1.6" />
              <path d="M6.4 9.5L2.2 13.7" stroke="#2568a8" stroke-width="1.8" stroke-linecap="round" />
            </svg>
          </span>
        </label>
      </div>
    </div>

    <div class="sm-right" @mouseleave="previewIcon = null">
      <!-- 探出开始菜单顶边的经典 Win7 玻璃相框头像 -->
      <div class="sm-avatar-dock">
        <div class="sm-avatar-inner" :class="{ 'is-folder-preview': !!previewIcon }">
          <AppIcon :name="previewIcon || 'user-tile'" :size="48" />
        </div>
      </div>

      <template v-for="(grp, gi) in rightGroups" :key="gi">
        <div v-if="gi > 0" class="sm-sep"></div>
        <div
          v-for="l in grp"
          :key="l.name"
          class="sm-link"
          :class="{ disabled: l.disabled }"
          @mouseenter="previewIcon = l.icon"
          @click="l.run && l.run()"
        >
          <span>{{ l.name }}</span>
        </div>
      </template>

      <div class="sm-spacer"></div>
      <div class="sm-power">
        <div v-if="powerOpen" class="sm-power-menu win7" @mouseleave="powerOpen = false">
          <MenuList :items="powerItems" />
        </div>
        <button class="sm-power-btn" @click="requestGameShutdown()">关机</button>
        <button class="sm-power-arrow" title="更多选项" @click="powerOpen = !powerOpen"><span></span></button>
      </div>
    </div>
  </div>
</template>
