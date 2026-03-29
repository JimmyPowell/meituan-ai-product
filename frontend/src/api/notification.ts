import api from '.'
import type { Notification } from '../types'

export const notificationApi = {
  list(skip = 0, limit = 20) {
    return api.get<{ items: Notification[]; total: number }>('/notifications', {
      params: { skip, limit },
    })
  },

  unreadCount() {
    return api.get<{ count: number }>('/notifications/unread-count')
  },

  markRead(id: number) {
    return api.put(`/notifications/${id}/read`)
  },

  markAllRead() {
    return api.put('/notifications/read-all')
  },
}
