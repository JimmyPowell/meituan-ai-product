<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { applicationApi } from '../../api/application'
import type { Application } from '../../types'
import { statusMap, formatDate } from '../../utils'

const applications = ref<Application[]>([])
const loading = ref(true)
const withdrawingId = ref<number | null>(null)

async function fetchApplications() {
  const { data } = await applicationApi.myList()
  applications.value = data
  loading.value = false
}

async function handleWithdraw(app: Application) {
  if (!confirm(`确定撤销对「${app.club_name}」的报名吗？`)) return
  withdrawingId.value = app.id
  try {
    await applicationApi.withdraw(app.id)
    applications.value = applications.value.filter(a => a.id !== app.id)
  } finally {
    withdrawingId.value = null
  }
}

onMounted(fetchApplications)
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <h1 class="text-xl font-bold text-gray-900 mb-6">我的报名</h1>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="applications.length === 0" class="text-center py-20">
      <div class="text-gray-400 mb-4">暂无报名记录</div>
      <router-link to="/" class="text-indigo-600 no-underline">去浏览社团 →</router-link>
    </div>
    <div v-else class="space-y-4">
      <div v-for="app in applications" :key="app.id"
        class="bg-white rounded-xl border border-gray-200 p-5">
        <div class="flex items-center justify-between mb-3">
          <div>
            <h3 class="font-semibold text-gray-900">{{ app.club_name }}</h3>
            <p class="text-sm text-gray-500">{{ formatDate(app.created_at) }}</p>
          </div>
          <div class="flex items-center gap-3">
            <span :class="['text-xs px-3 py-1 rounded-full font-medium', statusMap[app.status]?.color]">
              {{ statusMap[app.status]?.label || app.status }}
            </span>
            <button
              v-if="app.status === 'pending'"
              @click="handleWithdraw(app)"
              :disabled="withdrawingId === app.id"
              class="text-xs px-3 py-1 rounded-full border border-red-200 text-red-500 hover:bg-red-50 hover:border-red-300 transition cursor-pointer disabled:opacity-50"
            >
              {{ withdrawingId === app.id ? '撤销中...' : '撤销报名' }}
            </button>
          </div>
        </div>

        <!-- 面试信息 -->
        <div v-if="app.status === 'interview_notified' && app.interview_time"
          class="bg-purple-50 rounded-lg p-3 mb-3 text-sm">
          <div class="font-medium text-purple-800 mb-1">📋 面试通知</div>
          <div class="text-purple-700">
            <div>时间：{{ formatDate(app.interview_time) }}</div>
            <div>地点：{{ app.interview_location }}</div>
            <div v-if="app.interview_notes">注意事项：{{ app.interview_notes }}</div>
          </div>
        </div>

        <!-- 拒绝理由 -->
        <div v-if="app.status === 'rejected' && app.reject_reason"
          class="bg-red-50 rounded-lg p-3 text-sm text-red-700">
          拒绝理由：{{ app.reject_reason }}
        </div>

        <!-- 录取 -->
        <div v-if="app.status === 'accepted'" class="bg-green-50 rounded-lg p-3 text-sm text-green-700">
          🎉 恭喜你已被录取！
        </div>
      </div>
    </div>
  </div>
</template>
