<script setup lang="ts">
import { onMounted } from 'vue'
import AppHeader from './AppHeader.vue'
import { useAuthStore } from '../../stores/auth'
import { useNotificationStore } from '../../stores/notification'

const auth = useAuthStore()
const notif = useNotificationStore()

onMounted(async () => {
  if (auth.isLoggedIn) {
    await auth.fetchUser()
    await notif.fetchUnreadCount()
    // 定期刷新未读数
    setInterval(() => notif.fetchUnreadCount(), 30000)
  }
})
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <AppHeader />
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <router-view />
    </main>
  </div>
</template>
