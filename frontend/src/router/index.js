import { createRouter, createWebHistory } from 'vue-router'
import Landing from '../views/Landing.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import DoctorDashboard from '../views/DoctorDashboard.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import PatientDashboard from '../views/PatientDashboard.vue'
import AppointmentPage from '../views/AppointmentPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'landing',
      component: Landing,
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/register',
      name: 'register',
      component: Register,
    },
    {
      path: '/DoctorDashboard',
      name: 'DoctorDashboard',
      component: DoctorDashboard,
      meta: { requiresAuth: true, role: 'doctor' }
    },
    {
      path: '/AdminDashboard',
      name: 'AdminDashboard',
      component: AdminDashboard,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/PatientDashboard',
      name: 'PatientDashboard',
      component: PatientDashboard,
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/AppointmentPage',
      name: 'AppointmentPage',
      component: AppointmentPage,
      meta: { requiresAuth: true, role: 'patient' }
    },
  ],
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('auth_token')
  const roles = JSON.parse(localStorage.getItem('user_roles') || '[]')

  if (to.meta.requiresAuth) {
    if (!token) {
      next('/login')
      return
    }
    if (to.meta.role && !roles.includes(to.meta.role)) {
      // Redirect to appropriate dashboard
      if (roles.includes('admin')) next('/AdminDashboard')
      else if (roles.includes('doctor')) next('/DoctorDashboard')
      else if (roles.includes('patient')) next('/PatientDashboard')
      else next('/login')
      return
    }
  }
  next()
})

export default router