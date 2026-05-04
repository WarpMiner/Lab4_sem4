<template>
  <div class="auth-container">
    <form @submit.prevent="handleRegister" class="auth-form">
      <h2>Регистрация</h2>
      <div class="form-group">
        <label>Имя пользователя</label>
        <input v-model="username" type="text" required />
      </div>
      <div class="form-group">
        <label>Email</label>
        <input v-model="email" type="email" required />
      </div>
      <div class="form-group">
        <label>Пароль</label>
        <input v-model="password" type="password" required />
      </div>
      <button type="submit" :disabled="loading">
        {{ loading ? 'Регистрация...' : 'Зарегистрироваться' }}
      </button>
      <p>Уже есть аккаунт? <router-link to="/login">Вход</router-link></p>
    </form>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { toast } from 'vue3-toastify'

export default {
  setup() {
    const router = useRouter()
    const username = ref('')
    const email = ref('')
    const password = ref('')
    const loading = ref(false)

    const handleRegister = async () => {
      loading.value = true
      try {
        await api.post('/register', {
          username: username.value,
          email: email.value,
          password: password.value
        })
        
        toast.success('Регистрация успешна')
        router.push('/login')
      } catch (error) {
        toast.error(error.response?.data?.error || 'Ошибка регистрации')
      } finally {
        loading.value = false
      }
    }

    return { username, email, password, loading, handleRegister }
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
</style>
