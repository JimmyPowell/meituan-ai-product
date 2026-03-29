<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { recommendApi } from '../../api/recommend'
import type { RecommendItem } from '../../types'

const auth = useAuthStore()
const recommendations = ref<RecommendItem[]>([])
const summary = ref('')
const useStream = ref(true)
const error = ref('')
const cached = ref(false)
const phase = ref<'idle' | 'loading' | 'streaming' | 'done'>('idle')

// 流式文本拆分
const streamSummary = ref('')
const streamJsonRaw = ref('')

async function fetchRecommendation() {
  error.value = ''
  recommendations.value = []
  summary.value = ''
  streamSummary.value = ''
  streamJsonRaw.value = ''

  if (useStream.value) {
    phase.value = 'loading'
    // 短暂显示加载动画后开始流式
    setTimeout(() => { if (phase.value === 'loading') phase.value = 'streaming' }, 500)

    let fullText = ''
    let jsonStarted = false

    try {
      await recommendApi.streamFetch(
        auth.token,
        (chunk) => {
          phase.value = 'streaming'
          fullText += chunk

          // 分离 summary 和 JSON
          if (fullText.includes('===JSON_START===')) {
            jsonStarted = true
            streamSummary.value = fullText.split('===JSON_START===')[0].trim()
            const afterStart = fullText.split('===JSON_START===')[1] || ''
            streamJsonRaw.value = afterStart.replace('===JSON_END===', '').trim()
          } else if (!jsonStarted) {
            streamSummary.value = fullText
          }
        },
        () => {
          // 完成：解析 JSON
          try {
            let jsonStr = ''
            if (fullText.includes('===JSON_START===') && fullText.includes('===JSON_END===')) {
              jsonStr = fullText.split('===JSON_START===')[1].split('===JSON_END===')[0].trim()
            } else {
              // 兜底
              const start = fullText.indexOf('[')
              const end = fullText.lastIndexOf(']')
              if (start >= 0 && end > start) {
                jsonStr = fullText.substring(start, end + 1)
              }
            }
            if (jsonStr) {
              recommendations.value = JSON.parse(jsonStr)
            }
            summary.value = streamSummary.value
          } catch {
            // 解析失败，保持 summary 展示
            summary.value = streamSummary.value || fullText
          }
          phase.value = 'done'
        },
        (err) => { error.value = err; phase.value = 'idle' },
      )
    } catch (e: any) {
      error.value = e.message || '推荐服务异常'
      phase.value = 'idle'
    }
  } else {
    // 非流式
    phase.value = 'loading'
    try {
      const { data } = await recommendApi.get()
      recommendations.value = data.recommendations
      summary.value = data.summary || ''
      cached.value = data.cached
      phase.value = 'done'
    } catch (e: any) {
      error.value = e.response?.data?.detail || '推荐服务异常'
      phase.value = 'idle'
    }
  }
}
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <!-- 头部 -->
    <div class="bg-gradient-to-r from-purple-600 to-indigo-600 rounded-xl p-8 mb-6 text-white">
      <h1 class="text-2xl font-bold mb-2">✨ AI 智能推荐</h1>
      <p class="text-purple-100 mb-4">基于你的兴趣标签和自我描述，AI 为你推荐最匹配的社团</p>
      <label class="flex items-center gap-2 cursor-pointer text-sm">
        <input type="checkbox" v-model="useStream" class="accent-white w-4 h-4" />
        <span>流式输出（实时显示推荐过程）</span>
      </label>
    </div>

    <!-- 提示设置标签 -->
    <div v-if="!auth.user?.tags?.length && !auth.user?.bio" class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
      <p class="text-yellow-800 text-sm">请先在
        <router-link to="/my/profile" class="text-indigo-600 font-medium">个人信息</router-link>
        中设置兴趣标签或填写自我描述，AI 才能为你推荐。
      </p>
    </div>

    <!-- 开始按钮 -->
    <div class="text-center mb-6">
      <button @click="fetchRecommendation" :disabled="phase === 'loading' || phase === 'streaming'"
        class="px-8 py-3 bg-indigo-600 text-white rounded-xl font-medium hover:bg-indigo-700 disabled:opacity-50 transition cursor-pointer text-lg shadow-lg shadow-indigo-200">
        {{ phase === 'loading' || phase === 'streaming' ? '推荐中...' : '开始推荐' }}
      </button>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="bg-red-50 text-red-600 p-4 rounded-lg mb-4">{{ error }}</div>

    <!-- Loading 状态 -->
    <div v-if="phase === 'loading'" class="bg-white rounded-xl border p-8 text-center">
      <div class="inline-flex items-center gap-3">
        <div class="w-5 h-5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
        <span class="text-gray-600">正在根据你的兴趣进行智能推荐，请稍候...</span>
      </div>
    </div>

    <!-- 流式输出：AI 对话 -->
    <div v-if="phase === 'streaming' && streamSummary" class="bg-white rounded-xl border p-6 mb-4">
      <div class="flex items-start gap-3">
        <div class="w-8 h-8 bg-indigo-100 rounded-full flex items-center justify-center text-sm flex-shrink-0">🤖</div>
        <div class="flex-1">
          <div class="text-sm text-gray-400 mb-1">AI 推荐助手</div>
          <p class="text-gray-700 leading-relaxed whitespace-pre-wrap">{{ streamSummary }}</p>
          <div v-if="!recommendations.length" class="mt-3 flex items-center gap-2 text-sm text-indigo-500">
            <div class="w-3 h-3 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
            正在生成推荐列表...
          </div>
        </div>
      </div>
    </div>

    <!-- 结果展示 -->
    <div v-if="phase === 'done' || recommendations.length">
      <!-- AI 总结对话 -->
      <div v-if="summary" class="bg-white rounded-xl border p-6 mb-4">
        <div class="flex items-start gap-3">
          <div class="w-8 h-8 bg-indigo-100 rounded-full flex items-center justify-center text-sm flex-shrink-0">🤖</div>
          <div class="flex-1">
            <div class="text-sm text-gray-400 mb-1">AI 推荐助手</div>
            <p class="text-gray-700 leading-relaxed whitespace-pre-wrap">{{ summary }}</p>
          </div>
        </div>
      </div>

      <div v-if="cached" class="text-sm text-gray-400 text-center mb-3">（来自缓存，修改兴趣标签可获取新推荐）</div>

      <!-- 推荐卡片 -->
      <div class="space-y-4">
        <div v-for="(item, index) in recommendations" :key="item.club_id"
          class="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-all">
          <div class="flex items-start justify-between mb-3">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-lg flex items-center justify-center font-bold text-lg"
                :class="index === 0 ? 'bg-yellow-100 text-yellow-700' : index === 1 ? 'bg-gray-100 text-gray-600' : index === 2 ? 'bg-orange-100 text-orange-700' : 'bg-indigo-50 text-indigo-600'">
                {{ index + 1 }}
              </div>
              <div>
                <h3 class="font-semibold text-gray-900 text-lg">{{ item.club_name }}</h3>
                <div class="flex gap-1.5 mt-1">
                  <span v-for="tag in item.tags" :key="tag" class="text-xs bg-indigo-50 text-indigo-600 px-2 py-0.5 rounded">{{ tag }}</span>
                </div>
              </div>
            </div>
            <div class="text-right">
              <div class="text-2xl font-bold" :class="item.match_score >= 80 ? 'text-green-600' : item.match_score >= 60 ? 'text-yellow-600' : 'text-gray-500'">
                {{ item.match_score }}<span class="text-sm font-normal text-gray-400">分</span>
              </div>
            </div>
          </div>
          <p class="text-sm text-gray-600 leading-relaxed mb-3">{{ item.reason }}</p>
          <div class="flex gap-3">
            <router-link :to="`/club/${item.club_id}`" class="text-sm text-indigo-600 hover:text-indigo-700 no-underline font-medium">查看详情 →</router-link>
            <router-link :to="`/club/${item.club_id}/apply`" class="text-sm text-green-600 hover:text-green-700 no-underline font-medium">立即报名 →</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
