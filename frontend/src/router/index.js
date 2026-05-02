import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '@/utils/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/devices',
    children: [
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('@/views/student/Devices.vue'),
        meta: { title: '设备列表', requiresAuth: true }
      },
      {
        path: 'my-reservations',
        name: 'MyReservations',
        component: () => import('@/views/student/MyReservations.vue'),
        meta: { title: '我的预约', requiresAuth: true }
      },
      {
        path: 'admin/devices',
        name: 'AdminDevices',
        component: () => import('@/views/admin/Devices.vue'),
        meta: { title: '设备管理', requiresAuth: true, requiresAdmin: true }
      },
      {
        path: 'admin/reservations',
        name: 'AdminReservations',
        component: () => import('@/views/admin/Reservations.vue'),
        meta: { title: '预约管理', requiresAuth: true, requiresAdmin: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 实验室预约系统` : '实验室设备预约系统'
  
  const token = getToken()
  const userRole = localStorage.getItem('userRole')
  
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.meta.requiresAdmin && userRole !== 'admin') {
    next('/devices')
  } else if ((to.path === '/login' || to.path === '/register') && token) {
    next('/devices')
  } else {
    next()
  }
})

export default router
