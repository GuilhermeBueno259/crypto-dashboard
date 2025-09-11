<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h1>Dashboard</h1>
      <button @click="importData" class="btn" :disabled="importing">
        {{ importing ? 'Importando...' : 'Importar Dados' }}
      </button>
    </div>

    <!-- Barra de Progresso da Importação -->
    <div v-if="importRunning || importProgress > 0" class="import-progress">
      <div class="progress-header">
        <h3>Importação em Andamento</h3>
        <span class="progress-percentage">{{ Math.round(importProgress) }}%</span>
      </div>
      <div class="progress-bar">
        <div
          class="progress-fill"
          :style="{ width: importProgress + '%' }"
        ></div>
      </div>
      <div class="progress-status">
        {{ importStatus }}
      </div>
    </div>

    <div v-if="error" class="error">
      {{ error }}
    </div>

    <div v-if="success" class="success">
      {{ success }}
    </div>

    <div v-if="loading" class="loading">
      Carregando indicadores...
    </div>

    <div v-else-if="indicators" class="indicators-grid">
      <div class="card">
        <h3>Total de Criptomoedas</h3>
        <div class="metric-value">{{ indicators.total_cryptocurrencies || 0 }}</div>
      </div>

      <div class="card">
        <h3>Market Cap Total</h3>
        <div class="metric-value">
          R$ {{ formatNumber(indicators.total_market_cap || 0) }}
        </div>
      </div>

      <div class="card">
        <h3>Média de Variação 24h</h3>
        <div class="metric-value" :class="getChangeClass(indicators.average_price_change_24h)">
          {{ formatPercentage(indicators.average_price_change_24h || 0) }}%
        </div>
      </div>

      <div class="card">
        <h3>Última Importação</h3>
        <div class="metric-value">
          {{ formatDate(indicators.last_import) || 'Nunca' }}
        </div>
      </div>
    </div>

    <div v-if="indicators && (indicators.top_gainers?.length || indicators.top_losers?.length)" class="top-cryptos">
      <div class="card">
        <h3>Top Gainers (24h)</h3>
        <div v-if="indicators.top_gainers?.length" class="crypto-list">
          <div
            v-for="crypto in indicators.top_gainers"
            :key="crypto.id"
            class="crypto-item"
          >
            <span class="crypto-name">{{ crypto.name }} ({{ crypto.symbol }})</span>
            <span class="crypto-change text-success">
              +{{ formatPercentage(crypto.price_change_percentage_24h) }}%
            </span>
          </div>
        </div>
        <div v-else class="no-data">Nenhum dado disponível</div>
      </div>

      <div class="card">
        <h3>Top Losers (24h)</h3>
        <div v-if="indicators.top_losers?.length" class="crypto-list">
          <div
            v-for="crypto in indicators.top_losers"
            :key="crypto.id"
            class="crypto-item"
          >
            <span class="crypto-name">{{ crypto.name }} ({{ crypto.symbol }})</span>
            <span class="crypto-change text-danger">
              {{ formatPercentage(crypto.price_change_percentage_24h) }}%
            </span>
          </div>
        </div>
        <div v-else class="no-data">Nenhum dado disponível</div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../services/api'

