<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'
import { auth } from '../auth'

const devices = ref([])
const loading = ref(true)
const listError = ref('')

const form = ref({ name: '', ip_address: '', mac_address: '', device_type: '' })
const formError = ref('')
const formMessage = ref('')
const busy = ref(false)

async function load() {
  listError.value = ''
  try {
    devices.value = await api('/devices')
  } catch (e) {
    listError.value = e.message
  } finally {
    loading.value = false
  }
}

async function addDevice() {
  formError.value = ''
  formMessage.value = ''
  busy.value = true
  try {
    const body = {
      name: form.value.name,
      ip_address: form.value.ip_address,
      mac_address: form.value.mac_address,
      device_type: form.value.device_type || null,
    }
    await api('/devices', { method: 'POST', body })
    formMessage.value = 'Device saved.'
    form.value = { name: '', ip_address: '', mac_address: '', device_type: '' }
    await load()
  } catch (e) {
    formError.value = e.message
  } finally {
    busy.value = false
  }
}

async function remove(device) {
  if (!confirm(`Delete "${device.name}"?`)) return
  try {
    await api(`/devices/${device.id}`, { method: 'DELETE' })
    await load()
  } catch (e) {
    listError.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <h1>Register a device</h1>
    <form class="grid" @submit.prevent="addDevice">
      <label>Name <input v-model="form.name" required maxlength="100" placeholder="Fatima's phone" /></label>
      <label>IP address <input v-model="form.ip_address" required placeholder="192.168.1.50" /></label>
      <label>MAC address <input v-model="form.mac_address" required placeholder="AA:BB:CC:DD:EE:FF" /></label>
      <label>
        Type
        <select v-model="form.device_type">
          <option value="">(none)</option>
          <option>phone</option>
          <option>laptop</option>
          <option>tablet</option>
          <option>tv</option>
          <option>console</option>
          <option>iot</option>
          <option>other</option>
        </select>
      </label>
      <div class="full">
        <button :disabled="busy">{{ busy ? 'Saving...' : 'Save device' }}</button>
        <span v-if="formMessage" class="success inline">{{ formMessage }}</span>
        <span v-if="formError" class="error inline">{{ formError }}</span>
      </div>
    </form>
  </section>

  <section class="card">
    <h1>{{ auth.user && auth.user.role === 'admin' ? 'All devices' : 'My devices' }}</h1>
    <p v-if="loading" class="muted">Loading...</p>
    <p v-else-if="listError" class="error">{{ listError }}</p>
    <p v-else-if="!devices.length" class="muted">No devices yet.</p>
    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>IP</th>
            <th>MAC</th>
            <th>Type</th>
            <th v-if="auth.user && auth.user.role === 'admin'">Owner</th>
            <th>Added</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in devices" :key="d.id">
            <td>{{ d.id }}</td>
            <td>{{ d.name }}</td>
            <td>{{ d.ip_address }}</td>
            <td class="mono">{{ d.mac_address }}</td>
            <td>{{ d.device_type || '-' }}</td>
            <td v-if="auth.user && auth.user.role === 'admin'">{{ d.owner_id }}</td>
            <td>{{ new Date(d.created_at).toLocaleString() }}</td>
            <td><button class="danger small" @click="remove(d)">Delete</button></td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
