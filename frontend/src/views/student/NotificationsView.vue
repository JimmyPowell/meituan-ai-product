<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { notificationApi } from '../../api/notification'
import { useNotificationStore } from '../../stores/notification'
import type { Notification } from '../../types'
import { formatDate } from '../../utils'

const notifications = ref<Notification[]>([])
const total = ref(0)
const loading = ref(true)
const notifStore = useNotificationStore()

async function fetchNotifications() {
  const { data } = await notificationApi.list()
  notifications.value = data.items
  total.value = data.total
  loading.value = false
}

async function markRead(id: number) {
  await notificationApi.markRead(id)
  const n = notifications.value.find(n => n.id === id)
  if (n) n.is_read = true
  notifStore.fetchUnreadCount()
}

async function markAllRead() {
  await notificationApi.markAllRead()
  notifications.value.forEach(n => n.is_read = true)
  notifStore.fetchUnreadCount()
}

onMounted(fetchNotifications)
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-xl font-bold text-gray-900">通知中心</h1>
      <button @click="markAllRead" class="text-sm text-indigo-600 hover:text-indigo-700 cursor-pointer">全部标记已读</button>
    </div>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="notifications.length === 0" class="text-center py-20 text-gray-400">暂无通知</div>
    <div v-else class="space-y-3">
      <div v-for="n in notifications" :key="n.id"
        @click="!n.is_read && markRead(n.id)"
        :class="['bg-white rounded-lg border p-4 transition cursor-pointer', n.is_read ? 'border-gray-100 opacity-70' : 'border-indigo-200 shadow-sm']">
        <div class="flex items-start justify-between">
          <div class="flex items-center gap-2">
            <span v-if="!n.is_read" class="w-2 h-2 bg-indigo-600 rounded-full flex-shrink-0"></span>
            <h3 class="font-medium text-gray-900">{{ n.title }}</h3>
          </div>
          <span class="text-xs text-gray-400 whitespace-nowrap ml-2">{{ formatDate(n.created_at) }}</span>
        </div>
        <p class="text-sm text-gray-600 mt-1 whitespace-pre-wrap" :class="{ 'ml-4': !n.is_read }">{{ n.content }}</p>
      </div>
    </div>
  </div>
</template>
