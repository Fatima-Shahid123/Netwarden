<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const stats = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    stats.value = await api('/admin/stats')
  } catch (e) {
    error.value = e.message // 403 if a normal user somehow gets here
  }
})
</script>

<template>
  <section class="card narrow">
    <h1>Admin</h1>
    <p v-if="error" class="error">{{ error }}</p>
    <table v-else-if="stats">
      <tbody>
        <tr v-for="(value, key) in stats" :key="key">
          <th>{{ key }}</th>
          <td>{{ value }}</td>
        </tr>
      </tbody>
    </table>
    <p v-else class="muted">Loading...</p>
  </section>
</template>
