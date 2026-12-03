import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: { Accept: 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function getApiErrorMessage(error) {
  const detail = error.response?.data?.detail

  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join('. ')
  }

  if (!error.response) {
    return 'Не удалось связаться с сервером. Проверьте подключение и попробуйте ещё раз.'
  }

  return 'Не удалось выполнить запрос. Попробуйте ещё раз.'
}

export default api
