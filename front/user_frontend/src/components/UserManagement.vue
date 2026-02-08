<template>
  <div class="admin-page-container">
    <!-- 复用左侧导航（和AdminWelcome.vue一致） -->
    <el-menu
      mode="vertical"
      background-color="#fff"
      text-color="#333"
      active-text-color="#e64340"
      default-active="1"
      class="admin-left-nav"
      @select="handleMenuSelect"
    >
      <div class="nav-title">管理员中心</div>
      <el-menu-item index="1">
        <el-icon><User /></el-icon>
        <span>用户管理</span>
      </el-menu-item>
      <el-menu-item index="2">
        <el-icon><UserFilled /></el-icon>
        <span>人脸识别效果</span>
      </el-menu-item>
      <el-menu-item index="3">
        <el-icon><Headset /></el-icon>
        <span>语音识别效果</span>
      </el-menu-item>
      <el-menu-item index="4">
        <el-icon><Document /></el-icon>
        <span>识别日志管理</span>
      </el-menu-item>
      <el-menu-item index="5">
        <el-icon><DataBoard /></el-icon>
        <span>人脸情绪数据可视化</span>
      </el-menu-item>
      <el-menu-item index="6">
        <el-icon><TrendCharts /></el-icon>
        <span>语音数据可视化</span>
      </el-menu-item>
      <el-menu-item index="7">
        <el-icon><PieChart /></el-icon>
        <span>情绪可视化</span>
      </el-menu-item>
      <el-menu-item index="8">
        <el-icon><WarningFilled /></el-icon>
        <span>报警阈值管理</span>
      </el-menu-item>
    </el-menu>

    <!-- 右侧用户管理主体内容 -->
    <div class="admin-main-content">
      <!-- 顶部导航（复用AdminWelcome.vue的顶部栏） -->
      <div class="admin-nav-fixed">
        <div class="nav-content-adaptive">
          <div class="nav-home" @click="toHome">
            <el-icon><HomeFilled /></el-icon>
            <span>首页</span>
          </div>
          <el-dropdown trigger="click" class="user-dropdown" @command="handleLogout">
            <div class="admin-nav-name">
              当前登录：<span class="username">{{ username }}</span>
              <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout" class="logout-item" icon="Logout">
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 用户管理核心内容 -->
      <div class="user-manage-container">
        <el-card class="user-manage-card" shadow="hover">
          <div class="card-header">
            <h3 class="card-title">👥 用户管理</h3>
            <el-button type="primary" icon="Plus" @click="showAddUserDialog">新增用户</el-button>
          </div>

          <!-- 用户列表表格 -->
          <el-table
            :data="userList"
            border
            stripe
            v-loading="loading"
            style="width: 100%; margin-top: 20px"
          >
            <el-table-column prop="id" label="用户ID" width="80" align="center" />
            <el-table-column prop="username" label="用户名" min-width="150" align="center" />
            <el-table-column prop="is_admin" label="用户身份" align="center">
              <template #default="scope">
                <el-tag v-if="scope.row.is_admin === 1" type="danger">管理员</el-tag>
                <el-tag v-else type="primary">普通用户</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" align="center" width="200">
              <template #default="scope">
                <el-button
                  type="warning"
                  size="small"
                  icon="Edit"
                  @click="handleEdit(scope.row)"
                >
                  编辑
                </el-button>
                <el-button
                  type="danger"
                  size="small"
                  icon="Delete"
                  @click="handleDelete(scope.row)"
                  :disabled="scope.row.username === 'admin'"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>

      <!-- 新增/编辑用户弹窗 -->
      <el-dialog
        v-model="dialogVisible"
        :title="dialogTitle"
        width="400px"
        @close="resetForm"
      >
        <el-form
          ref="userFormRef"
          :model="userForm"
          :rules="userRules"
          label-width="80px"
        >
          <el-form-item label="用户名" prop="username" v-if="isAdd">
            <el-input v-model="userForm.username" placeholder="请输入用户名" disabled="!isAdd" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="userForm.password"
              type="password"
              placeholder="请输入密码"
              show-password
            />
          </el-form-item>
          <el-form-item label="用户身份" prop="is_admin">
            <el-radio-group v-model="userForm.is_admin">
              <el-radio label="0">普通用户</el-radio>
              <el-radio label="1">管理员</el-radio>
            </el-radio-group>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit">确认</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  UserFilled,
  User,
  Setting,
  DataBoard,
  Tools,
  HomeFilled,
  ArrowDown,
  Headset,
  Document,
  TrendCharts,
  PieChart,
  WarningFilled
} from '@element-plus/icons-vue'
import request from '../utils/request.js'

const router = useRouter()
// 登录用户信息
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
const username = ref(userInfo.username || '未知管理员')
// 加载状态
const loading = ref(false)
// 用户列表
const userList = ref([])
// 弹窗相关
const dialogVisible = ref(false)
const dialogTitle = ref('')
const isAdd = ref(true) // 区分新增/编辑
// 表单相关
const userFormRef = ref(null)
const userForm = reactive({
  id: '',
  username: '',
  password: '',
  is_admin: '0'
})
// 表单校验规则
const userRules = reactive({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 10, message: '用户名长度3-10位', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 16, message: '密码长度6-16位', trigger: 'blur' }
  ]
})

// 页面挂载时加载用户列表
onMounted(() => {
  // 权限校验
  if (!userInfo || !userInfo.is_admin) {
    ElMessage.error('无管理员权限！')
    router.push('/login')
    return
  }
  getUserList()
})

// 获取用户列表
const getUserList = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/user/list')
    userList.value = res.data
  } catch (error) {
    ElMessage.error('获取用户列表失败！')
  } finally {
    loading.value = false
  }
}

