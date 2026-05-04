<template>
  <div class="add-baggage">
    <h1>Добавление багажа</h1>
    
    <form @submit.prevent="handleSubmit" class="baggage-form" v-if="!qrCode">
      <div class="form-group">
        <label>Имя пассажира</label>
        <input maxlength="100" v-model="form.passenger_name" required />
      </div>
      
      <div class="form-group">
        <label>Номер рейса</label>
        <input maxlength="20" v-model="form.flight_number" required />
      </div>
      
      <div class="form-group">
        <label>Вес (кг)</label>
        <input type="number" max="1000" step="0.1" v-model="form.weight" required />
      </div>
      
      <button type="submit" :disabled="loading">
        {{ loading ? 'Создание...' : 'Создать багаж' }}
      </button>
    </form>

    <div v-if="qrCode" class="qr-result">
      <h2>QR код создан</h2>
      <div class="qr-image-container">
        <img :src="qrCode" alt="QR код" />
      </div>
      <p class="qr-text">Код: <strong>{{ qrText }}</strong></p>
      
      <div class="qr-actions">
        <a :href="qrCode" download="qrcode.png" class="btn-download">
          📥 Скачать QR код
        </a>
        <button @click="addAnother" class="btn-another">
          ➕ Добавить еще багаж
        </button>
        <router-link to="/baggage" class="btn-view">
          📋 Перейти к списку
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import api from '../api'
import { toast } from 'vue3-toastify'

export default {
  setup() {
    const loading = ref(false)
    const qrCode = ref(null)
    const qrText = ref(null)
    const form = ref({
      passenger_name: '',
      flight_number: '',
      weight: ''
    })

    const handleSubmit = async () => {
      loading.value = true
      try {
        const response = await api.post('/baggage', form.value)
        qrCode.value = response.data.qr_image
        qrText.value = response.data.qr_code
        toast.success('Багаж создан')
        
        // Очищаем форму
        form.value = {
          passenger_name: '',
          flight_number: '',
          weight: ''
        }
      } catch (error) {
        toast.error('Ошибка создания')
      } finally {
        loading.value = false
      }
    }

    const addAnother = () => {
      qrCode.value = null
      qrText.value = null
    }

    return { form, loading, qrCode, qrText, handleSubmit, addAnother }
  }
}
</script>

<style scoped>
.add-baggage {
  max-width: 600px;
  margin: 2rem auto;
  padding: 0 1rem;
  h1 {
    text-align: center;
  }
}
.baggage-form {
  background: white;
  padding: 2rem;
  margin-top: 1rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.form-group {
  margin-bottom: 1rem;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}
.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}
.form-group input:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 2px rgba(52,152,219,0.2);
}
button {
  width: 100%;
  padding: 0.75rem;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
}
button:hover:not(:disabled) {
  background: #2980b9;
}
button:disabled {
  background: #95a5a6;
  cursor: not-allowed;
}
.qr-result {
  margin-top: 2rem;
  text-align: center;
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.qr-image-container {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 8px;
  margin: 1.5rem 0;
  display: inline-block;
}
.qr-result img {
  max-width: 250px;
  height: auto;
}
.qr-text {
  font-size: 1.1rem;
  margin: 1rem 0;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 4px;
}
.qr-actions {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  justify-content: center;
  margin-top: 2rem;
  flex-wrap: wrap;
}
.btn-download, .btn-another, .btn-view {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.3s ease;
  cursor: pointer;
  border: none;
  font-size: 1rem;
}
.btn-download {
  background: #27ae60;
  color: white;
}
.btn-download:hover {
  background: #2ecc71;
}
.btn-another {
  background: #3498db;
  color: white;
}
.btn-another:hover {
  background: #2980b9;
}
.btn-view {
  background: #f39c12;
  color: white;
}
.btn-view:hover {
  background: #e67e22;
}
</style>
