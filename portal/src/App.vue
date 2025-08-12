<template>
  <Layout />
</template>

<script setup>
import Layout from './components/Layout.vue'
</script>

<style>
@import '@/assets/base.css';

body {
  font-family: 'Roboto', sans-serif;
  font-weight: bold;
  background-color: var(--color-bg);
  color: var(--color-text);
  min-height: 100vh;
  transition: background-color 0.3s ease, color 0.3s ease;
  margin: 0;
  padding: 0;
}
</style>