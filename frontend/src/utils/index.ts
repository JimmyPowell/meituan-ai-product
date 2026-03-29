// 报名状态映射
export const statusMap: Record<string, { label: string; color: string }> = {
  pending: { label: '待审核', color: 'bg-yellow-100 text-yellow-800' },
  approved: { label: '审核通过', color: 'bg-blue-100 text-blue-800' },
  rejected: { label: '审核不通过', color: 'bg-red-100 text-red-800' },
  interview_notified: { label: '面试通知', color: 'bg-purple-100 text-purple-800' },
  accepted: { label: '已录取', color: 'bg-green-100 text-green-800' },
  not_accepted: { label: '未录取', color: 'bg-gray-100 text-gray-800' },
}

// 社团分类
export const categories = ['学术科技', '文化艺术', '体育运动', '公益志愿', '创新创业', '生活娱乐']

// 招新状态
export const recruitmentStatusMap: Record<string, { label: string; color: string }> = {
  open: { label: '招新中', color: 'bg-green-100 text-green-800' },
  upcoming: { label: '即将开始', color: 'bg-blue-100 text-blue-800' },
  closed: { label: '已结束', color: 'bg-gray-100 text-gray-800' },
}

// 格式化日期
export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit',
  })
}

// 角色名称
export const roleMap: Record<string, string> = {
  student: '学生',
  organizer: '社团组织者',
  admin: '管理员',
  super_admin: '超级管理员',
}
