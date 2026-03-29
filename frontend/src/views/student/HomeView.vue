<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { clubApi } from '../../api/club'
import { useAuthStore } from '../../stores/auth'
import type { Club } from '../../types'
import { categories, recruitmentStatusMap } from '../../utils'

const auth = useAuthStore()

const clubs = ref<Club[]>([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const selectedCategory = ref('')
const selectedStatus = ref('')
const keyword = ref('')

async function fetchClubs() {
  loading.value = true
  try {
    const { data } = await clubApi.list({
      category: selectedCategory.value || undefined,
      status: selectedStatus.value || undefined,
      keyword: keyword.value || undefined,
      page: page.value,
      page_size: 12,
    })
    clubs.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

onMounted(fetchClubs)
watch([selectedCategory, selectedStatus], () => { page.value = 1; fetchClubs() })

function handleSearch() { page.value = 1; fetchClubs() }
</script>

<template>
  <div>
    <!-- 顶部横幅 -->
    <div class="bg-gradient-to-r from-indigo-600 to-purple-600 rounded-xl p-8 mb-6 text-white">
      <h1 class="text-3xl font-bold mb-2">发现你的社团</h1>
      <p class="text-indigo-100 mb-4">浏览校内所有社团，或让 AI 为你智能推荐</p>
      <router-link :to="auth.isLoggedIn ? '/recommend' : '/login'"
        class="inline-flex items-center gap-2 bg-white text-indigo-600 px-5 py-2.5 rounded-lg font-medium hover:bg-indigo-50 transition no-underline">
        ✨ {{ auth.isLoggedIn ? 'AI 帮我推荐' : '登录后获取 AI 推荐' }}
      </router-link>
    </div>

    <!-- 筛选栏 -->
    <div class="flex flex-wrap items-center gap-3 mb-6">
      <div class="flex items-center gap-2">
        <select v-model="selectedCategory"
          class="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none">
          <option value="">全部分类</option>
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
        <select v-model="selectedStatus"
          class="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none">
          <option value="">全部状态</option>
          <option value="open">招新中</option>
          <option value="upcoming">即将开始</option>
          <option value="closed">已结束</option>
        </select>
      </div>
      <div class="flex-1 flex gap-2 min-w-[200px]">
        <input v-model="keyword" @keyup.enter="handleSearch" placeholder="搜索社团名称..."
          class="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none" />
        <button @click="handleSearch" class="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700 transition cursor-pointer">搜索</button>
      </div>
      <div class="text-sm text-gray-500">共 {{ total }} 个社团</div>
    </div>

    <!-- 社团卡片网格 -->
    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="clubs.length === 0" class="text-center py-20 text-gray-400">暂无社团数据</div>
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
      <router-link
        v-for="club in clubs" :key="club.id"
        :to="`/club/${club.id}`"
        class="bg-white rounded-xl border border-gray-200 hover:shadow-lg hover:border-indigo-200 transition-all p-5 no-underline group"
      >
        <div class="flex items-start justify-between mb-3">
          <div class="w-12 h-12 bg-indigo-100 rounded-lg flex items-center justify-center text-xl">
            {{ club.name[0] }}
          </div>
          <span :class="['text-xs px-2 py-1 rounded-full font-medium', recruitmentStatusMap[club.recruitment_status]?.color || 'bg-gray-100']">
            {{ recruitmentStatusMap[club.recruitment_status]?.label || club.recruitment_status }}
          </span>
        </div>
        <h3 class="text-lg font-semibold text-gray-900 group-hover:text-indigo-600 transition-colors mb-1">{{ club.name }}</h3>
        <p class="text-sm text-gray-500 mb-3 line-clamp-2">{{ club.summary }}</p>
        <div class="flex flex-wrap gap-1.5">
          <span class="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">{{ club.category }}</span>
          <span v-for="tag in club.tags.slice(0, 3)" :key="tag"
            class="text-xs bg-indigo-50 text-indigo-600 px-2 py-0.5 rounded">{{ tag }}</span>
        </div>
      </router-link>
    </div>

    <!-- 分页 -->
    <div v-if="total > 12" class="flex justify-center gap-2 mt-8">
      <button @click="page > 1 && (page--, fetchClubs())" :disabled="page <= 1"
        class="px-4 py-2 border rounded-lg text-sm disabled:opacity-50 hover:bg-gray-50 cursor-pointer">上一页</button>
      <span class="px-4 py-2 text-sm text-gray-600">第 {{ page }} 页 / 共 {{ Math.ceil(total / 12) }} 页</span>
      <button @click="page < Math.ceil(total / 12) && (page++, fetchClubs())" :disabled="page >= Math.ceil(total / 12)"
        class="px-4 py-2 border rounded-lg text-sm disabled:opacity-50 hover:bg-gray-50 cursor-pointer">下一页</button>
    </div>
  </div>
</template>
