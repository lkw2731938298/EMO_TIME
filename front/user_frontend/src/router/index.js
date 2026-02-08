// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'

// 导入组件：登录页、普通欢迎页、管理员欢迎页
import Login from '../components/Login.vue'
import Welcome from '../components/Welcome.vue' // 后续创建
import AdminWelcome from '../components/AdminWelcome.vue' // 后续创建
import UserManagement from '../components/UserManagement.vue' // 新增：用户管理组件

// 定义路由规则
const routes = [
  {
    path: '/', // 默认根路径
    redirect: '/login' // 重定向到登录页
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { title: '用户登录' }
  },
  {
    path: '/welcome',
    name: 'Welcome',
    component: Welcome,
    meta: { title: '用户欢迎页', requireAuth: true } // requireAuth：需要登录才能访问
  },
  {
    path: '/admin-welcome',
    name: 'AdminWelcome',
    component: AdminWelcome,
    meta: { title: '管理员欢迎页', requireAuth: true, isAdmin: true } // isAdmin：需要管理员身份
  },
  // 404路由：匹配不存在的路径
  {
    path: '/:pathMatch(.*)*',
    redirect: '/login'
  },
  // 在routes数组中新增：
  {
    path: '/user-management',
    name: 'UserManagement',
    component: () => import('../components/UserManagement.vue'), // 懒加载组件
    meta: {
      title: '用户管理',
      requireAuth: true,
      isAdmin: true // 仅管理员可访问
    }
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(), // HTML5历史模式（无#号）
  routes
})

// 路由守卫：全局前置守卫（进入页面之前执行）
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title || 'Vue3登录系统'
  // 判断是否需要登录
  if (to.meta.requireAuth) {
    // 从本地存储获取用户信息（登录成功后存储的）
    const userInfo = JSON.parse(localStorage.getItem('userInfo') || 'null')
    if (!userInfo) {
      // 未登录：提示并跳回登录页
      ElMessage.warning('请先登录！')
      next('/login')
      return
    }
    // 判断是否需要管理员身份
    if (to.meta.isAdmin && !userInfo.is_admin) {
      // 普通用户访问管理员页面：提示并跳回普通欢迎页
      ElMessage.error('您无管理员权限，禁止访问！')
      next('/welcome')
      return
    }
    // 验证通过：继续访问
    next()
  } else {
    // 不需要登录：直接访问
    next()
  }
})

// 导出路由实例
export default router