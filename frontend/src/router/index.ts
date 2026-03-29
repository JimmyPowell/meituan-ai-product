import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../views/auth/LoginView.vue'),
      meta: { guest: true },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('../views/auth/RegisterView.vue'),
      meta: { guest: true },
    },
    // 新生端
    {
      path: '/',
      name: 'Home',
      component: () => import('../views/student/HomeView.vue'),
      meta: { auth: true },
    },
    {
      path: '/club/:id',
      name: 'ClubDetail',
      component: () => import('../views/student/ClubDetailView.vue'),
      meta: { auth: true },
    },
    {
      path: '/recommend',
      name: 'Recommend',
      component: () => import('../views/student/RecommendView.vue'),
      meta: { auth: true },
    },
    {
      path: '/club/:id/apply',
      name: 'Apply',
      component: () => import('../views/student/ApplyView.vue'),
      meta: { auth: true },
    },
    {
      path: '/my/applications',
      name: 'MyApplications',
      component: () => import('../views/student/MyApplicationsView.vue'),
      meta: { auth: true },
    },
    {
      path: '/my/notifications',
      name: 'Notifications',
      component: () => import('../views/student/NotificationsView.vue'),
      meta: { auth: true },
    },
    {
      path: '/my/profile',
      name: 'Profile',
      component: () => import('../views/student/ProfileView.vue'),
      meta: { auth: true },
    },
    // 社团组织者
    {
      path: '/org/dashboard',
      name: 'OrgDashboard',
      component: () => import('../views/organizer/DashboardView.vue'),
      meta: { auth: true, roles: ['organizer', 'admin', 'super_admin'] },
    },
    {
      path: '/org/club/edit',
      name: 'OrgClubEdit',
      component: () => import('../views/organizer/ClubEditView.vue'),
      meta: { auth: true, roles: ['organizer', 'admin', 'super_admin'] },
    },
    {
      path: '/org/applications',
      name: 'OrgApplications',
      component: () => import('../views/organizer/ApplicationsView.vue'),
      meta: { auth: true, roles: ['organizer', 'admin', 'super_admin'] },
    },
    {
      path: '/org/applications/:id',
      name: 'OrgApplicationDetail',
      component: () => import('../views/organizer/ApplicationDetailView.vue'),
      meta: { auth: true, roles: ['organizer', 'admin', 'super_admin'] },
    },
    // 管理员
    {
      path: '/admin/dashboard',
      name: 'AdminDashboard',
      component: () => import('../views/admin/DashboardView.vue'),
      meta: { auth: true, roles: ['admin', 'super_admin'] },
    },
    {
      path: '/admin/users',
      name: 'AdminUsers',
      component: () => import('../views/admin/UsersView.vue'),
      meta: { auth: true, roles: ['admin', 'super_admin'] },
    },
    {
      path: '/admin/clubs',
      name: 'AdminClubs',
      component: () => import('../views/admin/ClubsView.vue'),
      meta: { auth: true, roles: ['admin', 'super_admin'] },
    },
  ],
})

router.beforeEach((to, _from, next) => {
  const auth = useAuthStore()
  auth.restore()

  if (to.meta.auth && !auth.isLoggedIn) {
    return next('/login')
  }
  if (to.meta.guest && auth.isLoggedIn) {
    return next('/')
  }
  if (to.meta.roles && auth.user) {
    const roles = to.meta.roles as string[]
    if (!roles.includes(auth.user.role)) {
      return next('/')
    }
  }
  next()
})

export default router
