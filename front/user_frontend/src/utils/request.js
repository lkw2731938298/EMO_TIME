// 导入Axios
import axios from 'axios'
// 导入Element Plus的消息提示
import { ElMessage } from 'element-plus'

// 创建Axios实例
const request = axios.create({
  baseURL: 'http://127.0.0.1:5000',  // 后端Flask的基础地址（必须和后端端口一致）
  timeout: 5000,                     // 请求超时时间5秒
  headers: {
    'Content-Type': 'application/json;charset=utf-8'  // 请求头（JSON格式）
  }
})

// 请求拦截器：请求发送前的处理（比如添加token）
request.interceptors.request.use(
  (config) => {
    // 后续可添加：登录后携带token到请求头
    // config.headers.token = localStorage.getItem('token')
    return config
  },
  (error) => {
    // 请求错误处理
    ElMessage.error('请求发送失败！')
    return Promise.reject(error)
  }
)

// 响应拦截器：后端返回数据后的统一处理
request.interceptors.response.use(
  (response) => {
    // 取后端返回的核心数据
    const res = response.data
    // 后端返回code≠200，说明业务失败
    if (res.code !== 200) {
      ElMessage.error(res.msg || '操作失败！')
      return Promise.reject(new Error(res.msg || 'Error'))
    } else {
      // 业务成功，返回数据
      return res
    }
  },
  (error) => {
    // 网络错误/后端服务未启动等
    ElMessage.error('网络异常，请检查后端服务是否启动！')
    return Promise.reject(error)
  }
)

// 导出封装后的Axios实例
export default request