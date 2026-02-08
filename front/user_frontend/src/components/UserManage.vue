<template>
  <div class="admin-page-container">
    <!-- 左侧导航（保留原有结构） -->
    <el-menu
      mode="vertical"
      background-color="#fff"
      text-color="#333"
      active-text-color="#e64340"
      default-active="1"
      class="admin-left-nav"
    >
      <div class="nav-title">管理员中心</div>
      <el-menu-item index="1" @click="toPage('user-manage')">
        <el-icon><User /></el-icon>
        <span>用户管理</span>
      </el-menu-item>
      <el-menu-item index="2" @click="toPage('face-recognize')">
        <el-icon><UserFilled /></el-icon>
        <span>人脸识别效果</span>
      </el-menu-item>
      <el-menu-item index="3" @click="toPage('voice-recognize')">
        <el-icon><Headset /></el-icon>
        <span>语音识别效果</span>
      </el-menu-item>
      <el-menu-item index="4" @click="toPage('log-manage')">
        <el-icon><Document /></el-icon>
        <span>识别日志管理</span>
      </el-menu-item>
      <el-menu-item index="5" @click="toPage('face-chart')">
        <el-icon><DataBoard /></el-icon>
        <span>人脸情绪可视化</span>
      </el-menu-item>
      <el-menu-item index="6" @click="toPage('voice-chart')">
        <el-icon><TrendCharts /></el-icon>
        <span>语音数据可视化</span>
      </el-menu-item>
      <el-menu-item index="7" @click="toPage('emotion-chart')">
        <el-icon><PieChart /></el-icon>
        <span>情绪可视化</span>
      </el-menu-item>
      <el-menu-item index="8" @click="toPage('alarm-setting')">
        <el-icon><WarningFilled /></el-icon>
        <span>报警阈值管理</span>
      </el-menu-item>
    </el-menu>

    <!-- 右侧主体 -->
    <div class="admin-main-content">
      <!-- 顶部导航（保留原有结构） -->
      <div class="admin-nav-fixed">
        <div class="nav-content-adaptive">
          <div class="nav-home" @click="toPage('admin-welcome')">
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
                <el-dropdown-item command="logout" icon="Logout">
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- ====================== 用户管理主体内容（核心修改） ====================== -->
      <div class="user-manage-container">
        <!-- 搜索栏：仅保留用户名搜索（匹配数据库字段） -->
        <div class="search-bar">
          <el-form :inline="true" :model="searchForm" class="search-form">
            <el-form-item label="用户名">
              <el-input v-model="searchForm.username" placeholder="请输入用户名" clearable />
            </el-form-item>
            <el-form-item label="是否管理员">
              <el-select v-model="searchForm.is_admin" placeholder="全部" clearable>
                <el-option label="是" :value="1" />
                <el-option label="否" :value="0" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="getUserList">搜索</el-button>
              <el-button @click="resetSearch">重置</el-button>
            </el-form-item>
          </el-form>
          <el-button type="success" icon="Plus" @click="openAddDialog">新增用户</el-button>
        </div>

        <!-- 表格：适配数据库字段 -->
        <div class="table-box">
          <el-table
            :data="userList"
            border
            stripe
            style="width: 100%"
            :loading="loading"
          >
            <el-table-column label="ID" prop="id" width="80" align="center" />
            <el-table-column label="用户名" prop="username" align="center" />
            <el-table-column label="是否管理员" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.is_admin === 1 ? 'primary' : 'info'">
                  {{ scope.row.is_admin === 1 ? '是' : '否' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="状态" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                  {{ scope.row.status === 1 ? '正常' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" align="center">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  icon="Edit"
                  @click="openEditDialog(scope.row)"
                >编辑</el-button>
                <el-button
                  :type="scope.row.status === 1 ? 'warning' : 'success'"
                  size="small"
                  @click="changeStatus(scope.row)"
                >
                  {{ scope.row.status === 1 ? '禁用' : '启用' }}
                </el-button>
                <el-button
                  type="danger"
                  size="small"
                  icon="Delete"
                  @click="deleteUser(scope.row.id)"
                >删除</el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 分页 -->
          <el-pagination
            v-model:current-page="pageInfo.page"
            v-model:page-size="pageInfo.limit"
            :total="pageInfo.total"
            background
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="getUserList"
            @current-change="getUserList"
            style="margin-top: 20px; text-align: right;"
          />
        </div>
      </div>

      <!-- 新增/编辑弹窗：适配数据库字段 -->
      <el-dialog
        v-model="dialogVisible"
        title="用户信息"
        width="400px"
        :close-on-click-modal="false"
      >
        <el-form
          ref="userFormRef"
          :model="userForm"
          :rules="userRules"
          label-width="80px"
        >
          <el-form-item label="用户名" prop="username">
            <el-input v-model="userForm.username" placeholder="请输入用户名" :disabled="editId" />
          </el-form-item>
          <el-form-item label="是否管理员" prop="is_admin">
            <el-radio-group v-model="userForm.is_admin">
              <el-radio :value="1">是</el-radio>
              <el-radio :value="0">否</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="状态" prop="status">
            <el-radio-group v-model="userForm.status">
              <el-radio :value="1">正常</el-radio>
              <el-radio :value="0">禁用</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item v-if="!editId" label="密码" prop="password">
            <el-input v-model="userForm.password" type="password" placeholder="请输入密码" />
          </el-form-item>
        </el-form>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="dialogVisible = false">取消</el-button>
            <el-button type="primary" @click="submitUser">确认保存</el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../utils/request' // 确保路径正确
import {
  User, UserFilled, Headset, Document, DataBoard, TrendCharts,
  PieChart, WarningFilled, HomeFilled, ArrowDown, Plus, Edit, Delete
} from '@element-plus/icons-vue'

const router = useRouter()
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
const username = ref(userInfo.username || '管理员')

// 路由跳转
const toPage = (path) => {
  router.push(`/${path}`)
  ElMessage.info(`切换至${path}页面`)
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('userInfo')
  ElMessage.success('退出成功')
  router.push('/login')
}

// 核心数据：匹配后端接口返回
const loading = ref(false)
const userList = ref([])
const pageInfo = reactive({
  page: 1,
  limit: 10,
  total: 0
})

// 搜索表单：匹配数据库字段
const searchForm = reactive({
  username: '',
  is_admin: ''
})

// 弹窗表单：匹配数据库字段
const dialogVisible = ref(false)
const editId = ref(null)
const userFormRef = ref(null)
const userForm = reactive({
  username: '',
  is_admin: 0, // 默认普通用户
  status: 1, // 默认正常
  password: ''
})

// 表单校验规则
const userRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

// 👉 1. 获取用户列表（调用后端真实接口）
const getUserList = async () => {
  loading.value = true
  try {
    // 传递分页+搜索参数
    const res = await request.get('/api/user/list', {
      params: {
        page: pageInfo.page,
        limit: pageInfo.limit,
        ...searchForm
      }
    })
    // 绑定后端返回的真实数据
    userList.value = res.data.records
    pageInfo.total = res.data.total
  } catch (err) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

// 重置搜索
const resetSearch = () => {
  searchForm.username = ''
  searchForm.is_admin = ''
  pageInfo.page = 1
  getUserList()
}

// 打开新增弹窗
const openAddDialog = () => {
  editId.value = null
  dialogVisible.value = true
  // 重置表单
  Object.assign(userForm, {
    username: '',
    is_admin: 0,
    status: 1,
    password: ''
  })
}

// 打开编辑弹窗
const openEditDialog = (row) => {
  editId.value = row.id
  dialogVisible.value = true
  // 回显用户数据
  Object.assign(userForm, {
    username: row.username,
    is_admin: row.is_admin,
    status: row.status
  })
}

// 👉 2. 新增/编辑用户（调用后端接口）
const submitUser = async () => {
  if (!userFormRef.value) return
  await userFormRef.value.validate()

  try {
    // 调用后端保存接口
    await request.post('/api/user/save', {
      id: editId.value,
      ...userForm
    })
    dialogVisible.value = false
    ElMessage.success(editId.value ? '编辑成功' : '新增成功')
    getUserList() // 刷新列表
  } catch (err) {
    ElMessage.error('保存失败')
  }
}

// 👉 3. 修改用户状态（调用后端接口）
const changeStatus = (row) => {
  const newStatus = row.status === 1 ? 0 : 1
  const text = row.status === 1 ? '确认禁用该用户？' : '确认启用该用户？'

  ElMessageBox.confirm(text, '提示', { type: 'warning' }).then(async () => {
    try {
      await request.put('/api/user/changeStatus', {
        id: row.id,
        status: newStatus
      })
      row.status = newStatus
      ElMessage.success('状态修改成功')
    } catch (err) {
      ElMessage.error('修改失败')
    }
  }).catch(() => {
    ElMessage.info('已取消')
  })
}

// 👉 4. 删除用户（调用后端接口）
const deleteUser = (id) => {
  ElMessageBox.confirm('此操作将永久删除该用户，是否继续？', '提示', { type: 'danger' }).then(async () => {
    try {
      await request.delete(`/api/user/delete/${id}`)
      ElMessage.success('删除成功')
      getUserList() // 刷新列表
    } catch (err) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    ElMessage.info('已取消')
  })
}

// 页面加载时获取数据
onMounted(() => {
  getUserList()
})
</script>

<style scoped>
/* 原有样式完全保留，无需修改 */
.admin-page-container {
  width: 100vw;
  height: 100vh;
  display: flex;
  background-color: #f5f7fa;
  overflow: hidden;
}

.admin-left-nav {
  width: 150px;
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
  padding: 0 16px 16px;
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
  width: 100%;
  height: 56px;
  line-height: 56px;
  background-color: #fff !important;
  border-bottom: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(230, 67, 64, 0.1);
  z-index: 999;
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
}

.nav-home {
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 20px;
  cursor: pointer;
  color: #333;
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
  transition: transform 0.2s;
}

:deep(.el-dropdown__popper-show) .dropdown-icon {
  transform: rotate(180deg);
}

.user-manage-container {
  padding: 20px;
}

.search-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 16px;
  border-radius: 4px;
  margin-bottom: 20px;
  border: 1px solid #f0f0f0;
}

.search-form {
  display: flex;
  align-items: center;
}

.table-box {
  background: #fff;
  padding: 16px;
  border-radius: 4px;
  border: 1px solid #f0f0f0;
}

.dialog-footer {
  text-align: right;
}

@media (max-width: 992px) {
  .admin-left-nav {
    width: 64px;
  }
  .nav-title,
  :deep(.el-menu-item span) {
    display: none !important;
  }
  :deep(.el-menu-item) {
    justify-content: center;
    el-icon {
      margin-right: 0 !important;
    }
  }
}
</style>