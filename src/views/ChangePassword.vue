<script setup>
import { ref } from 'vue'
import { api } from '../api'

const oldPassword = ref('')
const newPassword = ref('')
const message = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  message.value = ''
  busy.value = true
  try {
    await api('/auth/change-password', {
      method: 'POST',
      body: { old_password: oldPassword.value, new_password: newPassword.value },
    })
    message.value = 'Password changed.'
    oldPassword.value = ''
    newPassword.value = ''
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="card narrow">
    <h1>Change password</h1>
    <form @submit.prevent="submit">
      <label>Current password <input v-model="oldPassword" type="password" autocomplete="current-password" required /></label>
      <label>New password <input v-model="newPassword" type="password" autocomplete="new-password" required /></label>
      <p class="hint">At least 8 characters, with at least one letter and one digit.</p>
      <p v-if="message" class="success">{{ message }}</p>
      <p v-if="error" class="error">{{ error }}</p>
      <button :disabled="busy">{{ busy ? 'Saving...' : 'Change password' }}</button>
    </form>
  </section>
</template>
