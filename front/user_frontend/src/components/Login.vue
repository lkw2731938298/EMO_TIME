<template>
  <div class="login-container">
    <el-card class="login-card" shadow="hover">
      <h2 class="login-title">用户登录</h2>
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        label-width="80px"
        class="login-form"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            clearable
            show-password
          />
        </el-form-item>
        <el-form-item class="btn-group">
          <el-button type="primary" @click="handleLogin" size="default">登录</el-button>
          <el-button @click="handleReset" size="default">重置</el-button>
          <el-button type="success" @click="showRegisterDialog" size="default">注册</el-button> <!-- 新增注册按钮 -->
        </el-form-item>
      </el-form>
    </el-card>
  </div>

  <!-- 注册弹窗：新增 -->
  <el-dialog title="用户注册" v-model="registerDialogVisible" width="350px">
    <el-form
      ref="registerFormRef"
      :model="registerForm"
      :rules="registerRules"
      label-width="80px"
    >
      <el-form-item label="用户名" prop="username">
        <el-input v-model="registerForm.username" placeholder="请输入用户名" clearable />
      </el-form-item>
      <el-form-item label="密码" prop="password">
        <el-input v-model="registerForm.password" type="password" placeholder="请输入密码" clearable show-password />
      </el-form-item>
    </el-form>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="registerDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRegister">确认注册</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../utils/request'
// 新增：导入并创建路由实例
import { useRouter } from 'vue-router'
const router = useRouter()

// 登录表单数据
const loginForm = ref({
  username: '',
  password: ''
})
const loginFormRef = ref(null)
// 登录验证规则（保留原有）
const loginRules = ref({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 10, message: '用户名长度3-10位', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 16, message: '密码长度6-16位', trigger: 'blur' }
  ]
})

// 注册相关：新增
const registerDialogVisible = ref(false) // 注册弹窗显示隐藏
const registerForm = ref({ username: '', password: '' }) // 注册表单数据
const registerFormRef = ref(null) // 注册表单实例
// 注册验证规则（和登录一致）
const registerRules = ref({ ...loginRules.value })

// 打开注册弹窗
const showRegisterDialog = () => {
  registerDialogVisible.value = true
  // 重置注册表单
  registerFormRef.value && registerFormRef.value.resetFields()
}

// 登录方法：修改为根据身份跳转路由
const handleLogin = () => {
  loginFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const res = await request.post('/api/login', {
          username: loginForm.value.username,
          password: loginForm.value.password
        })
        ElMessage.success(res.msg)
        // 核心修改1：将用户信息（含is_admin）转为JSON存储到本地
        const userInfo = {
          username: res.data.username,
          is_admin: res.data.is_admin
        }
        localStorage.setItem('userInfo', JSON.stringify(userInfo))

        // 核心修改2：根据is_admin判断跳转路由
        if (res.data.is_admin === 1) {
          // 管理员：跳转到管理员欢迎页
          router.push('/admin-welcome')
        } else {
          // 普通用户：跳转到普通欢迎页
          router.push('/welcome')
        }
      } catch (error) {
        return false
      }
    } else {
      ElMessage.warning('请按要求填写表单！')
      return false
    }
  })
}

// 3. 注册方法：请求后端注册接口（新增）
const handleRegister = () => {
  registerFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // 发送POST请求到后端注册接口
        const res = await request.post('/api/register', {
          username: registerForm.value.username,
          password: registerForm.value.password
        })
        ElMessage.success(res.msg)
        // 注册成功，关闭弹窗，清空登录表单
        registerDialogVisible.value = false
        loginFormRef.value.resetFields()
      } catch (error) {
        return false
      }
    }
  })
}

// 重置方法（保留原有）
const handleReset = () => {
  loginFormRef.value.resetFields()
}
</script>

<style scoped>
.login-container {
  width: 100vw;
  height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 0;
  padding: 0;
}
.login-card {
  width: 450px; /* 宽度稍调，适配新增的注册按钮 */
  padding: 20px;
}
.login-title {
  text-align: center;
  margin-bottom: 20px;
  color: #333;
  font-size: 24px;
  font-weight: 600;
}
.login-form {
  padding: 0 10px;
}
.btn-group {
  text-align: center;
  margin-top: 10px;
}
.btn-group el-button {
  margin: 0 5px;
  width: 100px; /* 按钮宽度稍调 */
}
/* 注册弹窗样式 */
.dialog-footer {
  text-align: right;
}
</style>