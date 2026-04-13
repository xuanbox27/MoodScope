import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 从cookie读取认证信息
api.interceptors.request.use(
  config => {
    const authCookie = document.cookie
      .split('; ')
      .find(row => row.startsWith('auth='))
    
    if (authCookie) {
      try {
        const userStr = decodeURIComponent(authCookie.split('=')[1])
        const userData = JSON.parse(userStr)
        if (userData && userData.username) {
          config.headers['Authorization'] = userStr
        }
      } catch {
        // 忽略解析错误
      }
    }
    return config
  },
  error => Promise.reject(error)
)

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('isLoggedIn')
      localStorage.removeItem('user')
      document.cookie = 'auth=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
      window.location.href = '/login'
    }
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// 日记分析（预览，不保存）
export const analyzeDiaryPreview = (content, history = []) => {
  return api.post('/analyze/preview', { content, history })
}

// 保存日记（实际存储到数据库）
export const saveDiary = (content, photoPath = null) => {
  return api.post('/analyze', { 
    content,
    photo_path: photoPath
  })
}

// 获取日记列表
export const getEntries = (params = {}) => {
  return api.get('/entries', { params })
}

// 获取单条日记
export const getEntry = (id) => {
  return api.get(`/entries/${id}`)
}

// 更新日记
export const updateEntry = (id, data) => {
  return api.put(`/entries/${id}`, data)
}

// 删除日记
export const deleteEntry = (id) => {
  return api.delete(`/entries/${id}`)
}

// 搜索日记
export const searchEntries = (keyword) => {
  return api.get('/entries/search', { params: { q: keyword } })
}

// 获取周统计
export const getWeeklyStats = () => {
  const userStr = localStorage.getItem('user')
  let params = {}
  if (userStr) {
    try {
      params.user = userStr
    } catch {}
  }
  return api.get('/stats/weekly', { params })
}

// 获取月统计
export const getMonthlyStats = (year, month) => {
  const userStr = localStorage.getItem('user')
  let params = { year, month }
  if (userStr) {
    try {
      params.user = userStr
    } catch {}
  }
  return api.get('/stats/monthly', { params })
}

// 获取热力图数据
export const getHeatmap = (year, month) => {
  const userStr = localStorage.getItem('user')
  let params = { year, month }
  if (userStr) {
    try {
      params.user = userStr
    } catch {}
  }
  return api.get('/stats/heatmap', { params })
}

// 获取趋势数据
export const getTrend = (days = 30) => {
  const userStr = localStorage.getItem('user')
  let params = { days }
  if (userStr) {
    try {
      params.user = userStr
    } catch {}
  }
  return api.get('/stats/trend', { params })
}

// 月经日历相关API
export const addMenstrualCycle = (cycleData) => {
  return api.post('/menstrual/cycle', cycleData)
}

export const getMenstrualCycles = (params = {}) => {
  return api.get('/menstrual/cycles', { params })
}

export const updateMenstrualCycle = (id, data) => {
  return api.put(`/menstrual/cycle/${id}`, data)
}

export const deleteMenstrualCycle = (id) => {
  return api.delete(`/menstrual/cycle/${id}`)
}

export const getMenstrualStats = () => {
  return api.get('/menstrual/stats')
}

export const getMenstrualCycleList = () => {
  return api.get('/menstrual/cycle-list')
}

export const getMenstrualCalendar = (year, month) => {
  return api.get('/menstrual/calendar', { params: { year, month } })
}

export const getMenstrualPredictions = () => {
  return api.get('/menstrual/predictions')
}

export default api
