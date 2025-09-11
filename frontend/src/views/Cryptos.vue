<template>
  <div class="cryptos">
    <div class="cryptos-header">
      <h1>Criptomoedas</h1>
      <div class="filters">
        <input
          v-model="filters.symbol"
          type="text"
          placeholder="Filtrar por símbolo (ex: BTC)"
          class="filter-input"
        />
        <button @click="applyFilters" class="btn">Filtrar</button>
        <button @click="clearFilters" class="btn btn-secondary">Limpar</button>
      </div>
    </div>

    <div class="advanced-filters">
      <div class="filter-row">
        <div class="form-group">
          <label>Preço Mínimo:</label>
          <input
            v-model.number="filters.min_price"
            type="number"
            step="0.01"
            placeholder="0.00"
          />
        </div>
        <div class="form-group">
          <label>Preço Máximo:</label>
          <input
            v-model.number="filters.max_price"
            type="number"
            step="0.01"
            placeholder="1000000.00"
          />
        </div>
        <div class="form-group">
          <label>Market Cap Mínimo:</label>
          <input
            v-model.number="filters.min_market_cap"
            type="number"
            step="1000000"
            placeholder="0"
          />
        </div>
        <div class="form-group">
          <label>Market Cap Máximo:</label>
          <input
            v-model.number="filters.max_market_cap"
            type="number"
            step="1000000"
            placeholder="1000000000000"
          />
        </div>
      </div>
      <div class="filter-row">
        <div class="form-group">
          <label>Volume Mínimo:</label>
          <input
            v-model.number="filters.min_volume"
            type="number"
            step="1000000"
            placeholder="0"
          />
        </div>
        <div class="form-group">
          <label>Volume Máximo:</label>
          <input
            v-model.number="filters.max_volume"
            type="number"
            step="1000000"
            placeholder="1000000000000"
          />
        </div>
        <div class="form-group">
          <label>Variação Mínima (%):</label>
          <input
            v-model.number="filters.min_price_change"
            type="number"
            step="0.01"
            placeholder="-100"
          />
        </div>
        <div class="form-group">
          <label>Variação Máxima (%):</label>
          <input
            v-model.number="filters.max_price_change"
            type="number"
            step="0.01"
            placeholder="1000"
          />
        </div>
      </div>
    </div>

    <div v-if="error" class="error">
      {{ error }}
    </div>

    <div v-if="loading" class="loading">
      Carregando criptomoedas...
    </div>

    <div v-else-if="cryptos.length === 0" class="no-data">
      Nenhuma criptomoeda encontrada com os filtros aplicados.
    </div>

    <div v-else class="cryptos-grid">
      <div
        v-for="crypto in cryptos"
        :key="crypto.id"
        class="crypto-card"
      >
        <div class="crypto-header">
          <h3>{{ crypto.name }}</h3>
          <span class="crypto-symbol">{{ crypto.symbol.toUpperCase() }}</span>
        </div>

        <div class="crypto-price">
          <span class="price">R$ {{ formatPrice(crypto.current_price) }}</span>
          <span
            class="price-change"
            :class="getChangeClass(crypto.price_change_percentage_24h)"
          >
            {{ formatPercentage(crypto.price_change_percentage_24h) }}%
          </span>
        </div>

        <div class="crypto-stats">
          <div class="stat">
            <span class="stat-label">Market Cap:</span>
            <span class="stat-value">R$ {{ formatNumber(crypto.market_cap) }}</span>
          </div>
          <div class="stat">
            <span class="stat-label">Volume 24h:</span>
            <span class="stat-value">R$ {{ formatNumber(crypto.total_volume) }}</span>
          </div>
          <div class="stat">
            <span class="stat-label">Rank:</span>
            <span class="stat-value">#{{ crypto.market_cap_rank || 'N/A' }}</span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="cryptos.length > 0" class="pagination">
      <button
        @click="loadMore"
        class="btn"
        :disabled="loading"
      >
        {{ loading ? 'Carregando...' : 'Carregar Mais' }}
      </button>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../services/api'

