<template>
  <div class="app-shell">
    <nav class="float-switch">
      <RouterLink
        to="/pstack"
        class="sw-btn"
        :class="{ active: route.name === 'pstack' }"
        title="pstack 地图"
      >
        <img src="/pstack-logo.png" alt="pstack" />
      </RouterLink>
      <RouterLink
        to="/mattpocock"
        class="sw-btn"
        :class="{ active: route.name === 'mattpocock' }"
        title="Matt Pocock skills 地图"
      >
        <img src="/mattpocock-logo.png" alt="Matt Pocock" />
      </RouterLink>
    </nav>
    <main class="page-area">
      <div class="page-holder" v-show="route.name === 'pstack'">
        <PstackPage />
      </div>
      <div class="page-holder" v-show="route.name === 'mattpocock'">
        <MattpocockPage />
      </div>
    </main>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import PstackPage from './components/PstackPage.vue'
import MattpocockPage from './components/MattpocockPage.vue'

const route = useRoute()
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html,
body,
#app {
  height: 100%;
  overflow: hidden;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  background: #fff;
}

.app-shell {
  height: 100%;
}

/* 右上角悬浮迷你切换器：仅两个图标，不占布局空间 */
.float-switch {
  position: fixed;
  top: 10px;
  right: 12px;
  z-index: 9999;
  display: flex;
  gap: 6px;
  padding: 5px;
  background: rgba(22, 24, 29, 0.82);
  backdrop-filter: blur(6px);
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.18);
}

.sw-btn {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.45;
  filter: grayscale(1);
  transition: opacity 0.15s ease, filter 0.15s ease, box-shadow 0.15s ease;
}

.sw-btn img {
  width: 26px;
  height: 26px;
  object-fit: cover;
  border-radius: 6px;
  display: block;
}

.sw-btn:hover {
  opacity: 0.85;
  filter: none;
}

.sw-btn.active {
  opacity: 1;
  filter: none;
  box-shadow: 0 0 0 2px #4f8cff;
}

.page-area {
  position: relative;
  height: 100%;
  overflow: hidden;
}

.page-holder {
  position: absolute;
  inset: 0;
}
</style>
