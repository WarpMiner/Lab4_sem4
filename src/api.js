import axios from 'axios'
import router from './router'
import { useAuth } from './store'

const api = axios.create({
    baseURL: 'http://localhost:5000/api',
    withCredentials: true
})

// Перехватчик запросов
api.interceptors.request.use(config => {
    const { getAccessToken, isAuthenticated } = useAuth()
    
    if (isAuthenticated()) {
        config.headers.Authorization = `Bearer ${getAccessToken()}`
    }
    
    return config
})

// Перехватчик ответов
api.interceptors.response.use(
    response => response,
    async error => {
        const originalRequest = error.config
        const { getRefreshToken, updateAccessToken, clearAuth, isAuthenticated } = useAuth()
        
        // Если ошибка 401 и это не запрос на обновление токена
        if (error.response?.status === 401 && 
            !originalRequest._retry && 
            originalRequest.url !== '/refresh') {
            
            originalRequest._retry = true
            
            try {
                // Пробуем обновить токен
                const response = await api.post('/refresh', {
                    refresh_token: getRefreshToken()
                })
                
                if (response.data.access_token) {
                    updateAccessToken(response.data.access_token)
                    
                    // Повторяем исходный запрос с новым токеном
                    originalRequest.headers.Authorization = `Bearer ${response.data.access_token}`
                    return api(originalRequest)
                }
            } catch (refreshError) {
                // Если не удалось обновить токен - выходим
                clearAuth()
                router.push('/login')
                return Promise.reject(refreshError)
            }
        }
        
        return Promise.reject(error)
    }
)

export default api