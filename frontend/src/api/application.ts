import api from '.'
import type { Application } from '../types'

export const applicationApi = {
  submit(data: { club_id: number; self_intro: string; reason: string; experience?: string }) {
    return api.post<Application>('/applications', data)
  },

  myList() {
    return api.get<Application[]>('/applications/my')
  },

  withdraw(id: number) {
    return api.delete(`/applications/${id}`)
  },

  clubList(clubId: number, status?: string) {
    return api.get<{ items: Application[]; total: number }>(`/applications/club/${clubId}`, {
      params: status ? { status } : undefined,
    })
  },

  getById(id: number) {
    return api.get<Application>(`/applications/${id}`)
  },

  review(id: number, data: { status: string; reject_reason?: string }) {
    return api.put<Application>(`/applications/${id}/review`, data)
  },

  interview(id: number, data: { interview_time: string; interview_location: string; interview_notes?: string }) {
    return api.put<Application>(`/applications/${id}/interview`, data)
  },

  admit(id: number, data: { status: string }) {
    return api.put<Application>(`/applications/${id}/admit`, data)
  },
}
