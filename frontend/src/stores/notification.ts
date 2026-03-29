import { defineStore } from 'pinia'
import { ref } from 'vue'
import { notificationApi } from '../api/notification'

export const useNotificationStore = defineStore('notification', () => {
  const unreadCount = ref(0)

  async function fetchUnreadCount() {
    try {
      const { data } = await notificationApi.unreadCount()
      unreadCount.value = data.count
    } catch {
      // ignore
    }
  }

  return { unreadCount, fetchUnreadCount }
})
