// src/main.js 正确完整代码（适配Element Plus+vue-router@4）
import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
// 全局引入Element Plus
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
// 导入路由实例（核心，解决之前的router导入问题）
import router from './router'

// 创建Vue实例并挂载所有插件
const app = createApp(App)
app.use(ElementPlus)  // 挂载Element Plus
app.use(router)       // 挂载路由
app.mount('#app')     // 挂载到根节点#app