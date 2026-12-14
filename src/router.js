import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from './auth'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import ChangePassword from './views/ChangePassword.vue'
import Devices from './views/Devices.vue'
import Admin from './views/Admin.vue'

const routes = [
  { path: '/', redirect: '/devices' },
  { path: '/login', component: Login, meta: { guestOnly: true } },
  { path: '/register', component: Register, meta: { guestOnly: true } },
  { path: '/devices', component: Devices, meta: { requiresAuth: true } },
  { path: '/change-password', component: ChangePassword, meta: { requiresAuth: true } },
  { path: '/admin', component: Admin, meta: { requiresAuth: true, adminOnly: true } },
  { path: '/:pathMatch(.*)*', redirect: '/devices' },
]

// createWebHistory + Nginx "try_files $uri /index.html" = routes survive a page refresh.
const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  if (!auth.loaded) await loadUser()
  if (to.meta.requiresAuth && !auth.user) return '/login'
  if (to.meta.guestOnly && auth.user) return '/devices'
  if (to.meta.adminOnly && auth.user && auth.user.role !== 'admin') return '/devices'
})

export default router
