<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { clubApi } from '../../api/club'
import { useAuthStore } from '../../stores/auth'
import type { Club } from '../../types'
import { recruitmentStatusMap, formatDate } from '../../utils'

const route = useRoute()
const auth = useAuthStore()
const club = ref<Club | null>(null)
const loading = ref(true)

onMounted(async () => {
  const { data } = await clubApi.getById(Number(route.params.id))
  club.value = data
  loading.value = false
})
</script>

<template>
  <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
  <div v-else-if="club" class="max-w-3xl mx-auto">
    <router-link to="/" class="text-sm text-indigo-600 hover:text-indigo-700 mb-4 inline-block no-underline">← 返回列表</router-link>

    <div class="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <!-- 头部 -->
      <div class="bg-gradient-to-r from-indigo-600 to-purple-600 p-8 text-white">
        <div class="flex items-center gap-4">
          <div class="w-16 h-16 bg-white/20 rounded-xl flex items-center justify-center text-3xl">
            {{ club.name[0] }}
          </div>
          <div>
            <h1 class="text-2xl font-bold">{{ club.name }}</h1>
            <div class="flex items-center gap-2 mt-1">
              <span class="text-sm bg-white/20 px-2 py-0.5 rounded">{{ club.category }}</span>
              <span :class="['text-sm px-2 py-0.5 rounded', club.recruitment_status === 'open' ? 'bg-green-400/30' : 'bg-white/20']">
                {{ recruitmentStatusMap[club.recruitment_status]?.label }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div class="p-8 space-y-6">
        <div>
          <h2 class="text-lg font-semibold text-gray-900 mb-2">社团简介</h2>
          <p class="text-gray-600 leading-relaxed whitespace-pre-wrap">{{ club.description }}</p>
        </div>

        <div>
          <h2 class="text-lg font-semibold text-gray-900 mb-2">标签</h2>
          <div class="flex flex-wrap gap-2">
            <span v-for="tag in club.tags" :key="tag"
              class="bg-indigo-50 text-indigo-600 px-3 py-1 rounded-full text-sm">{{ tag }}</span>
          </div>
        </div>

        <div v-if="club.recruitment_desc">
          <h2 class="text-lg font-semibold text-gray-900 mb-2">招新说明</h2>
          <p class="text-gray-600">{{ club.recruitment_desc }}</p>
        </div>

        <div class="grid grid-cols-2 gap-4 bg-gray-50 rounded-lg p-4">
          <div v-if="club.recruitment_quota">
            <span class="text-sm text-gray-500">招新名额</span>
            <p class="font-semibold text-gray-900">{{ club.recruitment_quota }} 人</p>
          </div>
          <div v-if="club.recruitment_deadline">
            <span class="text-sm text-gray-500">截止时间</span>
            <p class="font-semibold text-gray-900">{{ formatDate(club.recruitment_deadline) }}</p>
          </div>
          <div v-if="club.contact_info">
            <span class="text-sm text-gray-500">联系方式</span>
            <p class="font-semibold text-gray-900">{{ club.contact_info }}</p>
          </div>
        </div>

        <router-link
          v-if="club.recruitment_status === 'open' && auth.isLoggedIn"
          :to="`/club/${club.id}/apply`"
          class="block w-full text-center py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition no-underline"
        >立即报名</router-link>
        <router-link
          v-else-if="club.recruitment_status === 'open' && !auth.isLoggedIn"
          to="/login"
          class="block w-full text-center py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition no-underline"
        >登录后报名</router-link>
        <div v-else class="text-center py-3 bg-gray-100 text-gray-500 rounded-lg">该社团暂未开放招新</div>
      </div>
    </div>
  </div>
</template>
