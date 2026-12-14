import { reactive } from 'vue'
import { api } from './api'

// Who is logged in? The cookie is HttpOnly, so we ask the backend: GET /api/v1/auth/me.
export const auth = reactive({ user: null, loaded: false })

export async function loadUser() {
  try {
    auth.user = await api('/auth/me')
  } catch (e) {
    auth.user = null // 401 = not logged in
  }
  auth.loaded = true
  return auth.user
}

export async function login(email, password) {
  auth.user = await api('/auth/login', { method: 'POST', body: { email, password } })
  return auth.user
}

export async function logout() {
  try {
    await api('/auth/logout', { method: 'POST' })
  } finally {
    auth.user = null
  }
}
