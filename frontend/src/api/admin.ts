import api from '.'
import type { User, Club, Stats } from '../types'

export const adminApi = {
  listUsers(params?: { keyword?: string; role?: string }) {
    return api.get<User[]>('/admin/users', { params })
  },

  assignRole(userId: number, role: string) {
    return api.put<User>(`/admin/users/${userId}/role`, { role })
  },

  createClub(data: {
    name: string; description: string; summary: string;
    category: string; tags?: string[]; logo_url?: string; contact_info?: string
  }) {
    return api.post<Club>('/admin/clubs', data)
  },

  deleteClub(id: number) {
    return api.delete(`/admin/clubs/${id}`)
  },

  assignOrganizer(clubId: number, userId: number) {
    return api.put<Club>(`/admin/clubs/${clubId}/organizer`, { user_id: userId })
  },

  getStats() {
    return api.get<Stats>('/admin/stats')
  },
}
