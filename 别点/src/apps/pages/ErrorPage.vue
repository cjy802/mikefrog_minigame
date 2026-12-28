<script setup>
import { ref } from 'vue'

defineProps({ url: String })
const diagnosed = ref(false)
</script>

<template>
  <div class="err-page">
    <h1>Internet Explorer 无法显示该网页</h1>
    <div class="err-body">
      <p>您正在查找的页面当前不可用。网站可能遇到技术问题，或者您需要调整浏览器设置。</p>
      <ul>
        <li>地址可能拼写错误。</li>
        <li>该网页已不存在，或者暂时无法访问。</li>
      </ul>
      <p class="err-url">{{ url }}</p>
      <div class="err-actions">
        <span class="err-more">详细信息 &#9662;</span>
        <button type="button" @click="diagnosed = true">诊断连接问题(C)</button>
        <span v-if="diagnosed" class="err-result">Windows 网络诊断: 未发现问题</span>
      </div>
    </div>
  </div>
</template>

<style>
.err-page {
  padding: 56px 64px;
  color: #333;
}
.err-page h1 {
  margin: 0 0 34px;
  font-size: 20pt;
  font-weight: 400;
  color: #1e395b;
}
.err-body p,
.err-body li {
  line-height: 20px;
}
.err-body ul {
  padding-left: 40px;
}
.err-url {
  margin-top: 22px;
  color: #6b7b8c;
}
.err-actions {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 18px;
}
.err-actions button {
  min-width: 150px;
}
.err-result {
  color: #2d7d2f;
}
</style>
