import { reactive } from 'vue'
import api from './api'

// Создаем реактивное состояние
const state = reactive({
    accessToken: localStorage.getItem('accessToken'),
    refreshToken: localStorage.getItem('refreshToken'),
    user: JSON.parse(localStorage.getItem('user') || 'null')
})

// Методы для работы с состоянием
export const useAuth = () => {
    const setAuth = (accessToken, refreshToken, user) => {
        state.accessToken = accessToken
        state.refreshToken = refreshToken
        state.user = user
        localStorage.setItem('accessToken', accessToken)
        localStorage.setItem('refreshToken', refreshToken)
        localStorage.setItem('user', JSON.stringify(user))
        
        // Запускаем проверку токена
        startTokenCheck()
    }

    const clearAuth = () => {
        // Отзываем refresh токен на сервере
        if (state.refreshToken) {
            api.post('/logout', { refresh_token: state.refreshToken })
                .catch(() => {})
        }
        
        state.accessToken = null
        state.refreshToken = null
        state.user = null
        localStorage.removeItem('accessToken')
        localStorage.removeItem('refreshToken')
        localStorage.removeItem('user')
        
        // Останавливаем проверку токена
        stopTokenCheck()
    }

    const isAuthenticated = () => {
        return !!state.accessToken && !!state.user
    }

    const getUser = () => {
        return state.user
    }

    const getAccessToken = () => {
        return state.accessToken
    }

    const getRefreshToken = () => {
        return state.refreshToken
    }

    const updateAccessToken = (newAccessToken) => {
        state.accessToken = newAccessToken
        localStorage.setItem('accessToken', newAccessToken)
    }

    // Проверка и обновление токена
    let tokenCheckInterval = null

    const startTokenCheck = () => {
        // Проверяем токен каждые 10 минут
        tokenCheckInterval = setInterval(async () => {
            if (!isAuthenticated()) return
            
            try {
                // Пробуем обновить токен
                const response = await api.post('/refresh', {
                    refresh_token: state.refreshToken
                })
                
                if (response.data.access_token) {
                    updateAccessToken(response.data.access_token)
                    console.log('Токен успешно обновлен')
                }
            } catch (error) {
                console.error('Ошибка обновления токена:', error)
                // Если не удалось обновить - выходим
                if (error.response?.status === 401) {
                    clearAuth()
                }
            }
        }, 10 * 60 * 1000) // 10 минут
    }

    const stopTokenCheck = () => {
        if (tokenCheckInterval) {
            clearInterval(tokenCheckInterval)
            tokenCheckInterval = null
        }
    }

    // Запускаем проверку если уже авторизованы
    if (isAuthenticated()) {
        startTokenCheck()
    }

    return {
        state,
        setAuth,
        clearAuth,
        isAuthenticated,
        getUser,
        getAccessToken,
        getRefreshToken,
        updateAccessToken
    }
}
