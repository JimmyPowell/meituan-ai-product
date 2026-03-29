import api from '.'
import type { User, LoginResponse } from '../types'

export const authApi = {
  register(data: {
    username: string; password: string; name: string;
    student_id: string; college: string; grade: string; phone: string
  }) {
    return api.post<User>('/auth/register', data)
  },

  login(data: { username: string; password: string }) {
    return api.post<LoginResponse>('/auth/login', data)
  },

  getMe() {
    return api.get<User>('/auth/me')
  },

  updateProfile(data: Partial<Pick<User, 'name' | 'college' | 'grade' | 'phone' | 'bio' | 'avatar_url'>>) {
    return api.put<User>('/auth/profile', data)
  },

  updateTags(tags: string[]) {
    return api.put<User>('/auth/tags', { tags })
  },
}
