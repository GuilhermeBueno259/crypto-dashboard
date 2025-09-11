import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token'))
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const isAuthenticated = ref(!!token.value)

  const login = async (username, password) => {
    try {
      const response = await api.post('/auth/login', {
        username,
        password
      })

      token.value = response.data.access_token
      user.value = { username }
      isAuthenticated.value = true

      localStorage.setItem('token', token.value)
      localStorage.setItem('user', JSON.stringify(user.value))

      // Definir header Authorization para futuras requisições
      api.defaults.headers.common.Authorization = `Bearer ${token.value}`

      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || 'Erro ao fazer login'
      }
    }
  }

  const register = async (userData) => {
    try {
      await api.post('/auth/register', userData)

      return { success: true }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || 'Erro ao registrar usuário'
      }
    }
  }

  const logout = async () => {
    try {
      await api.post('/auth/logout')
    } catch (error) {
      console.error('Erro ao fazer logout:', error)
    } finally {
      token.value = null
      user.value = null
      isAuthenticated.value = false
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      delete api.defaults.headers.common.Authorization
    }
  }

  const initAuth = () => {
    if (token.value) {
      api.defaults.headers.common.Authorization = `Bearer ${token.value}`
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    register,
    logout,
    initAuth
  }
})
