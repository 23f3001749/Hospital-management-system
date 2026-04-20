<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const handleLogin = async () => {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Email and password are required'
    return
  }
  loading.value = true
  try {
    const response = await fetch('http://localhost:5000/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email.value, password: password.value })
    })
    const data = await response.json()
    if (response.ok) {
      localStorage.setItem('auth_token', data.auth_token)
      localStorage.setItem('user_roles', JSON.stringify(data.user_details.roles))
      if (data.user_details.roles.includes('admin')) router.push('/AdminDashboard')
      else if (data.user_details.roles.includes('doctor')) router.push('/DoctorDashboard')
      else router.push('/PatientDashboard')
    } else {
      error.value = data.message || 'Login failed'
    }
  } catch (err) {
    error.value = 'Network error. Please try again later.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center bg-light">
    <div class="container" style="max-width:440px">
      <div class="text-center mb-4">
        <a href="/" class="text-decoration-none">
          <span class="badge bg-primary fs-5 me-2">+</span>
          <span class="fs-4 fw-bold text-dark">Medico</span>
        </a>
      </div>

      <div class="card shadow-sm border-0">
        <div class="card-body p-4">
          <h3 class="text-center fw-bold mb-1">Welcome Back</h3>
          <p class="text-center text-muted mb-4">Enter your credentials to access your account</p>

          <div v-if="error" class="alert alert-danger text-center">{{ error }}</div>

          <form @submit.prevent="handleLogin">
            <div class="mb-3">
              <label for="email" class="form-label fw-semibold">Email Address</label>
              <input type="email" id="email" v-model="email" class="form-control" placeholder="name@example.com" required />
            </div>
            <div class="mb-3">
              <label for="password" class="form-label fw-semibold">Password</label>
              <input type="password" id="password" v-model="password" class="form-control" placeholder="--------" required />
            </div>
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div class="form-check">
                <input type="checkbox" class="form-check-input" id="remember" />
                <label class="form-check-label" for="remember">Remember me</label>
              </div>
              <a href="#" class="text-decoration-none fw-semibold" style="font-size:0.9rem">Forgot password?</a>
            </div>
            <button type="submit" class="btn btn-primary w-100 fw-semibold" :disabled="loading">
              <span v-if="loading">Signing in...</span>
              <span v-else>Sign In</span>
            </button>
          </form>

          <hr class="my-4" />
          <p class="text-center text-muted mb-0">
            Don't have an account? <RouterLink to="/register" class="fw-semibold text-decoration-none">Get Started</RouterLink>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>