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
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

const getErrorMessage = (data) => {
  if (!data) return '请求失败'
  if (data.message) {
    return typeof data.message === 'string' ? data.message : String(data.message)
  }
  if (data.msg) {
    return typeof data.msg === 'string' ? data.msg : String(data.msg)
  }
  if (typeof data === 'string') return data
  if (typeof data === 'object') {
    try {
      return JSON.stringify(data)
    } catch {
      return '请求失败'
    }
  }
  return '请求失败'
}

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
            ElMessage.error(getErrorMessage(data) || '认证失败')
          } else if (hasToken && !isHandlingAuthError) {
            isHandlingAuthError = true
            ElMessage.error('登录已过期，请重新登录')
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
          
        case 403:
          ElMessage.error(getErrorMessage(data) || '权限不足')
          break
          
        case 404:
          ElMessage.error('请求的资源不存在')
          break
          
        case 500:
          ElMessage.error('服务器错误')
          break
          
        default:
          ElMessage.error(getErrorMessage(data) || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    
    return Promise.reject(error)
  }
)

export default request
