<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { clubApi } from '../../api/club'
import { applicationApi } from '../../api/application'
import type { Club } from '../../types'

const route = useRoute()
const router = useRouter()
const club = ref<Club | null>(null)
const form = ref({ self_intro: '', reason: '', experience: '' })
const loading = ref(false)
const error = ref('')

onMounted(async () => {
  const { data } = await clubApi.getById(Number(route.params.id))
  club.value = data
})

async function handleSubmit() {
  error.value = ''
  loading.value = true
  try {
    await applicationApi.submit({
      club_id: Number(route.params.id),
      self_intro: form.value.self_intro,
      reason: form.value.reason,
      experience: form.value.experience || undefined,
    })
    router.push('/my/applications')
  } catch (e: any) {
    error.value = e.response?.data?.detail || '报名失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <router-link :to="`/club/${route.params.id}`" class="text-sm text-indigo-600 mb-4 inline-block no-underline">← 返回社团详情</router-link>

    <div class="bg-white rounded-xl border border-gray-200 p-8">
      <h1 class="text-xl font-bold text-gray-900 mb-1">报名申请</h1>
      <p v-if="club" class="text-gray-500 mb-6">申请加入「{{ club.name }}」</p>

      <form @submit.prevent="handleSubmit" class="space-y-5">
        <div v-if="error" class="bg-red-50 text-red-600 text-sm p-3 rounded-lg">{{ error }}</div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">自我介绍 <span class="text-red-500">*</span></label>
          <textarea v-model="form.self_intro" required rows="3" placeholder="简单介绍一下自己..."
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">加入理由 <span class="text-red-500">*</span></label>
          <textarea v-model="form.reason" required rows="3" placeholder="为什么想加入这个社团？"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">相关经历/特长</label>
          <textarea v-model="form.experience" rows="3" placeholder="（选填）有相关经历可以写一下"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>

        <button type="submit" :disabled="loading"
          class="w-full py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 disabled:opacity-50 transition cursor-pointer">
          {{ loading ? '提交中...' : '提交报名' }}
        </button>
      </form>
    </div>
  </div>
</template>
