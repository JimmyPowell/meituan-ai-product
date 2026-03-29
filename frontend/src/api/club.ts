import api from '.'
import type { Club, ClubListResponse } from '../types'

export const clubApi = {
  list(params?: {
    category?: string; status?: string; keyword?: string;
    tag?: string; page?: number; page_size?: number
  }) {
    return api.get<ClubListResponse>('/clubs', { params })
  },

  getById(id: number) {
    return api.get<Club>(`/clubs/${id}`)
  },

  update(id: number, data: Partial<Club> & { tags?: string[] }) {
    return api.put<Club>(`/clubs/${id}`, data)
  },

  updateRecruitment(id: number, data: {
    recruitment_status: string; recruitment_desc?: string;
    recruitment_quota?: number; recruitment_deadline?: string
  }) {
    return api.put<Club>(`/clubs/${id}/recruitment`, data)
  },
}
