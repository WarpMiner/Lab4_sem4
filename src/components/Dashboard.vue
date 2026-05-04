<template>
  <div class="dashboard">
    <h1>Панель управления</h1>
    
    <div class="stats-grid" v-if="stats">
      <div class="stat-card">
        <h3>Всего багажа</h3>
        <p class="stat-value">{{ stats.total }}</p>
      </div>
      <div class="stat-card">
        <h3>Загружено</h3>
        <p class="stat-value">{{ stats.loaded }}</p>
      </div>
      <div class="stat-card">
        <h3>Ожидает</h3>
        <p class="stat-value">{{ stats.pending }}</p>
      </div>
      <div class="stat-card">
        <h3>Загружено сегодня</h3>
        <p class="stat-value">{{ stats.today_loaded }}</p>
      </div>
    </div>

    <div class="recent-scans">
      <h2>Последние сканирования</h2>
      <table>
        <thead>
          <tr>
            <th>QR код</th>
            <th>Пассажир</th>
            <th>Рейс</th>
            <th>Время</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in recentItems" :key="item.id">
            <td>{{ item.qr_code }}</td>
            <td>{{ item.passenger_name }}</td>
            <td>{{ item.flight_number }}</td>
            <td>{{ new Date(item.scanned_at).toLocaleString() }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../api'
import { toast } from 'vue3-toastify'

export default {
  setup() {
    const stats = ref(null)
    const recentItems = ref([])

    const loadData = async () => {
      try {
        const [statsRes, baggageRes] = await Promise.all([
          api.get('/stats'),
          api.get('/baggage?page=1&per_page=5')
        ])
        
        stats.value = statsRes.data
        recentItems.value = baggageRes.data.items.filter(i => i.scanned_at)
      } catch (error) {
        toast.error('Ошибка загрузки данных')
      }
    }

    onMounted(loadData)

    return { stats, recentItems }
  }
}
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 1rem;
}
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 2rem 0;
}
.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  text-align: center;
}
.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #3498db;
}
table {
  width: 100%;
  background: white;
  border-collapse: collapse;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
th, td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #ddd;
}
th {
  background: #f8f9fa;
}
</style>
