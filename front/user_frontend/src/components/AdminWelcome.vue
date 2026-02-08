<template>
  <!-- 🌟 整体布局改为flex：左侧导航 + 右侧主体内容 -->
  <div class="admin-page-container">
    <!-- 左侧垂直固定导航栏：替换为指定菜单项 -->
    <el-menu
      mode="vertical"
      background-color="#fff"
      text-color="#333"
      active-text-color="#e64340"
      default-active="1"
      class="admin-left-nav"
      @select="handleMenuSelect"
    >

      <!-- 新菜单项：1-8连续index + 贴合业务图标 -->
<div class="nav-title">管理员中心</div>
      <!-- 菜单项index与路由映射（保持原有样式，仅逻辑绑定） -->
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

   <!-- 右侧主体内容：修改为路由视图（核心！） -->
    <div class="admin-main-content">
      <!-- 顶部导航保留不变 -->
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

      <!-- 核心修改：将原有卡片替换为路由视图，展示菜单对应的页面 -->
      <div class="admin-content-wrapper">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
// ✅ 仅补充新增5个图标导入，其余脚本逻辑完全不变
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
// 原有图标 + 新增：Headset/Document/TrendCharts/PieChart/WarningFilled（适配新菜单项）
import { UserFilled, User, Setting, DataBoard, Tools, HomeFilled, ArrowDown, Headset, Document, TrendCharts, PieChart, WarningFilled } from '@element-plus/icons-vue'

const router = useRouter()
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
const username = ref(userInfo.username || '未知管理员')
const loginTime = ref(new Date().toLocaleString())

// 新增：菜单选择事件处理函数
const handleMenuSelect = (index) => {
  // 菜单index与路由的映射表（可扩展其他菜单）
  const menuRouteMap = {
    '1': '/user-management', // 用户管理
    '2': '/admin/face-recognition', // 示例：人脸识别效果（后续可创建组件）
    // 其他菜单index对应路由...
  }
  // 根据index跳转对应路由
  const targetRoute = menuRouteMap[index]
  if (targetRoute) {
    router.push(targetRoute)
  } else {
    ElMessage.warning('该功能页面暂未开发')
  }
}

// 原有toHome逻辑修改：跳回管理员首页
const toHome = () => {
  router.push('/admin-welcome')
  ElMessage.info('已回到管理员首页')
}

const handleLogout = () => {
  localStorage.removeItem('userInfo')
  ElMessage.success('管理员退出登录成功！')
  router.push('/login')
}

onMounted(() => {
  const info = JSON.parse(localStorage.getItem('userInfo') || 'null')
  if (!info || !info.is_admin) {
    ElMessage.error('无管理员权限！')
    router.push('/login')
  }
})
</script>

<style scoped>
/* 🌟 核心：整体页面flex布局，左侧导航+右侧主体 */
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

/* 新增：右侧内容容器样式 */
.admin-content-wrapper {
  width: 100%;
  height: calc(100% - 56px);
  padding: 20px;
  box-sizing: border-box;
  overflow: auto;
}
/* 左侧导航标题 */
.nav-title {
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #e64340;
  padding: 0 20px 13px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 16px;
}
/* 左侧菜单项：图标+文字间距 */
:deep(.el-menu-item) {
  margin: 0 8px !important;
  border-radius: 4px !important;
  el-icon {
    margin-right: 8px;
  }
}

/* 🌟 右侧主体内容：自适应剩余宽度，包含顶部导航+卡片 */
.admin-main-content {
  flex: 1; /* 核心：占满剩余宽度 */
  height: 100vh;
  overflow: auto; /* 内容超出时滚动 */
  box-sizing: border-box;
}

/* 顶部固定导航栏：原有样式，无核心修改 */
.admin-nav-fixed {
  position: sticky; /* 改为粘性定位，适配右侧主体滚动 */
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
/* 顶部左侧首页 */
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
/* 顶部右侧用户名下拉 */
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

/* 🌟 管理员卡片容器：适配新布局，居中显示 */
.card-container {
  width: 100%;
  height: calc(100% - 56px); /* 减去顶部导航高度 */
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  box-sizing: border-box;
}
/* 管理员卡片：原有样式，无修改 */
.admin-welcome-card {
  width: 90%;
  max-width: 600px;
  padding: 30px;
  text-align: center;
}

/* 下拉菜单样式：原有红色系适配，无修改 */
:deep(.el-dropdown-menu) {
  margin-top: 8px !important;
  border: 1px solid #f0f0f0;
  box-shadow: 0 4px 12px rgba(230, 67, 64, 0.15);
  border-radius: 4px;
}
:deep(.el-dropdown-menu__item) {
  padding: 8px 20px;
  font-size: 14px;
  --el-icon-margin-right: 8px; /* 微调内置Logout图标间距 */
  &:hover {
    background-color: #fdf2f2;
    color: #e64340;
  }
}

/* 管理员页主体原有样式：完全保留 */
.admin-welcome-title {
  color: #e64340;
  margin-bottom: 20px;
  font-size: 32px;
  font-weight: 700;
}
.admin-info {
  margin: 20px 0;
  font-size: 18px;
  line-height: 2.5;
}
.admin-icon {
  font-size: 48px;
  color: #e64340;
  margin-bottom: 10px;
}
.admin-name {
  color: #e64340;
  font-weight: 600;
  font-size: 20px;
}
.admin-func {
  margin: 20px 0;
}
.admin-func h3 {
  color: #333;
  margin-bottom: 15px;
  font-size: 20px;
}
.func-buttons {
  margin-top: 10px;
}

/* 🌟 自适应优化：中大屏→小屏（≤992px）左侧导航折叠为仅图标 */
@media (max-width: 992px) {
  .admin-left-nav {
    width: 64px; /* 折叠后宽度 */
  }
  /* 隐藏导航标题和菜单项文字，仅留图标 */
  .nav-title,
  :deep(.el-menu-item span) {
    display: none !important;
  }
  /* 菜单项图标居中 */
  :deep(.el-menu-item) {
    display: flex;
    justify-content: center;
    el-icon {
      margin-right: 0 !important;
    }
  }
  /* 小屏调整卡片容器 */
  .card-container {
    padding: 10px;
  }
  .admin-welcome-card {
    width: 95%;
  }
}

/* 🌟 小屏二次优化（≤768px）：适配手机/平板 */
@media (max-width: 768px) {
  .admin-nav-name {
    font-size: 14px;
    padding: 0 10px;
  }
  .nav-home span {
    display: none; /* 顶部导航首页仅留图标 */
  }
  .admin-welcome-title {
    font-size: 24px;
  }
  .nav-content-adaptive {
    padding: 0 10px;
  }
  /* 下拉菜单防溢出 */
  :deep(.el-dropdown-menu) {
    min-width: 120px;
    right: 10px !important;
    left: auto !important;
  }
}
</style>