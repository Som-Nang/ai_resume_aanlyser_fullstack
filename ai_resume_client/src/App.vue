<template>
  <div class="app-container">
    <div class="content-wrapper">
      <ResumeAnalyzer />
    </div>
  </div>
</template>

<script setup>
import ResumeAnalyzer from './components/ResumeAnalyzer.vue';
</script>

<style scoped>
.app-container {
  width: 100%;
  min-height: 100vh;
  padding: 20px;
}

.content-wrapper {
  max-width: 1000px;
  margin: 0 auto;
}
</style>
