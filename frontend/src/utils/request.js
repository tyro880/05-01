import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken } from './auth'
import router from '@/router'

let isHandlingAuthError = false

const AUTH_PATHS = ['/auth/login', '/auth/register']

const request = axios.create({
  baseURL: '/api',
  timeout: 15000
})

request.interceptors.request.use(
  config => {
    const token = getToken()
    if (token && token.trim()) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('响应错误:', error)
    
    if (error.response) {
      const { status, data, config } = error.response
      const requestUrl = config?.url || ''
      
      const isAuthRequest = AUTH_PATHS.some(path => requestUrl.includes(path))
      
      const hasToken = !!getToken()
      
      const currentPath = router.currentRoute.value.path
      const isOnLoginPage = currentPath === '/login' || currentPath === '/register'
      
      switch (status) {
        case 401:
          if (isAuthRequest) {
            ElMessage.error(data?.message || '认证失败')
          } else if (hasToken && !isHandlingAuthError) {
            isHandlingAuthError = true
            const errorMsg = data?.message || '登录已过期，请重新登录'
            ElMessage.error(errorMsg)
            removeToken()
            localStorage.removeItem('userRole')
            localStorage.removeItem('userInfo')
            if (!isOnLoginPage) {
              router.push('/login')
            }
            setTimeout(() => {
              isHandlingAuthError = false
            }, 1000)
          } else if (!hasToken && !isOnLoginPage) {
            removeToken()
            localStorage.removeItem('userRole')
            localStorage.removeItem('userInfo')
            router.push('/login')
          }
          break
        
        case 422:
          ElMessage.error(data?.message || '请求参数错误')
          break
          
        case 403:
          ElMessage.error(data?.message || '权限不足')
          break
          
        case 404:
          ElMessage.error('请求的资源不存在')
          break
          
        case 500:
          ElMessage.error('服务器错误')
          break
          
        default:
          ElMessage.error(data?.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    
    return Promise.reject(error)
  }
)

export default request
