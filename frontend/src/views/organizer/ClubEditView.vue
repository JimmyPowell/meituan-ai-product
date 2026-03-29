<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { clubApi } from '../../api/club'
import type { Club } from '../../types'
import { categories } from '../../utils'

const auth = useAuthStore()
const club = ref<Club | null>(null)
const form = ref({ name: '', description: '', summary: '', category: '', contact_info: '', tags: '' })
const recruitment = ref({ recruitment_status: 'closed', recruitment_desc: '', recruitment_quota: 0 })
const loading = ref(true)
const saving = ref(false)
const message = ref('')

onMounted(async () => {
  const { data: clubList } = await clubApi.list({ page_size: 50 })
  club.value = clubList.items.find(c => c.organizer_id === auth.user?.id) || null
  if (club.value) {
    form.value = {
      name: club.value.name,
      description: club.value.description,
      summary: club.value.summary,
      category: club.value.category,
      contact_info: club.value.contact_info || '',
      tags: club.value.tags.join('、'),
    }
    recruitment.value = {
      recruitment_status: club.value.recruitment_status,
      recruitment_desc: club.value.recruitment_desc || '',
      recruitment_quota: club.value.recruitment_quota || 0,
    }
  }
  loading.value = false
})

async function saveInfo() {
  if (!club.value) return
  saving.value = true
  message.value = ''
  try {
    await clubApi.update(club.value.id, {
      ...form.value,
      tags: form.value.tags.split(/[、,，]/).map(t => t.trim()).filter(Boolean),
    })
    message.value = '社团信息已更新'
  } finally {
    saving.value = false
  }
}

async function saveRecruitment() {
  if (!club.value) return
  saving.value = true
  message.value = ''
  try {
    await clubApi.updateRecruitment(club.value.id, recruitment.value)
    message.value = '招新信息已更新'
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <router-link to="/org/dashboard" class="text-sm text-indigo-600 mb-4 inline-block no-underline">← 返回管理</router-link>
    <h1 class="text-xl font-bold text-gray-900 mb-6">编辑社团信息</h1>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else-if="!club" class="text-center py-20 text-gray-400">暂无管理的社团</div>
    <div v-else class="space-y-6">
      <div v-if="message" class="bg-green-50 text-green-700 text-sm p-3 rounded-lg">{{ message }}</div>

      <!-- 基本信息 -->
      <div class="bg-white rounded-xl border p-6 space-y-4">
        <h2 class="font-semibold">基本信息</h2>
        <div>
          <label class="block text-sm text-gray-500 mb-1">社团名称</label>
          <input v-model="form.name" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">分类</label>
          <select v-model="form.category" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none">
            <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
          </select>
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">简介摘要</label>
          <input v-model="form.summary" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">详细介绍</label>
          <textarea v-model="form.description" rows="4" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">标签（用顿号分隔）</label>
          <input v-model="form.tags" placeholder="编程、算法、AI" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">联系方式</label>
          <input v-model="form.contact_info" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
        </div>
        <button @click="saveInfo" :disabled="saving" class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 cursor-pointer">保存</button>
      </div>

      <!-- 招新设置 -->
      <div class="bg-white rounded-xl border p-6 space-y-4">
        <h2 class="font-semibold">招新设置</h2>
        <div>
          <label class="block text-sm text-gray-500 mb-1">招新状态</label>
          <select v-model="recruitment.recruitment_status" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none">
            <option value="open">招新中</option>
            <option value="upcoming">即将开始</option>
            <option value="closed">已关闭</option>
          </select>
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">招新说明</label>
          <textarea v-model="recruitment.recruitment_desc" rows="3" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">招新名额</label>
          <input v-model.number="recruitment.recruitment_quota" type="number" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
        </div>
        <button @click="saveRecruitment" :disabled="saving" class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 cursor-pointer">保存</button>
      </div>
    </div>
  </div>
</template>
