<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { applicationApi } from '../../api/application'
import type { Application } from '../../types'
import { statusMap, formatDate } from '../../utils'

const route = useRoute()
const app = ref<Application | null>(null)
const loading = ref(true)
const actionLoading = ref(false)
const rejectReason = ref('')
const showRejectModal = ref(false)
const interviewForm = ref({ interview_time: '', interview_location: '', interview_notes: '' })
const showInterviewModal = ref(false)

onMounted(async () => {
  const { data } = await applicationApi.getById(Number(route.params.id))
  app.value = data
  loading.value = false
})

async function approve() {
  actionLoading.value = true
  await applicationApi.review(app.value!.id, { status: 'approved' })
  app.value!.status = 'approved'
  actionLoading.value = false
}

async function reject() {
  actionLoading.value = true
  await applicationApi.review(app.value!.id, { status: 'rejected', reject_reason: rejectReason.value })
  app.value!.status = 'rejected'
  showRejectModal.value = false
  actionLoading.value = false
}

async function sendInterview() {
  actionLoading.value = true
  await applicationApi.interview(app.value!.id, interviewForm.value)
  app.value!.status = 'interview_notified'
  showInterviewModal.value = false
  actionLoading.value = false
}

async function admit(status: string) {
  actionLoading.value = true
  await applicationApi.admit(app.value!.id, { status })
  app.value!.status = status as any
  actionLoading.value = false
}
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <router-link to="/org/applications" class="text-sm text-indigo-600 mb-4 inline-block no-underline">← 返回列表</router-link>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="app" class="space-y-4">
      <div class="bg-white rounded-xl border p-6">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h1 class="text-lg font-bold text-gray-900">{{ app.user_name }} 的报名申请</h1>
            <p class="text-sm text-gray-500">{{ app.user_student_id }} · {{ app.user_college }} · {{ formatDate(app.created_at) }}</p>
          </div>
          <span :class="['text-sm px-3 py-1 rounded-full font-medium', statusMap[app.status]?.color]">
            {{ statusMap[app.status]?.label }}
          </span>
        </div>

        <div class="space-y-4">
          <div>
            <h3 class="text-sm font-medium text-gray-500 mb-1">自我介绍</h3>
            <p class="text-gray-700 bg-gray-50 rounded-lg p-3">{{ app.self_intro }}</p>
          </div>
          <div>
            <h3 class="text-sm font-medium text-gray-500 mb-1">加入理由</h3>
            <p class="text-gray-700 bg-gray-50 rounded-lg p-3">{{ app.reason }}</p>
          </div>
          <div v-if="app.experience">
            <h3 class="text-sm font-medium text-gray-500 mb-1">相关经历</h3>
            <p class="text-gray-700 bg-gray-50 rounded-lg p-3">{{ app.experience }}</p>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="bg-white rounded-xl border p-6">
        <h3 class="font-semibold mb-4">操作</h3>

        <div v-if="app.status === 'pending'" class="flex gap-3">
          <button @click="approve" :disabled="actionLoading"
            class="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 cursor-pointer">通过</button>
          <button @click="showRejectModal = true"
            class="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 cursor-pointer">拒绝</button>
        </div>

        <div v-else-if="app.status === 'approved'" class="flex gap-3">
          <button @click="showInterviewModal = true"
            class="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 cursor-pointer">发送面试通知</button>
        </div>

        <div v-else-if="app.status === 'interview_notified'" class="flex gap-3">
          <button @click="admit('accepted')" :disabled="actionLoading"
            class="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 cursor-pointer">录取</button>
          <button @click="admit('not_accepted')" :disabled="actionLoading"
            class="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50 cursor-pointer">不录取</button>
        </div>

        <div v-else class="text-sm text-gray-500">当前状态无可执行操作</div>
      </div>
    </div>

    <!-- 拒绝弹窗 -->
    <div v-if="showRejectModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-96">
        <h3 class="font-semibold mb-3">拒绝理由</h3>
        <textarea v-model="rejectReason" rows="3" placeholder="请填写拒绝理由..."
          class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-red-500 outline-none resize-none mb-4"></textarea>
        <div class="flex justify-end gap-3">
          <button @click="showRejectModal = false" class="px-4 py-2 border rounded-lg cursor-pointer">取消</button>
          <button @click="reject" :disabled="actionLoading"
            class="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50 cursor-pointer">确认拒绝</button>
        </div>
      </div>
    </div>

    <!-- 面试通知弹窗 -->
    <div v-if="showInterviewModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-96">
        <h3 class="font-semibold mb-3">发送面试通知</h3>
        <div class="space-y-3">
          <div>
            <label class="block text-sm text-gray-500 mb-1">面试时间</label>
            <input v-model="interviewForm.interview_time" type="datetime-local"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 outline-none" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">面试地点</label>
            <input v-model="interviewForm.interview_location" placeholder="如：教学楼A302"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 outline-none" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">注意事项</label>
            <textarea v-model="interviewForm.interview_notes" rows="2" placeholder="（选填）"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 outline-none resize-none"></textarea>
          </div>
        </div>
        <div class="flex justify-end gap-3 mt-4">
          <button @click="showInterviewModal = false" class="px-4 py-2 border rounded-lg cursor-pointer">取消</button>
          <button @click="sendInterview" :disabled="actionLoading"
            class="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 cursor-pointer">发送</button>
        </div>
      </div>
    </div>
  </div>
</template>
