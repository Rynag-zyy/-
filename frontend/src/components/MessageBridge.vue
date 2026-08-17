<script setup lang="ts">
import { useMessage } from 'naive-ui'
import { setMessageApi } from '../utils/message'

setMessageApi(useMessage())
</script>

<template>
  <span style="display: none" />
</template>