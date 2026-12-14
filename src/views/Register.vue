<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    await api('/auth/register', { method: 'POST', body: { email: email.value, password: password.value } })
    router.push({ path: '/login' })
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card narrow">
    <h1>Create an account</h1>
    <form @submit.prevent="submit">
      <label>Email <input v-model="email" type="email" autocomplete="username" required /></label>
      <label>Password <input v-model="password" type="password" autocomplete="new-password" required /></label>
      <p class="hint">At least 8 characters, with at least one letter and one digit.</p>
      <p v-if="error" class="error">{{ error }}</p>
      <button :disabled="busy">{{ busy ? 'Creating...' : 'Register' }}</button>
    </form>
    <p class="muted">Already registered? <RouterLink to="/login">Log in</RouterLink></p>
  </section>
</template>