export default {
  name: 'Dashboard',
  setup () {
    const indicators = ref(null)
    const loading = ref(false)
    const importing = ref(false)
    const error = ref('')
    const success = ref('')
    const importProgress = ref(0)
    const importStatus = ref('')
    const importRunning = ref(false)

    const loadIndicators = async () => {
      loading.value = true
      error.value = ''

      try {
        const response = await api.get('/indicadores')
        indicators.value = response.data
      } catch (err) {
        error.value = 'Erro ao carregar indicadores: ' + (err.response?.data?.detail || err.message)
      } finally {
        loading.value = false
      }
    }

    const simulateProgress = () => {
      // Simular progresso da importação
      const progressInterval = setInterval(() => {
        if (importProgress.value < 90) {
          importProgress.value += Math.random() * 10
          if (importProgress.value < 30) {
            importStatus.value = 'Conectando com a API do CoinGecko...'
          } else if (importProgress.value < 60) {
            importStatus.value = 'Buscando dados das criptomoedas...'
          } else if (importProgress.value < 90) {
            importStatus.value = 'Processando e salvando dados...'
          }
        }
      }, 500)

      return progressInterval
    }

    const importData = async () => {
      importing.value = true
      error.value = ''
      success.value = ''
      importProgress.value = 0
      importStatus.value = 'Iniciando importação...'
      importRunning.value = true

      // Iniciar simulação de progresso
      const progressInterval = simulateProgress()

      try {
        const response = await api.post('/importar')

        // Finalizar progresso
        clearInterval(progressInterval)
        importProgress.value = 100
        importStatus.value = 'Importação concluída!'

        success.value = `Dados importados com sucesso! ${response.data.records_imported} registros adicionados.`
        await loadIndicators()
      } catch (err) {
        clearInterval(progressInterval)
        error.value = 'Erro ao importar dados: ' + (err.response?.data?.detail || err.message)
        importStatus.value = 'Erro na importação'
      } finally {
        importing.value = false
        importRunning.value = false
        // Limpar progresso após 3 segundos
        setTimeout(() => {
          importProgress.value = 0
          importStatus.value = ''
        }, 3000)
      }
    }

    const formatNumber = (num) => {
      if (num >= 1e12) return (num / 1e12).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'T'
      if (num >= 1e9) return (num / 1e9).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'B'
      if (num >= 1e6) return (num / 1e6).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'M'
      if (num >= 1e3) return (num / 1e3).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'K'
      return num.toLocaleString('pt-BR', { maximumFractionDigits: 2 })
    }

    const formatPercentage = (num) => {
      return num ? num.toFixed(2).replace('.', ',') : '0,00'
    }

    const formatDate = (dateString) => {
      if (!dateString) return null
      return new Date(dateString).toLocaleString('pt-BR')
    }

    const getChangeClass = (change) => {
      if (change > 0) return 'text-success'
      if (change < 0) return 'text-danger'
      return ''
    }

    onMounted(() => {
      loadIndicators()
    })

    return {
      indicators,
      loading,
      importing,
      error,
      success,
      importProgress,
      importStatus,
      importRunning,
      importData,
      formatNumber,
      formatPercentage,
      formatDate,
      getChangeClass
    }
  }
}
</script>

<style scoped>
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.dashboard-header h1 {
  color: #333;
}

.indicators-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.metric-value {
  font-size: 2rem;
  font-weight: bold;
  color: #333;
  margin-top: 0.5rem;
}

.top-cryptos {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.crypto-list {
  margin-top: 1rem;
}

.crypto-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 1px solid #eee;
}

.crypto-item:last-child {
  border-bottom: none;
}

.crypto-name {
  font-weight: 500;
}

.crypto-change {
  font-weight: bold;
}

.no-data {
  text-align: center;
  color: #666;
  padding: 2rem;
  font-style: italic;
}

/* Estilos da Barra de Progresso */
.import-progress {
  background: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 1.5rem;
  margin: 1rem 0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.progress-header h3 {
  margin: 0;
  color: #333;
  font-size: 1.1rem;
}

.progress-percentage {
  font-weight: bold;
  color: #007bff;
  font-size: 1.2rem;
}

.progress-bar {
  width: 100%;
  height: 20px;
  background-color: #e9ecef;
  border-radius: 10px;
  overflow: hidden;
  margin-bottom: 0.5rem;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #007bff, #0056b3);
  border-radius: 10px;
  transition: width 0.3s ease;
  position: relative;
}

.progress-fill::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent
  );
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.progress-status {
  text-align: center;
  color: #666;
  font-size: 0.9rem;
  font-style: italic;
}
</style>
