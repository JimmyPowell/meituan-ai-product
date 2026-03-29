// 用户
export interface User {
  id: number
  username: string
  name: string
  student_id: string
  college: string
  grade: string
  phone: string
  role: 'student' | 'organizer' | 'admin' | 'super_admin'
  bio?: string
  avatar_url?: string
  tags: string[]
  created_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

// 社团
export interface Club {
  id: number
  name: string
  description: string
  summary: string
  logo_url?: string
  category: string
  contact_info?: string
  recruitment_status: 'open' | 'upcoming' | 'closed'
  recruitment_desc?: string
  recruitment_quota?: number
  recruitment_deadline?: string
  organizer_id?: number
  tags: string[]
  created_at: string
}

export interface ClubListResponse {
  items: Club[]
  total: number
  page: number
  page_size: number
}

// 报名
export interface Application {
  id: number
  user_id: number
  club_id: number
  status: 'pending' | 'approved' | 'rejected' | 'interview_notified' | 'accepted' | 'not_accepted'
  self_intro: string
  reason: string
  experience?: string
  reject_reason?: string
  interview_time?: string
  interview_location?: string
  interview_notes?: string
  created_at: string
  updated_at: string
  user_name?: string
  user_student_id?: string
  user_college?: string
  club_name?: string
}

// 通知
export interface Notification {
  id: number
  user_id: number
  title: string
  content: string
  type: string
  related_id?: number
  is_read: boolean
  created_at: string
}

// AI 推荐
export interface RecommendItem {
  club_id: number
  club_name: string
  match_score: number
  reason: string
  tags: string[]
}

export interface RecommendResponse {
  summary: string
  recommendations: RecommendItem[]
  cached: boolean
}

// 管理员统计
export interface Stats {
  total_users: number
  total_clubs: number
  total_applications: number
  total_accepted: number
  clubs_recruiting: number
  clubs_closed: number
  applications_by_status: Record<string, number>
  top_clubs: { id: number; name: string; application_count: number }[]
}
