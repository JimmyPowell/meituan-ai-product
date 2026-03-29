<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { clubApi } from '../../api/club'
import { applicationApi } from '../../api/application'
import type { Application } from '../../types'
import { statusMap, formatDate } from '../../utils'

const auth = useAuthStore()
const applications = ref<Application[]>([])
const total = ref(0)
const loading = ref(true)
const clubId = ref(0)
const selectedStatus = ref('')

async function fetchApps() {
  if (!clubId.value) return
  loading.value = true
  const { data } = await applicationApi.clubList(clubId.value, selectedStatus.value || undefined)
  applications.value = data.items
  total.value = data.total
  loading.value = false
}

onMounted(async () => {
  const { data: clubList } = await clubApi.list({ page_size: 50 })
  const myClub = clubList.items.find(c => c.organizer_id === auth.user?.id)
  if (myClub) {
    clubId.value = myClub.id
    await fetchApps()
  } else {
    loading.value = false
  }
})

watch(selectedStatus, fetchApps)
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-xl font-bold text-gray-900">报名管理</h1>
      <select v-model="selectedStatus" class="px-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none">
        <option value="">全部状态</option>
        <option value="pending">待审核</option>
        <option value="approved">审核通过</option>
        <option value="rejected">审核不通过</option>
        <option value="interview_notified">已通知面试</option>
        <option value="accepted">已录取</option>
        <option value="not_accepted">未录取</option>
      </select>
    </div>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="applications.length === 0" class="text-center py-20 text-gray-400">暂无报名申请</div>
    <div v-else class="bg-white rounded-xl border overflow-hidden">
      <table class="w-full">
        <thead class="bg-gray-50 text-sm text-gray-500">
          <tr>
            <th class="text-left p-4">申请人</th>
            <th class="text-left p-4">学号</th>
            <th class="text-left p-4">学院</th>
            <th class="text-left p-4">状态</th>
            <th class="text-left p-4">申请时间</th>
            <th class="text-left p-4">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="app in applications" :key="app.id" class="border-t hover:bg-gray-50">
            <td class="p-4 font-medium text-gray-900">{{ app.user_name }}</td>
            <td class="p-4 text-sm text-gray-600">{{ app.user_student_id }}</td>
            <td class="p-4 text-sm text-gray-600">{{ app.user_college }}</td>
            <td class="p-4">
              <span :class="['text-xs px-2 py-1 rounded-full', statusMap[app.status]?.color]">
                {{ statusMap[app.status]?.label }}
              </span>
            </td>
            <td class="p-4 text-sm text-gray-500">{{ formatDate(app.created_at) }}</td>
            <td class="p-4">
              <router-link :to="`/org/applications/${app.id}`" class="text-sm text-indigo-600 no-underline">详情</router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
