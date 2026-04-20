<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const name = ref('')
const password = ref('')
const confirmPassword = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)
const age = ref('')
const gender = ref('')
const phone = ref('')

const handleRegister = async () => {
  error.value = ''
  success.value = ''
  if (!email.value || !password.value || !confirmPassword.value) {
    error.value = 'All fields are required'
    return
  }
  if (password.value !== confirmPassword.value) {
    error.value = 'Passwords do not match'
    return
  }
  if (password.value.length < 6) {
    error.value = 'Password must be at least 6 characters long'
    return
  }
  loading.value = true
  try {
    const response = await fetch('http://localhost:5000/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: email.value, name: name.value,
        age: parseInt(age.value) || 0, gender: gender.value,
        phone: phone.value, password: password.value
      })
    })
    const data = await response.json()
    if (response.ok) {
      success.value = 'Registration successful! Redirecting to login...'
      setTimeout(() => router.push('/login'), 2000)
    } else {
      error.value = data.message || 'Registration failed'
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
    <div class="container" style="max-width:480px">
      <div class="text-center mb-4">
        <a href="/" class="text-decoration-none">
          <span class="badge bg-primary fs-5 me-2">+</span>
          <span class="fs-4 fw-bold text-dark">Medico</span>
        </a>
      </div>

      <div class="card shadow-sm border-0">
        <div class="card-body p-4">
          <h3 class="text-center fw-bold mb-1">Create Account</h3>
          <p class="text-center text-muted mb-4">Join us to start managing your healthcare</p>

          <div v-if="error" class="alert alert-danger text-center">{{ error }}</div>
          <div v-if="success" class="alert alert-success text-center">{{ success }}</div>

          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label class="form-label fw-semibold">Email Address</label>
              <input type="email" v-model="email" class="form-control" placeholder="name@example.com" required />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Name</label>
              <input type="text" v-model="name" class="form-control" placeholder="John Doe" required />
            </div>
            <div class="row g-3 mb-3">
              <div class="col-4">
                <label class="form-label fw-semibold">Age</label>
                <input type="number" v-model="age" class="form-control" placeholder="Age" required />
              </div>
              <div class="col-4">
                <label class="form-label fw-semibold">Gender</label>
                <select v-model="gender" class="form-select">
                  <option value="">Select</option>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div class="col-4">
                <label class="form-label fw-semibold">Phone</label>
                <input type="text" v-model="phone" class="form-control" placeholder="Phone" />
              </div>
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Password</label>
              <input type="password" v-model="password" class="form-control" placeholder="Min. 6 characters" required />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Confirm Password</label>
              <input type="password" v-model="confirmPassword" class="form-control" placeholder="Re-enter password" required />
            </div>
            <button type="submit" class="btn btn-primary w-100 fw-semibold mt-2" :disabled="loading">
              <span v-if="loading">Creating account...</span>
              <span v-else>Register</span>
            </button>
          </form>

          <hr class="my-4" />
          <p class="text-center text-muted mb-0">
            Already have an account? <RouterLink to="/login" class="fw-semibold text-decoration-none">Sign In</RouterLink>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>