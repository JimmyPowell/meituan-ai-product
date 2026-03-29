<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { recommendApi } from '../../api/recommend'
import type { RecommendItem } from '../../types'

const auth = useAuthStore()
const recommendations = ref<RecommendItem[]>([])
const loading = ref(false)
const streamText = ref('')
const useStream = ref(true)
const error = ref('')
const cached = ref(false)

async function fetchRecommendation() {
  error.value = ''
  recommendations.value = []
  streamText.value = ''
  loading.value = true

  if (useStream.value) {
    // 流式推荐
    try {
      await recommendApi.streamFetch(
        auth.token,
        (chunk) => { streamText.value += chunk },
        () => {
          loading.value = false
          // 尝试解析最终结果
          try {
            let text = streamText.value.trim()
            if (text.startsWith('```')) {
              const lines = text.split('\n')
              text = lines.slice(1, -1).join('\n')
            }
            recommendations.value = JSON.parse(text)
          } catch {
            // 保持流式文本展示
          }
        },
        (err) => { error.value = err; loading.value = false },
      )
    } catch (e: any) {
      error.value = e.message || '推荐服务异常'
      loading.value = false
    }
  } else {
    // 非流式推荐
    try {
      const { data } = await recommendApi.get()
      recommendations.value = data.recommendations
      cached.value = data.cached
    } catch (e: any) {
      error.value = e.response?.data?.detail || '推荐服务异常'
    } finally {
      loading.value = false
    }
  }
}
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <div class="bg-gradient-to-r from-purple-600 to-indigo-600 rounded-xl p-8 mb-6 text-white">
      <h1 class="text-2xl font-bold mb-2">✨ AI 智能推荐</h1>
      <p class="text-purple-100 mb-4">基于你的兴趣标签和自我描述，AI 为你推荐最匹配的社团</p>
      <div class="flex items-center gap-4">
        <label class="flex items-center gap-2 cursor-pointer">
          <input type="checkbox" v-model="useStream" class="accent-white" />
          <span class="text-sm">流式输出</span>
        </label>
      </div>
    </div>

    <!-- 提示设置标签 -->
    <div v-if="!auth.user?.tags?.length && !auth.user?.bio" class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
      <p class="text-yellow-800 text-sm">请先在
        <router-link to="/my/profile" class="text-indigo-600 font-medium">个人信息</router-link>
        中设置兴趣标签或填写自我描述，AI 才能为你推荐。
      </p>
    </div>

    <div class="text-center mb-6">
      <button @click="fetchRecommendation" :disabled="loading"
        class="px-8 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 disabled:opacity-50 transition cursor-pointer text-lg">
        {{ loading ? '推荐中...' : '开始推荐' }}
      </button>
    </div>

    <div v-if="error" class="bg-red-50 text-red-600 p-4 rounded-lg mb-4">{{ error }}</div>

    <!-- 流式输出展示 -->
    <div v-if="useStream && streamText && !recommendations.length" class="bg-white rounded-xl border p-6">
      <div class="text-sm text-gray-500 mb-2">AI 正在思考...</div>
      <pre class="whitespace-pre-wrap text-sm text-gray-700 font-mono leading-relaxed">{{ streamText }}</pre>
    </div>

    <!-- 推荐结果卡片 -->
    <div v-if="recommendations.length" class="space-y-4">
      <div v-if="cached" class="text-sm text-gray-400 text-center">（来自缓存，修改兴趣标签可获取新推荐）</div>
      <div v-for="(item, index) in recommendations" :key="item.club_id"
        class="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition">
        <div class="flex items-start justify-between mb-3">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center font-bold text-indigo-600">
              {{ index + 1 }}
            </div>
            <div>
              <h3 class="font-semibold text-gray-900">{{ item.club_name }}</h3>
              <div class="flex gap-1 mt-1">
                <span v-for="tag in item.tags" :key="tag" class="text-xs bg-indigo-50 text-indigo-600 px-2 py-0.5 rounded">{{ tag }}</span>
              </div>
            </div>
          </div>
          <div class="text-right">
            <div class="text-2xl font-bold" :class="item.match_score >= 80 ? 'text-green-600' : item.match_score >= 60 ? 'text-yellow-600' : 'text-gray-600'">
              {{ item.match_score }}
            </div>
            <div class="text-xs text-gray-400">匹配度</div>
          </div>
        </div>
        <p class="text-sm text-gray-600 leading-relaxed">{{ item.reason }}</p>
        <div class="mt-3 flex gap-2">
          <router-link :to="`/club/${item.club_id}`" class="text-sm text-indigo-600 hover:text-indigo-700 no-underline">查看详情 →</router-link>
          <router-link :to="`/club/${item.club_id}/apply`" class="text-sm text-green-600 hover:text-green-700 no-underline">立即报名 →</router-link>
        </div>
      </div>
    </div>
  </div>
</template>
