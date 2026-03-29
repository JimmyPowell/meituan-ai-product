<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useNotificationStore } from '../../stores/notification'
import { roleMap } from '../../utils'

const router = useRouter()
const auth = useAuthStore()
const notif = useNotificationStore()

const navItems = computed(() => {
  const items = [
    { label: '社团列表', path: '/', show: true },
    { label: 'AI 推荐', path: '/recommend', show: true },
    { label: '我的报名', path: '/my/applications', show: auth.isLoggedIn },
  ]
  if (auth.isOrganizer) {
    items.push({ label: '社团管理', path: '/org/dashboard', show: true })
  }
  if (auth.isAdmin) {
    items.push({ label: '管理后台', path: '/admin/dashboard', show: true })
  }
  return items.filter(i => i.show)
})

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <header class="bg-white border-b border-gray-200 sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <!-- Logo -->
        <router-link to="/" class="flex items-center gap-2 text-xl font-bold text-indigo-600 no-underline">
          <span class="text-2xl">🎓</span>
          <span class="hidden sm:inline">社团招新平台</span>
        </router-link>

        <!-- 导航 -->
        <nav class="hidden md:flex items-center gap-1">
          <router-link
            v-for="item in navItems" :key="item.path"
            :to="item.path"
            class="px-3 py-2 rounded-md text-sm font-medium text-gray-600 hover:text-indigo-600 hover:bg-indigo-50 no-underline transition-colors"
            active-class="text-indigo-600 bg-indigo-50"
          >
            {{ item.label }}
          </router-link>
        </nav>

        <!-- 右侧 -->
        <div class="flex items-center gap-3">
          <!-- 通知铃铛 -->
          <router-link to="/my/notifications" class="relative p-2 text-gray-500 hover:text-indigo-600 no-underline">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
            <span
              v-if="notif.unreadCount > 0"
              class="absolute -top-0.5 -right-0.5 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center"
            >
              {{ notif.unreadCount > 99 ? '99+' : notif.unreadCount }}
            </span>
          </router-link>

          <!-- 用户信息 -->
          <div v-if="auth.user" class="flex items-center gap-2">
            <router-link to="/my/profile" class="text-sm text-gray-700 hover:text-indigo-600 no-underline">
              {{ auth.user.name }}
              <span class="text-xs text-gray-400">({{ roleMap[auth.user.role] }})</span>
            </router-link>
            <button
              @click="logout"
              class="text-sm text-gray-400 hover:text-red-500 cursor-pointer"
            >退出</button>
          </div>
        </div>
      </div>

      <!-- 移动端导航 -->
      <nav class="md:hidden flex items-center gap-1 pb-2 overflow-x-auto">
        <router-link
          v-for="item in navItems" :key="item.path"
          :to="item.path"
          class="px-3 py-1.5 rounded-md text-xs font-medium text-gray-600 hover:text-indigo-600 hover:bg-indigo-50 no-underline whitespace-nowrap"
          active-class="text-indigo-600 bg-indigo-50"
        >
          {{ item.label }}
        </router-link>
      </nav>
    </div>
  </header>
</template>
