<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { clubApi } from '../../api/club'
import { applicationApi } from '../../api/application'
import type { Club, Application } from '../../types'
import { statusMap } from '../../utils'

const auth = useAuthStore()
const club = ref<Club | null>(null)
const applications = ref<Application[]>([])
const total = ref(0)
const loading = ref(true)
const statusCounts = ref<Record<string, number>>({})

onMounted(async () => {
  // 找到当前用户管理的社团
  const { data: clubList } = await clubApi.list({ page_size: 50 })
  club.value = clubList.items.find(c => c.organizer_id === auth.user?.id) || null

  if (club.value) {
    const { data } = await applicationApi.clubList(club.value.id)
    applications.value = data.items
    total.value = data.total

    // 统计各状态
    for (const app of data.items) {
      statusCounts.value[app.status] = (statusCounts.value[app.status] || 0) + 1
    }
  }
  loading.value = false
})
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-6">社团管理</h1>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="!club" class="text-center py-20 text-gray-400">你还没有管理的社团，请联系管理员分配。</div>
    <div v-else>
      <!-- 社团信息卡 -->
      <div class="bg-white rounded-xl border p-6 mb-6">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-lg font-bold text-gray-900">{{ club.name }}</h2>
            <p class="text-sm text-gray-500">{{ club.category }} · {{ club.recruitment_status === 'open' ? '招新中' : '已关闭' }}</p>
          </div>
          <router-link to="/org/club/edit" class="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700 no-underline">编辑社团</router-link>
        </div>
      </div>

      <!-- 统计卡片 -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div class="bg-white rounded-xl border p-4 text-center">
          <div class="text-2xl font-bold text-gray-900">{{ total }}</div>
          <div class="text-sm text-gray-500">总报名</div>
        </div>
        <div class="bg-white rounded-xl border p-4 text-center">
          <div class="text-2xl font-bold text-yellow-600">{{ statusCounts['pending'] || 0 }}</div>
          <div class="text-sm text-gray-500">待审核</div>
        </div>
        <div class="bg-white rounded-xl border p-4 text-center">
          <div class="text-2xl font-bold text-green-600">{{ statusCounts['accepted'] || 0 }}</div>
          <div class="text-sm text-gray-500">已录取</div>
        </div>
        <div class="bg-white rounded-xl border p-4 text-center">
          <div class="text-2xl font-bold text-purple-600">{{ statusCounts['interview_notified'] || 0 }}</div>
          <div class="text-sm text-gray-500">待面试</div>
        </div>
      </div>

      <!-- 最近报名 -->
      <div class="bg-white rounded-xl border">
        <div class="flex items-center justify-between p-4 border-b">
          <h3 class="font-semibold">最近报名</h3>
          <router-link to="/org/applications" class="text-sm text-indigo-600 no-underline">查看全部 →</router-link>
        </div>
        <div v-if="applications.length === 0" class="p-8 text-center text-gray-400">暂无报名</div>
        <div v-else>
          <div v-for="app in applications.slice(0, 5)" :key="app.id"
            class="flex items-center justify-between p-4 border-b last:border-b-0 hover:bg-gray-50">
            <div>
              <span class="font-medium text-gray-900">{{ app.user_name }}</span>
              <span class="text-sm text-gray-500 ml-2">{{ app.user_student_id }} · {{ app.user_college }}</span>
            </div>
            <div class="flex items-center gap-3">
              <span :class="['text-xs px-2 py-1 rounded-full', statusMap[app.status]?.color]">
                {{ statusMap[app.status]?.label }}
              </span>
              <router-link :to="`/org/applications/${app.id}`" class="text-sm text-indigo-600 no-underline">查看</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
