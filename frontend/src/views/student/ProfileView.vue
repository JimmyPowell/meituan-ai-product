<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { authApi } from '../../api/auth'

const auth = useAuthStore()
const profile = ref({ name: '', college: '', grade: '', phone: '', bio: '' })
const tags = ref<string[]>([])
const newTag = ref('')
const saving = ref(false)
const savingTags = ref(false)
const message = ref('')

const availableTags = [
  '编程', '算法', '人工智能', 'Web开发', '摄影', '音乐', '吉他', '钢琴',
  '篮球', '足球', '羽毛球', '游泳', '跑步', '健身',
  '表演', '话剧', '辩论', '演讲', '书法', '绘画',
  '公益', '志愿服务', '创业', '投资',
  '动漫', 'cosplay', '电竞', '桌游', '阅读', '写作',
]

onMounted(() => {
  if (auth.user) {
    profile.value = {
      name: auth.user.name,
      college: auth.user.college,
      grade: auth.user.grade,
      phone: auth.user.phone,
      bio: auth.user.bio || '',
    }
    tags.value = [...(auth.user.tags || [])]
  }
})

async function saveProfile() {
  saving.value = true
  message.value = ''
  try {
    const { data } = await authApi.updateProfile(profile.value)
    auth.user = data
    message.value = '个人信息已更新'
  } finally {
    saving.value = false
  }
}

function toggleTag(tag: string) {
  const idx = tags.value.indexOf(tag)
  if (idx >= 0) {
    tags.value.splice(idx, 1)
  } else {
    tags.value.push(tag)
  }
}

function addCustomTag() {
  const t = newTag.value.trim()
  if (t && !tags.value.includes(t)) {
    tags.value.push(t)
    newTag.value = ''
  }
}

async function saveTags() {
  savingTags.value = true
  message.value = ''
  try {
    const { data } = await authApi.updateTags(tags.value)
    auth.user = data
    message.value = '兴趣标签已更新'
  } finally {
    savingTags.value = false
  }
}
</script>

<template>
  <div class="max-w-2xl mx-auto space-y-6">
    <h1 class="text-xl font-bold text-gray-900">个人信息</h1>

    <div v-if="message" class="bg-green-50 text-green-700 text-sm p-3 rounded-lg">{{ message }}</div>

    <!-- 基本信息 -->
    <div class="bg-white rounded-xl border border-gray-200 p-6">
      <h2 class="font-semibold text-gray-900 mb-4">基本信息</h2>
      <div class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm text-gray-500 mb-1">姓名</label>
            <input v-model="profile.name" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">手机号</label>
            <input v-model="profile.phone" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
          </div>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm text-gray-500 mb-1">学院</label>
            <input v-model="profile.college" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
          </div>
          <div>
            <label class="block text-sm text-gray-500 mb-1">年级</label>
            <input v-model="profile.grade" class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" />
          </div>
        </div>
        <div>
          <label class="block text-sm text-gray-500 mb-1">自我描述（AI 推荐用）</label>
          <textarea v-model="profile.bio" rows="3" placeholder="介绍一下你自己的兴趣爱好、特长等..."
            class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none"></textarea>
        </div>
        <button @click="saveProfile" :disabled="saving"
          class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition cursor-pointer">
          {{ saving ? '保存中...' : '保存信息' }}
        </button>
      </div>
    </div>

    <!-- 兴趣标签 -->
    <div class="bg-white rounded-xl border border-gray-200 p-6">
      <h2 class="font-semibold text-gray-900 mb-2">兴趣标签</h2>
      <p class="text-sm text-gray-500 mb-4">选择或输入你的兴趣标签，AI 将根据标签为你推荐社团</p>

      <div class="flex flex-wrap gap-2 mb-4">
        <button v-for="tag in availableTags" :key="tag"
          @click="toggleTag(tag)"
          :class="['px-3 py-1.5 rounded-full text-sm border transition cursor-pointer',
            tags.includes(tag)
              ? 'bg-indigo-600 text-white border-indigo-600'
              : 'bg-white text-gray-600 border-gray-300 hover:border-indigo-300']"
        >{{ tag }}</button>
      </div>

      <div class="flex gap-2 mb-4">
        <input v-model="newTag" @keyup.enter="addCustomTag" placeholder="自定义标签..."
          class="flex-1 px-3 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none text-sm" />
        <button @click="addCustomTag" class="px-4 py-2 bg-gray-100 rounded-lg text-sm hover:bg-gray-200 cursor-pointer">添加</button>
      </div>

      <div v-if="tags.length" class="flex flex-wrap gap-2 mb-4 p-3 bg-indigo-50 rounded-lg">
        <span v-for="tag in tags" :key="tag"
          class="inline-flex items-center gap-1 bg-indigo-600 text-white px-3 py-1 rounded-full text-sm">
          {{ tag }}
          <button @click="toggleTag(tag)" class="hover:text-indigo-200 cursor-pointer">×</button>
        </span>
      </div>

      <button @click="saveTags" :disabled="savingTags"
        class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition cursor-pointer">
        {{ savingTags ? '保存中...' : '保存标签' }}
      </button>
    </div>
  </div>
</template>
