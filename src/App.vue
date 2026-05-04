<template>
  <div id="app">
    <!-- Навбар показывается только если пользователь авторизован -->
    <nav v-if="authState.isAuthenticated" class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <h2>Baggage System</h2>
        </div>
        <div class="nav-links">
          <router-link to="/" class="nav-link" :class="{ active: $route.path === '/' }">
            Главная
          </router-link>
          <router-link to="/baggage" class="nav-link" :class="{ active: $route.path === '/baggage' }">
            Список багажа
          </router-link>
          <router-link to="/add" class="nav-link btn-add" :class="{ active: $route.path === '/add' }">
            ➕ Добавить багаж
          </router-link>
          <button @click="handleLogout" class="btn-logout">
            Выйти ({{ authState.user?.username || 'Пользователь' }})
          </button>
        </div>
      </div>
    </nav>
    
    <!-- Основной контент -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from './store'
import api from './api'
import { toast } from 'vue3-toastify'

export default {
  setup() {
    const router = useRouter()
    const { state, clearAuth, isAuthenticated, getUser } = useAuth()

    const authState = computed(() => ({
      isAuthenticated: isAuthenticated(),
      user: getUser()
    }))

    const handleLogout = async () => {
      clearAuth()
      router.push('/login')
      toast.info('Вы вышли из системы')
    }

    // Проверяем валидность токена при загрузке приложения
    onMounted(async () => {
      if (isAuthenticated()) {
        try {
          await api.get('/validate')
        } catch (error) {
          // Если токен невалидный - выходим
          clearAuth()
          router.push('/login')
        }
      }
    })

    return { authState, handleLogout }
  }
}
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  min-height: 100vh;
  background: #f5f7fa;
}

.navbar {
  background: #2c3e50;
  color: white;
  padding: 1rem 2rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.nav-container {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-brand h2 {
  font-size: 1.5rem;
  font-weight: 600;
  color: #ecf0f1;
  margin: 0;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.nav-link {
  color: #ecf0f1;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  transition: all 0.3s ease;
  font-weight: 500;
}

.nav-link:hover {
  background: rgba(255,255,255,0.1);
  transform: translateY(-2px);
}

.nav-link.active {
  background: #3498db;
  color: white;
}

.btn-add {
  background: #27ae60;
  color: white;
  padding: 0.5rem 1.2rem;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
}

.btn-add:hover {
  background: #2ecc71;
}

.btn-logout {
  background: #e74c3c;
  color: white;
  border: none;
  padding: 0.5rem 1.2rem;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
  margin-left: 1rem;
}

.btn-logout:hover {
  background: #c0392b;
  transform: translateY(-2px);
}

.main-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 2rem;
}

@media (max-width: 768px) {
  .nav-container {
    flex-direction: column;
    gap: 1rem;
  }
  
  .nav-links {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .main-content {
    padding: 1rem;
  }
}
</style>