// 打开新增用户弹窗
const showAddUserDialog = () => {
  isAdd.value = true
  dialogTitle.value = '新增用户'
  dialogVisible.value = true
  // 重置表单
  userFormRef.value && userFormRef.value.resetFields()
}

// 编辑用户
const handleEdit = (row) => {
  isAdd.value = false
  dialogTitle.value = '编辑用户'
  dialogVisible.value = true
  // 回显数据
  userForm.id = row.id
  userForm.username = row.username
  userForm.password = '' // 编辑时密码为空则不修改
  userForm.is_admin = row.is_admin.toString()
}

// 删除用户
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除该用户吗？',
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    const res = await request.delete(`/api/user/delete/${row.id}`)
    ElMessage.success(res.msg)
    getUserList() // 重新加载列表
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

// 提交新增/编辑表单
const handleSubmit = async () => {
  try {
    await userFormRef.value.validate()
    if (isAdd.value) {
      // 新增用户
      const res = await request.post('/api/user/add', userForm)
      ElMessage.success(res.msg)
    } else {
      // 编辑用户
      const res = await request.put('/api/user/edit', userForm)
      ElMessage.success(res.msg)
    }
    dialogVisible.value = false
    getUserList() // 重新加载列表
  } catch (error) {
    ElMessage.error('操作失败！')
  }
}

// 重置表单
const resetForm = () => {
  userFormRef.value && userFormRef.value.resetFields()
  Object.assign(userForm, {
    id: '',
    username: '',
    password: '',
    is_admin: '0'
  })
}

// 左侧菜单跳转
const handleMenuSelect = (index) => {
  switch (index) {
    case '1':
      router.push('/user-management')
      break
    // 其他菜单可扩展跳转逻辑
    default:
      ElMessage.info('功能开发中...')
  }
}

// 返回管理员首页
const toHome = () => {
  router.push('/admin-welcome')
  ElMessage.info('已回到管理员首页')
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('userInfo')
  ElMessage.success('管理员退出登录成功！')
  router.push('/login')
}
</script>

<style scoped>
/* 复用AdminWelcome.vue的基础样式 + 新增用户管理样式 */
.admin-page-container {
  width: 100vw;
  height: 100vh;
  display: flex;
  background-color: #f5f7fa;
  overflow: hidden;
}

.admin-left-nav {
  width: 200px;
  height: 100vh;
  background-color: #fff !important;
  border-right: 1px solid #f0f0f0;
  box-shadow: 2px 0 8px rgba(230, 67, 64, 0.08);
  z-index: 99;
  padding-top: 16px !important;
  --el-menu-active-bg-color: #fdf2f2;
  --el-menu-hover-bg-color: #fef7f7;
  --el-menu-text-color: #333;
  --el-menu-active-text-color: #e64340;
}

.nav-title {
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #e64340;
  padding: 0 20px 13px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 16px;
}

:deep(.el-menu-item) {
  margin: 0 8px !important;
  border-radius: 4px !important;
  el-icon {
    margin-right: 8px;
  }
}

.admin-main-content {
  flex: 1;
  height: 100vh;
  overflow: auto;
  box-sizing: border-box;
}

.admin-nav-fixed {
  position: sticky;
  top: 0;
  left: 0;
  right: 0;
  width: 100%;
  height: 56px;
  line-height: 56px;
  background-color: #fff !important;
  border-bottom: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(230, 67, 64, 0.1);
  z-index: 999;
  margin: 0 !important;
  padding: 0 !important;
  box-sizing: border-box;
}

.nav-content-adaptive {
  width: 100%;
  height: 100%;
  max-width: 1920px;
  padding: 0 20px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-sizing: border-box;
}

.nav-home {
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 20px;
  cursor: pointer;
  color: #333;
  font-size: 16px;
  &:hover {
    color: #e64340;
  }
  el-icon {
    margin-right: 6px;
  }
}

.user-dropdown {
  height: 100%;
  cursor: pointer;
}

.admin-nav-name {
  height: 100%;
  display: flex;
  align-items: center;
  font-size: 16px;
  color: #666;
  white-space: nowrap;
  padding: 0 20px;
  &:hover {
    color: #e64340;
  }
}

.admin-nav-name .username {
  color: #e64340;
  font-weight: 600;
  margin: 0 8px;
}

.dropdown-icon {
  font-size: 12px;
  margin-left: 4px;
  transition: transform 0.2s;
}

:deep(.el-dropdown__popper-show) .dropdown-icon {
  transform: rotate(180deg);
}

/* 用户管理专属样式 */
.user-manage-container {
  width: 100%;
  height: calc(100% - 56px);
  padding: 20px;
  box-sizing: border-box;
  display: flex;
  justify-content: center;
  align-items: flex-start;
}

.user-manage-card {
  width: 100%;
  max-width: 1200px;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 10px;
}

.card-title {
  color: #e64340;
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

/* 自适应优化 */
@media (max-width: 992px) {
  .admin-left-nav {
    width: 64px;
  }
  .nav-title,
  :deep(.el-menu-item span) {
    display: none !important;
  }
  :deep(.el-menu-item) {
    display: flex;
    justify-content: center;
    el-icon {
      margin-right: 0 !important;
    }
  }
  .user-manage-container {
    padding: 10px;
  }
}

@media (max-width: 768px) {
  .admin-nav-name {
    font-size: 14px;
    padding: 0 10px;
  }
  .nav-home span {
    display: none;
  }
  .nav-content-adaptive {
    padding: 0 10px;
  }
  :deep(.el-dropdown-menu) {
    min-width: 120px;
    right: 10px !important;
    left: auto !important;
  }
}
</style>