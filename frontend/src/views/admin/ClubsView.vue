<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { clubApi } from '../../api/club'
import { adminApi } from '../../api/admin'
import type { Club, User } from '../../types'
import { recruitmentStatusMap, categories } from '../../utils'

const clubs = ref<Club[]>([])
const users = ref<User[]>([])
const loading = ref(true)
const showCreateModal = ref(false)
const showOrgModal = ref(false)
const selectedClubId = ref(0)
const selectedUserId = ref(0)

const createForm = ref({
  name: '', description: '', summary: '', category: '学术科技',
  contact_info: '', tags: '',
})

async function fetchClubs() {
  loading.value = true
  const { data } = await clubApi.list({ page_size: 50 })
  clubs.value = data.items
  loading.value = false
}

async function fetchUsers() {
  const { data } = await adminApi.listUsers()
  users.value = data
}

async function createClub() {
  await adminApi.createClub({
    ...createForm.value,
    tags: createForm.value.tags.split(/[、,，]/).map(t => t.trim()).filter(Boolean),
  })
  showCreateModal.value = false
  createForm.value = { name: '', description: '', summary: '', category: '学术科技', contact_info: '', tags: '' }
  await fetchClubs()
}

async function deleteClub(id: number) {
  if (!confirm('确定删除该社团？')) return
  await adminApi.deleteClub(id)
  await fetchClubs()
}

async function assignOrganizer() {
  await adminApi.assignOrganizer(selectedClubId.value, selectedUserId.value)
  showOrgModal.value = false
  await fetchClubs()
}

function openOrgModal(clubId: number) {
  selectedClubId.value = clubId
  selectedUserId.value = 0
  showOrgModal.value = true
}

onMounted(async () => {
  await Promise.all([fetchClubs(), fetchUsers()])
})
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-xl font-bold text-gray-900">社团管理</h1>
      <button @click="showCreateModal = true"
        class="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700 cursor-pointer">+ 创建社团</button>
    </div>

    <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
    <div v-else class="bg-white rounded-xl border overflow-hidden">
      <table class="w-full">
        <thead class="bg-gray-50 text-sm text-gray-500">
          <tr>
            <th class="text-left p-4">社团名称</th>
            <th class="text-left p-4">分类</th>
            <th class="text-left p-4">招新状态</th>
            <th class="text-left p-4">组织者</th>
            <th class="text-left p-4">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="club in clubs" :key="club.id" class="border-t hover:bg-gray-50">
            <td class="p-4 font-medium text-gray-900">{{ club.name }}</td>
            <td class="p-4 text-sm text-gray-600">{{ club.category }}</td>
            <td class="p-4">
              <span :class="['text-xs px-2 py-1 rounded-full', recruitmentStatusMap[club.recruitment_status]?.color]">
                {{ recruitmentStatusMap[club.recruitment_status]?.label }}
              </span>
            </td>
            <td class="p-4 text-sm text-gray-600">
              {{ club.organizer_id ? users.find(u => u.id === club.organizer_id)?.name || '-' : '未分配' }}
            </td>
            <td class="p-4 flex gap-2">
              <button @click="openOrgModal(club.id)" class="text-sm text-indigo-600 hover:text-indigo-700 cursor-pointer">分配组织者</button>
              <button @click="deleteClub(club.id)" class="text-sm text-red-600 hover:text-red-700 cursor-pointer">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 创建社团弹窗 -->
    <div v-if="showCreateModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-[480px] max-h-[80vh] overflow-y-auto">
        <h3 class="font-semibold text-lg mb-4">创建社团</h3>
        <div class="space-y-3">
          <div>
            <label class="block text-sm text-gray-500 mb-1">名称</label>
            <input v-model="createForm.name" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">分类</label>
            <select v-model="createForm.category" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500">
              <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
            </select>
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">简介摘要</label>
            <input v-model="createForm.summary" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">详细介绍</label>
            <textarea v-model="createForm.description" rows="3" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500 resize-none"></textarea>
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">标签（顿号分隔）</label>
            <input v-model="createForm.tags" placeholder="编程、算法" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">联系方式</label>
            <input v-model="createForm.contact_info" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
        </div>
        <div class="flex justify-end gap-3 mt-4">
          <button @click="showCreateModal = false" class="px-4 py-2 border rounded-lg cursor-pointer">取消</button>
          <button @click="createClub" class="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 cursor-pointer">创建</button>
        </div>
      </div>
    </div>

    <!-- 分配组织者弹窗 -->
    <div v-if="showOrgModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-96">
        <h3 class="font-semibold mb-3">分配社团组织者</h3>
        <select v-model="selectedUserId" class="w-full px-3 py-2 border rounded-lg outline-none focus:ring-2 focus:ring-indigo-500 mb-4">
          <option :value="0" disabled>请选择用户</option>
          <option v-for="u in users.filter(u => u.role !== 'super_admin')" :key="u.id" :value="u.id">
            {{ u.name }} ({{ u.student_id }})
          </option>
        </select>
        <div class="flex justify-end gap-3">
          <button @click="showOrgModal = false" class="px-4 py-2 border rounded-lg cursor-pointer">取消</button>
          <button @click="assignOrganizer" :disabled="!selectedUserId"
            class="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 cursor-pointer">确认</button>
        </div>
      </div>
    </div>
  </div>
</template>
