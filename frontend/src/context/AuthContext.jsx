import { useState } from 'react'
import api from '../api/client.js'
import { AuthContext } from './authContextValue.js'

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem('access_token'))

  async function login(email, password) {
    const form = new URLSearchParams({ username: email, password })
    const { data } = await api.post('/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })

    sessionStorage.setItem('access_token', data.access_token)
    setToken(data.access_token)
  }

  async function logout() {
    let requestError

    try {
      await api.post('/auth/logout')
    } catch (error) {
      requestError = error
    } finally {
      sessionStorage.removeItem('access_token')
      setToken(null)
    }

    if (requestError) {
      throw requestError
    }
  }

  return (
    <AuthContext.Provider value={{ token, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
