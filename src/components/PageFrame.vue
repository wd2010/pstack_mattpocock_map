<template>
  <div class="page-frame">
    <iframe :src="src" :title="title" frameborder="0" allow="fullscreen"></iframe>
  </div>
</template>

<script setup>
defineProps({
  src: { type: String, required: true },
  title: { type: String, default: '页面' }
})
</script>

<style scoped>
.page-frame {
  position: absolute;
  inset: 0;
}
.page-frame iframe {
  width: 100%;
  height: 100%;
  border: 0;
  display: block;
  background: #fff;
}
</style>
