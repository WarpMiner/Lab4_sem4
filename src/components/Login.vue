<template>
  <div class="auth-container">
    <form @submit.prevent="handleLogin" class="auth-form">
      <h2>Вход в систему</h2>
      <div class="form-group">
        <label>Имя пользователя</label>
        <input v-model="username" type="text" required />
      </div>
      <div class="form-group">
        <label>Пароль</label>
        <input v-model="password" type="password" required />
      </div>
      <button type="submit" :disabled="loading">
        {{ loading ? 'Вход...' : 'Войти' }}
      </button>
      <p>Нет аккаунта? <router-link to="/register">Регистрация</router-link></p>
    </form>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { toast } from 'vue3-toastify'
import { useAuth } from '../store'

export default {
  setup() {
    const router = useRouter()
    const { setAuth } = useAuth()
    const username = ref('')
    const password = ref('')
    const loading = ref(false)

    const handleLogin = async () => {
      loading.value = true
      try {
        const response = await api.post('/login', {
          username: username.value,
          password: password.value
        })
        
        // Используем store для установки авторизации с access и refresh токенами
        setAuth(
          response.data.access_token, 
          response.data.refresh_token, 
          response.data.user
        )
        
        toast.success('Вход выполнен успешно')
        router.push('/')
      } catch (error) {
        toast.error(error.response?.data?.error || 'Ошибка входа')
      } finally {
        loading.value = false
      }
    }

    return { username, password, loading, handleLogin }
  }
}
</script>

<style scoped>
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
}
.auth-form {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
  p {
    margin-top: 1rem;
  }
}
.form-group {
  margin-bottom: 1rem;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
}
.form-group input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
}
button {
  width: 100%;
  padding: 0.75rem;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
button:disabled {
  background: #95a5a6;
}
</style>
