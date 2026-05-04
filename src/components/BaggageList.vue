<template>
  <div class="baggage-list">
    <h1>Управление багажом</h1>
    
    <div class="filters">
      <input v-model="filters.flight" placeholder="Фильтр по рейсу" @input="debouncedSearch" />
      <select v-model="filters.status" @change="loadBaggage">
        <option value="">Все статусы</option>
        <option value="pending">Ожидает</option>
        <option value="loaded">Загружен</option>
      </select>
    </div>

    <div class="table-container">
      <table>
        <thead>
          <tr>
            <th>QR код</th>
            <th>Пассажир</th>
            <th>Рейс</th>
            <th>Вес (кг)</th>
            <th>Статус</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="item.id">
            <td class="qr-cell">
              <div v-if="item.qr_image" class="qr-wrapper">
                <img :src="item.qr_image" alt="QR код" class="qr-small" />
                <a :href="item.qr_image" download="qrcode.png" class="btn-download-qr" title="Скачать QR">
                  📥
                </a>
              </div>
              <span v-else class="no-qr">Нет QR</span>
            </td>
            <td>
              <input v-if="editingId === item.id" v-model="editForm.passenger_name" />
              <span v-else>{{ item.passenger_name }}</span>
            </td>
            <td>
              <input v-if="editingId === item.id" v-model="editForm.flight_number" />
              <span v-else>{{ item.flight_number }}</span>
            </td>
            <td>
              <input v-if="editingId === item.id" type="number" step="0.1" v-model="editForm.weight" />
              <span v-else>{{ item.weight }}</span>
            </td>
            <td>
              <span :class="'status-' + item.status">{{ item.status === 'loaded' ? 'Загружен' : 'Ожидает' }}</span>
            </td>
            <td class="actions">
              <button v-if="item.status === 'pending'" @click="scanBaggage(item.id)" class="btn-scan" title="Сканировать">
                📷
              </button>
              <button v-if="editingId === item.id" @click="saveEdit(item.id)" class="btn-save" title="Сохранить">
                💾
              </button>
              <button v-else @click="startEdit(item)" class="btn-edit" title="Редактировать">
                ✏️
              </button>
              <button @click="deleteBaggage(item.id)" class="btn-delete" title="Удалить">
                🗑️
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="pagination">
      <button @click="changePage(currentPage - 1)" :disabled="currentPage === 1">
        ← Назад
      </button>
      <span>Страница {{ currentPage }} из {{ totalPages }}</span>
      <button @click="changePage(currentPage + 1)" :disabled="currentPage === totalPages">
        Вперед →
      </button>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../api'
import { toast } from 'vue3-toastify'
import debounce from 'lodash/debounce'

export default {
  setup() {
    const items = ref([])
    const currentPage = ref(1)
    const totalPages = ref(1)
    const editingId = ref(null)
    const editForm = ref({})
    const filters = ref({ flight: '', status: '' })

    const loadBaggage = async () => {
      try {
        const params = new URLSearchParams({
          page: currentPage.value,
          ...filters.value
        })
        
        const response = await api.get(`/baggage?${params}`)
        items.value = response.data.items
        totalPages.value = response.data.pages
      } catch (error) {
        toast.error('Ошибка загрузки')
      }
    }

    const scanBaggage = async (id) => {
      try {
        await api.post(`/baggage/${id}/scan`)
        toast.success('Багаж загружен')
        loadBaggage()
      } catch (error) {
        toast.error(error.response?.data?.error || 'Ошибка сканирования')
      }
    }

    const startEdit = (item) => {
      editingId.value = item.id
      editForm.value = { ...item }
    }

    const saveEdit = async (id) => {
      try {
        await api.put(`/baggage/${id}`, editForm.value)
        toast.success('Данные обновлены')
        editingId.value = null
        loadBaggage()
      } catch (error) {
        toast.error('Ошибка обновления')
      }
    }

    const deleteBaggage = async (id) => {
      if (!confirm('Удалить багаж?')) return
      
      try {
        await api.delete(`/baggage/${id}`)
        toast.success('Багаж удален')
        loadBaggage()
      } catch (error) {
        toast.error('Ошибка удаления')
      }
    }

    const changePage = (page) => {
      currentPage.value = page
      loadBaggage()
    }

    const debouncedSearch = debounce(loadBaggage, 500)

    onMounted(loadBaggage)

    return {
      items,
      currentPage,
      totalPages,
      editingId,
      editForm,
      filters,
      scanBaggage,
      startEdit,
      saveEdit,
      deleteBaggage,
      changePage,
      debouncedSearch
    }
  }
}
</script>

<style scoped>
.baggage-list {
  max-width: 1400px;
  margin: 2rem auto;
  padding: 0 1rem;
}

h1 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
}

.filters {
  display: flex;
  gap: 1rem;
  margin: 1rem 0 2rem;
}

.filters input, .filters select {
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.filters input {
  flex: 2;
}

.filters select {
  flex: 1;
}

.table-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #eee;
}

th {
  background: #f8f9fa;
  font-weight: 600;
  color: #2c3e50;
}

tr:hover {
  background: #f8f9fa;
}

.qr-cell {
  width: 100px;
  text-align: center;
}

.qr-wrapper {
  position: relative;
  display: inline-block;
}

.qr-small {
  width: 60px;
  height: 60px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.btn-download-qr {
  position: absolute;
  bottom: -5px;
  right: -5px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #27ae60;
  color: white;
  text-decoration: none;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  border: 2px solid white;
}

.btn-download-qr:hover {
  background: #2ecc71;
}

.no-qr {
  color: #95a5a6;
  font-size: 0.9rem;
}

.status-pending {
  color: #f39c12;
  font-weight: 600;
  background: #fff3e0;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  display: inline-block;
}

.status-loaded {
  color: #27ae60;
  font-weight: 600;
  background: #e8f5e9;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  display: inline-block;
}

.actions {
  white-space: nowrap;
}

.actions button {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.2rem;
  margin: 0 0.25rem;
  padding: 0.5rem;
  border-radius: 4px;
  transition: all 0.3s ease;
}

.actions button:hover {
  background: #f0f0f0;
  transform: scale(1.1);
}

.btn-scan {
  color: #27ae60;
}

.btn-edit {
  color: #3498db;
}

.btn-delete {
  color: #e74c3c;
}

.btn-save {
  color: #27ae60;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.pagination button {
  padding: 0.5rem 1rem;
  border: 1px solid #ddd;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.pagination button:hover:not(:disabled) {
  background: #3498db;
  color: white;
  border-color: #3498db;
}

.pagination button:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
  opacity: 0.5;
}

@media (max-width: 768px) {
  .filters {
    flex-direction: column;
  }
  
  th, td {
    padding: 0.75rem;
  }
  
  .actions button {
    font-size: 1rem;
    padding: 0.25rem;
  }
}
</style>
