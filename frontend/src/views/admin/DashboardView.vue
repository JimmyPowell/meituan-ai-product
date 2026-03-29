<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api/admin'
import type { Stats } from '../../types'
import { statusMap } from '../../utils'

const stats = ref<Stats | null>(null)
const loading = ref(true)

onMounted(async () => {
  const { data } = await adminApi.getStats()
  stats.value = data
  loading.value = false
})
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-6">管理后台</h1>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="stats">
      <!-- 统计卡片 -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div class="bg-white rounded-xl border p-5">
          <div class="text-3xl font-bold text-indigo-600">{{ stats.total_users }}</div>
          <div class="text-sm text-gray-500 mt-1">总用户数</div>
        </div>
        <div class="bg-white rounded-xl border p-5">
          <div class="text-3xl font-bold text-purple-600">{{ stats.total_clubs }}</div>
          <div class="text-sm text-gray-500 mt-1">总社团数</div>
        </div>
        <div class="bg-white rounded-xl border p-5">
          <div class="text-3xl font-bold text-orange-600">{{ stats.total_applications }}</div>
          <div class="text-sm text-gray-500 mt-1">总报名数</div>
        </div>
        <div class="bg-white rounded-xl border p-5">
          <div class="text-3xl font-bold text-green-600">{{ stats.total_accepted }}</div>
          <div class="text-sm text-gray-500 mt-1">已录取</div>
        </div>
      </div>

      <div class="grid md:grid-cols-2 gap-6">
        <!-- 报名状态分布 -->
        <div class="bg-white rounded-xl border p-6">
          <h2 class="font-semibold text-gray-900 mb-4">报名状态分布</h2>
          <div class="space-y-3">
            <div v-for="(count, status) in stats.applications_by_status" :key="status" class="flex items-center justify-between">
              <span :class="['text-sm px-2 py-1 rounded-full', statusMap[status]?.color || 'bg-gray-100']">
                {{ statusMap[status]?.label || status }}
              </span>
              <div class="flex items-center gap-2">
                <div class="w-32 bg-gray-100 rounded-full h-2">
                  <div class="bg-indigo-500 h-2 rounded-full"
                    :style="{ width: `${stats.total_applications ? (count / stats.total_applications * 100) : 0}%` }"></div>
                </div>
                <span class="text-sm font-medium w-8 text-right">{{ count }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 热门社团 -->
        <div class="bg-white rounded-xl border p-6">
          <h2 class="font-semibold text-gray-900 mb-4">社团报名排行</h2>
          <div class="space-y-3">
            <div v-for="(club, index) in stats.top_clubs" :key="club.id"
              class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <span class="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold"
                  :class="index < 3 ? 'bg-indigo-100 text-indigo-600' : 'bg-gray-100 text-gray-500'">
                  {{ index + 1 }}
                </span>
                <span class="text-sm text-gray-900">{{ club.name }}</span>
              </div>
              <span class="text-sm font-medium text-gray-600">{{ club.application_count }} 人</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 快捷入口 -->
      <div class="grid md:grid-cols-2 gap-4 mt-6">
        <router-link to="/admin/users" class="bg-white rounded-xl border p-5 hover:shadow-md transition no-underline block">
          <h3 class="font-semibold text-gray-900">👥 用户管理</h3>
          <p class="text-sm text-gray-500 mt-1">管理用户角色、分配社团组织者</p>
        </router-link>
        <router-link to="/admin/clubs" class="bg-white rounded-xl border p-5 hover:shadow-md transition no-underline block">
          <h3 class="font-semibold text-gray-900">🏠 社团管理</h3>
          <p class="text-sm text-gray-500 mt-1">创建社团、绑定组织者</p>
        </router-link>
      </div>
    </div>
  </div>
</template>
