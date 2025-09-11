<template>
  <div class="auth-container">
    <div class="auth-card">
      <h2>Registrar</h2>
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label for="username">Usuário:</label>
          <input
            id="username"
            v-model="form.username"
            type="text"
            required
            placeholder="Digite seu usuário"
          />
        </div>

        <div class="form-group">
          <label for="email">Email:</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            required
            placeholder="Digite seu email"
          />
        </div>

        <div class="form-group">
          <label for="password">Senha:</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            required
            placeholder="Digite sua senha"
          />
        </div>

        <button type="submit" class="btn" :disabled="loading">
          {{ loading ? 'Registrando...' : 'Registrar' }}
        </button>

        <div v-if="error" class="error">
          {{ error }}
        </div>

        <div v-if="success" class="success">
          {{ success }}
        </div>
      </form>

      <p class="auth-link">
        Já tem uma conta?
        <router-link to="/login">Faça login</router-link>
      </p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export default {
  name: 'Register',
  setup () {
    const router = useRouter()
    const authStore = useAuthStore()

    const form = ref({
      username: '',
      email: '',
      password: ''
    })

    const loading = ref(false)
    const error = ref('')
    const success = ref('')

    const handleRegister = async () => {
      loading.value = true
      error.value = ''
      success.value = ''

      const result = await authStore.register(form.value)

      if (result.success) {
        success.value = 'Usuário registrado com sucesso! Redirecionando...'
        setTimeout(() => {
          router.push('/login')
        }, 2000)
      } else {
        error.value = result.message
      }

      loading.value = false
    }

    return {
      form,
      loading,
      error,
      success,
      handleRegister
    }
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

.auth-card {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
}

.auth-card h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #333;
}

.auth-link {
  text-align: center;
  margin-top: 1rem;
  color: #666;
}

.auth-link a {
  color: #667eea;
  text-decoration: none;
}

.auth-link a:hover {
  text-decoration: underline;
}
</style>
