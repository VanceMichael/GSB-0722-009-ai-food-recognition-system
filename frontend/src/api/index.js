import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const foodApi = {
  recognize: async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/food/recognize', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  },

  getHistory: async (skip = 0, limit = 20) => {
    const response = await api.get('/food/history', {
      params: { skip, limit }
    })
    return response.data
  },

  getHistoryDetail: async (id) => {
    const response = await api.get(`/food/history/${id}`)
    return response.data
  },

  deleteHistory: async (id) => {
    const response = await api.delete(`/food/history/${id}`)
    return response.data
  },

  correctRecognition: async (correction) => {
    const response = await api.post('/food/correct', correction)
    return response.data
  },

  getFoodList: async () => {
    const response = await api.get('/database/foods')
    return response.data
  },

  getFoodDetail: async (foodName) => {
    const response = await api.get(`/database/foods/${encodeURIComponent(foodName)}`)
    return response.data
  },

  searchFoods: async (keyword) => {
    const response = await api.get('/database/search', {
      params: { keyword }
    })
    return response.data
  },

  getSimilarFoods: async (foodName) => {
    const response = await api.get(`/database/similar/${encodeURIComponent(foodName)}`)
    return response.data
  },

  getHealth: async () => {
    const response = await api.get('/health')
    return response.data
  }
}

export default api
