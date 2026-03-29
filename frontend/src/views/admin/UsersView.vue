<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '../../api/admin'
import { useAuthStore } from '../../stores/auth'
import type { User } from '../../types'
import { roleMap } from '../../utils'

const auth = useAuthStore()
const users = ref<User[]>([])
const loading = ref(true)
const keyword = ref('')
const roleFilter = ref('')

async function fetchUsers() {
  loading.value = true
  const { data } = await adminApi.listUsers({
    keyword: keyword.value || undefined,
    role: roleFilter.value || undefined,
  })
  users.value = data
  loading.value = false
}

async function changeRole(userId: number, newRole: string) {
  await adminApi.assignRole(userId, newRole)
  await fetchUsers()
}

onMounted(fetchUsers)
</script>

<template>
  <div>
    <h1 class="text-xl font-bold text-gray-900 mb-6">用户管理</h1>

    <div class="flex items-center gap-3 mb-4">
      <input v-model="keyword" @keyup.enter="fetchUsers" placeholder="搜索姓名/学号..."
        class="px-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none w-60" />
      <select v-model="roleFilter" @change="fetchUsers"
        class="px-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none">
        <option value="">全部角色</option>
        <option value="student">学生</option>
        <option value="organizer">社团组织者</option>
        <option value="admin">管理员</option>
        <option value="super_admin">超级管理员</option>
      </select>
      <button @click="fetchUsers" class="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700 cursor-pointer">搜索</button>
    </div>

    <div class="bg-white rounded-xl border overflow-hidden">
      <table class="w-full">
        <thead class="bg-gray-50 text-sm text-gray-500">
          <tr>
            <th class="text-left p-4">姓名</th>
            <th class="text-left p-4">用户名</th>
            <th class="text-left p-4">学号</th>
            <th class="text-left p-4">学院</th>
            <th class="text-left p-4">当前角色</th>
            <th class="text-left p-4">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id" class="border-t hover:bg-gray-50">
            <td class="p-4 font-medium text-gray-900">{{ user.name }}</td>
            <td class="p-4 text-sm text-gray-600">{{ user.username }}</td>
            <td class="p-4 text-sm text-gray-600">{{ user.student_id }}</td>
            <td class="p-4 text-sm text-gray-600">{{ user.college }}</td>
            <td class="p-4">
              <span class="text-sm px-2 py-1 bg-gray-100 rounded">{{ roleMap[user.role] }}</span>
            </td>
            <td class="p-4">
              <select v-if="user.role !== 'super_admin'"
                :value="user.role"
                @change="changeRole(user.id, ($event.target as HTMLSelectElement).value)"
                class="text-sm px-2 py-1 border rounded focus:ring-2 focus:ring-indigo-500 outline-none">
                <option value="student">学生</option>
                <option value="organizer">社团组织者</option>
                <option v-if="auth.isSuperAdmin" value="admin">管理员</option>
              </select>
              <span v-else class="text-sm text-gray-400">不可修改</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
