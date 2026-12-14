<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'

const router = useRouter()

async function doLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <header class="topbar">
    <div class="brand">NetWarden</div>
    <nav>
      <template v-if="auth.user">
        <RouterLink to="/devices">Devices</RouterLink>
        <RouterLink to="/change-password">Change password</RouterLink>
        <RouterLink v-if="auth.user.role === 'admin'" to="/admin">Admin</RouterLink>
        <span class="who">{{ auth.user.email }} <span class="badge">{{ auth.user.role }}</span></span>
        <button class="link" @click="doLogout">Log out</button>
      </template>
      <template v-else>
        <RouterLink to="/login">Log in</RouterLink>
        <RouterLink to="/register">Register</RouterLink>
      </template>
    </nav>
  </header>
  <main class="page">
    <RouterView />
  </main>
</template>
