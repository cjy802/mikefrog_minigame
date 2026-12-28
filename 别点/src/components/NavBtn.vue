<script setup>
// Win7 资源管理器和 IE 共用的玻璃蓝色圆形“后退/前进”按钮（带水平箭杆的真实 Win7 箭头）。
defineProps({
  dir: { type: String, default: 'back' }, // back | fwd
  disabled: Boolean,
  size: { type: Number, default: 25 },
})
defineEmits(['click'])
</script>

<template>
  <span
    class="nav-btn"
    :class="[dir, { off: disabled }]"
    :style="{ width: `${size}px`, height: `${size}px` }"
    :title="dir === 'back' ? '后退' : '前进'"
    @click="disabled || $emit('click')"
  >
    <svg class="nav-arrow" viewBox="0 0 16 16" aria-hidden="true">
      <path
        v-if="dir === 'back'"
        d="M12.5 8H4.2M7.8 4.2L3.8 8l4 3.8"
        fill="none"
        stroke="currentColor"
        stroke-width="2.1"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <path
        v-else
        d="M3.5 8h8.3M8.2 4.2L12.2 8l-4 3.8"
        fill="none"
        stroke="currentColor"
        stroke-width="2.1"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
    </svg>
  </span>
</template>

<style>
.nav-btn {
  position: relative;
  flex: none;
  box-sizing: border-box;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: #fff;
  background:
    radial-gradient(circle at 50% 92%, rgba(128, 224, 255, 0.72), transparent 58%),
    linear-gradient(180deg, #9ad4fb 0%, #57a9ec 46%, #2478cc 50%, #1c62b2 100%);
  border: 1px solid #154a84;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.75),
    inset 0 0 0 1px rgba(255, 255, 255, 0.25),
    0 1px 2px rgba(0, 0, 0, 0.28);
  transition:
    filter 0.12s,
    box-shadow 0.12s;
}
.nav-btn::before {
  content: '';
  position: absolute;
  left: 3px;
  right: 3px;
  top: 2px;
  height: 44%;
  border-radius: 50% 50% 42% 42%;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.65), rgba(255, 255, 255, 0.08));
  pointer-events: none;
}
.nav-btn:not(.off):hover {
  background:
    radial-gradient(circle at 50% 92%, rgba(168, 240, 255, 0.88), transparent 60%),
    linear-gradient(180deg, #b6e2ff 0%, #6cbcf5 46%, #2e8ce0 50%, #2472c8 100%);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.85),
    0 0 7px rgba(105, 198, 255, 0.88);
}
.nav-btn:not(.off):active {
  background: linear-gradient(180deg, #6bb9f0 0%, #287cce 48%, #14549e 52%, #1d64b0 100%);
}
.nav-arrow {
  position: relative;
  width: 14px;
  height: 14px;
  filter: drop-shadow(0 1px 1px rgba(0, 24, 58, 0.45));
}
/* 禁用态：Win7 标志性的半透明磨砂玻璃圆形（自然融入 Aero 玻璃栏） */
.nav-btn.off {
  color: rgba(65, 86, 108, 0.55);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.62) 0%, rgba(226, 236, 246, 0.48) 50%, rgba(196, 212, 228, 0.42) 100%);
  border-color: rgba(58, 84, 112, 0.45);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.72),
    0 1px 0 rgba(255, 255, 255, 0.35);
}
.nav-btn.off::before {
  opacity: 0.45;
}
.nav-btn.off .nav-arrow {
  filter: none;
}
</style>