export default {
  name: 'Cryptos',
  setup () {
    const cryptos = ref([])
    const loading = ref(false)
    const error = ref('')
    const offset = ref(0)
    const limit = 20

    const filters = ref({
      symbol: '',
      min_price: null,
      max_price: null,
      min_market_cap: null,
      max_market_cap: null,
      min_volume: null,
      max_volume: null,
      min_price_change: null,
      max_price_change: null
    })

    const loadCryptos = async (reset = false) => {
      if (reset) {
        offset.value = 0
        cryptos.value = []
      }

      loading.value = true
      error.value = ''

      try {
        const params = {
          limit,
          offset: offset.value,
          ...Object.fromEntries(
            Object.entries(filters.value).filter(([_, value]) => value !== null && value !== '')
          )
        }

        const response = await api.get('/cryptos', { params })

        if (reset) {
          cryptos.value = response.data
        } else {
          cryptos.value.push(...response.data)
        }

        offset.value += limit
      } catch (err) {
        error.value = 'Erro ao carregar criptomoedas: ' + (err.response?.data?.detail || err.message)
      } finally {
        loading.value = false
      }
    }

    const applyFilters = () => {
      loadCryptos(true)
    }

    const clearFilters = () => {
      filters.value = {
        symbol: '',
        min_price: null,
        max_price: null,
        min_market_cap: null,
        max_market_cap: null,
        min_volume: null,
        max_volume: null,
        min_price_change: null,
        max_price_change: null
      }
      loadCryptos(true)
    }

    const loadMore = () => {
      loadCryptos(false)
    }

    const formatPrice = (price) => {
      if (!price) return '0,00'
      return price.toLocaleString('pt-BR', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 8
      })
    }

    const formatNumber = (num) => {
      if (!num) return '0'
      if (num >= 1e12) return (num / 1e12).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'T'
      if (num >= 1e9) return (num / 1e9).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'B'
      if (num >= 1e6) return (num / 1e6).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'M'
      if (num >= 1e3) return (num / 1e3).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + 'K'
      return num.toLocaleString('pt-BR', { maximumFractionDigits: 2 })
    }

    const formatPercentage = (num) => {
      if (!num) return '0,00'
      return num.toFixed(2).replace('.', ',')
    }

    const getChangeClass = (change) => {
      if (change > 0) return 'text-success'
      if (change < 0) return 'text-danger'
      return ''
    }

    onMounted(() => {
      loadCryptos(true)
    })

    return {
      cryptos,
      loading,
      error,
      filters,
      loadCryptos,
      applyFilters,
      clearFilters,
      loadMore,
      formatPrice,
      formatNumber,
      formatPercentage,
      getChangeClass
    }
  }
}
</script>

<style scoped>
.cryptos-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.cryptos-header h1 {
  color: #333;
}

.filters {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.filter-input {
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 5px;
  font-size: 1rem;
  min-width: 250px;
}

.btn-secondary {
  background: #6c757d;
}

.btn-secondary:hover {
  background: #5a6268;
}

.advanced-filters {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

.filter-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.filter-row:last-child {
  margin-bottom: 0;
}

.cryptos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.crypto-card {
  background: white;
  border-radius: 10px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.crypto-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.crypto-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.crypto-header h3 {
  margin: 0;
  color: #333;
}

.crypto-symbol {
  background: #667eea;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 15px;
  font-size: 0.875rem;
  font-weight: bold;
}

.crypto-price {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.price {
  font-size: 1.5rem;
  font-weight: bold;
  color: #333;
}

.price-change {
  font-weight: bold;
  font-size: 1.1rem;
}

.crypto-stats {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.stat {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-label {
  color: #666;
  font-size: 0.875rem;
}

.stat-value {
  font-weight: 500;
  color: #333;
}

.pagination {
  text-align: center;
}

.no-data {
  text-align: center;
  color: #666;
  padding: 3rem;
  font-style: italic;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

@media (max-width: 768px) {
  .cryptos-header {
    flex-direction: column;
    align-items: stretch;
  }

  .filters {
    flex-direction: column;
  }

  .filter-input {
    min-width: auto;
  }

  .cryptos-grid {
    grid-template-columns: 1fr;
  }
}
</style>
