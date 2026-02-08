<template>
  <div class="welcome-container">
    <el-card class="welcome-card" shadow="hover">
      <h2 class="welcome-title">🎉 普通用户欢迎页</h2>
      <div class="user-info">
        <el-icon class="user-icon"><User /></el-icon>
        <p>尊敬的用户：<span class="username">{{ username }}</span></p>
        <p>您的身份：<el-tag type="primary">普通用户</el-tag></p>
        <p>登录时间：<span>{{ loginTime }}</span></p>
      </div>
      <el-divider></el-divider>
      <div class="btn-group">
        <el-button type="danger" @click="handleLogout" icon="Logout">退出登录</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
// 1. 仅保留element-plus的ElMessage，删除其中的User导入
import { ElMessage } from 'element-plus'
// 2. 从专属图标包导入User图标
import { User } from '@element-plus/icons-vue'

const router = useRouter()
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
const username = ref(userInfo.username || '未知用户')
const loginTime = ref(new Date().toLocaleString())

const handleLogout = () => {
  localStorage.removeItem('userInfo')
  ElMessage.success('退出登录成功！')
  router.push('/login')
}

onMounted(() => {
  if (!localStorage.getItem('userInfo')) {
    router.push('/login')
  }
})
</script>

<style scoped>
.welcome-container {
  width: 100vw;
  height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  justify-content: center;
  align-items: center;
}
.welcome-card {
  width: 500px;
  padding: 30px;
  text-align: center;
}
.welcome-title {
  color: #333;
  margin-bottom: 20px;
  font-size: 28px;
  font-weight: 600;
}
.user-info {
  margin: 20px 0;
  font-size: 18px;
  line-height: 2.5;
}
.user-icon {
  font-size: 36px;
  color: #409eff;
  margin-bottom: 10px;
}
.username {
  color: #409eff;
  font-weight: 600;
}
.btn-group {
  margin-top: 20px;
}
</style>