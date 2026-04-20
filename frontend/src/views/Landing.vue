<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()
const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')
</script>

<template>
  <div class="bg-light min-vh-100">
    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-light bg-white sticky-top shadow-sm">
      <div class="container">
        <a class="navbar-brand fw-bold fs-4" href="#">
          <span class="badge bg-primary me-2 fs-5">+</span>Medico
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navMenu">
          <ul class="navbar-nav mx-auto">
            <li class="nav-item"><a class="nav-link" href="#features">Features</a></li>
            <li class="nav-item"><a class="nav-link" href="#about">About</a></li>
            <li class="nav-item"><a class="nav-link" href="#contact">Contact</a></li>
          </ul>
          <div class="d-flex gap-2">
            <button class="btn btn-outline-primary" @click="goToLogin">Sign In</button>
            <button class="btn btn-primary" @click="goToRegister">Get Started</button>
          </div>
        </div>
      </div>
    </nav>

    <!-- Hero Section -->
    <section class="container py-5">
      <div class="row align-items-center min-vh-75">
        <div class="col-lg-6 text-center text-lg-start">
          <span class="badge bg-primary bg-opacity-10 text-primary border border-primary-subtle mb-3">Healthcare Reimagined</span>
          <h1 class="display-3 fw-bold text-dark mb-3">Modern Hospital<br>Management System</h1>
          <p class="lead text-secondary mb-4">Streamline your medical facility operations. Connect doctors, manage patients, and handle administrative tasks with our all-in-one platform.</p>
          <div class="d-flex gap-3 justify-content-center justify-content-lg-start">
            <button class="btn btn-primary btn-lg" @click="goToRegister">Join Now</button>
            <a href="#features" class="btn btn-outline-secondary btn-lg">Learn More</a>
          </div>
        </div>
        <div class="col-lg-6 d-none d-lg-flex justify-content-center align-items-center position-relative" style="min-height:400px">
          <div class="position-absolute bg-primary bg-opacity-10 rounded-circle" style="width:350px;height:350px;top:10%;right:5%"></div>
          <div class="card position-absolute shadow border-0" style="top:10%;left:5%;width:220px">
            <div class="card-body d-flex align-items-center gap-2">
              <span class="badge bg-danger fs-5 rounded-pill p-2">+</span>
              <div><h6 class="mb-0">Patient Care</h6><small class="text-muted">Seamless booking</small></div>
            </div>
          </div>
          <div class="card position-absolute shadow border-0" style="bottom:10%;right:10%;width:220px">
            <div class="card-body d-flex align-items-center gap-2">
              <span class="badge bg-success fs-5 rounded-pill p-2">+</span>
              <div><h6 class="mb-0">Expert Doctors</h6><small class="text-muted">Manage schedules</small></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="bg-white py-5">
      <div class="container">
        <div class="text-center mb-5">
          <h2 class="fw-bold">Everything you need to run your hospital</h2>
          <p class="text-muted">A comprehensive suite of tools designed for administrators, medical professionals, and patients.</p>
        </div>
        <div class="row g-4">
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="bg-primary bg-opacity-10 text-primary rounded-3 d-inline-flex align-items-center justify-content-center mb-3" style="width:60px;height:60px">
                  <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                </div>
                <h5 class="fw-bold">Admin Portal</h5>
                <p class="text-muted">Oversee total hospital operations, verify medical professionals, and manage the administrative workflow efficiently.</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="bg-success bg-opacity-10 text-success rounded-3 d-inline-flex align-items-center justify-content-center mb-3" style="width:60px;height:60px">
                  <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                </div>
                <h5 class="fw-bold">Doctor Dashboard</h5>
                <p class="text-muted">Manage your availability, view patient appointments, and provide accurate diagnosis and treatment plans.</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="bg-danger bg-opacity-10 text-danger rounded-3 d-inline-flex align-items-center justify-content-center mb-3" style="width:60px;height:60px">
                  <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
                </div>
                <h5 class="fw-bold">Patient Hub</h5>
                <p class="text-muted">Easily search for specialists, book appointments online, and access your personal medical history securely.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="bg-dark text-secondary py-5">
      <div class="container">
        <div class="row g-4 mb-4 pb-4 border-bottom border-secondary">
          <div class="col-lg-4">
            <h4 class="text-white fw-bold mb-2"><span class="badge bg-primary me-2">+</span>Medico</h4>
            <p>Next-generation healthcare management for modern medical institutions.</p>
          </div>
          <div class="col-lg-4">
            <h5 class="text-white mb-3">Platform</h5>
            <div class="d-flex flex-column gap-2"><a href="#" class="text-secondary text-decoration-none">Features</a><a href="#" class="text-secondary text-decoration-none">Pricing</a><a href="#" class="text-secondary text-decoration-none">Security</a></div>
          </div>
          <div class="col-lg-4">
            <h5 class="text-white mb-3">Company</h5>
            <div class="d-flex flex-column gap-2"><a href="#" class="text-secondary text-decoration-none">About Us</a><a href="#" class="text-secondary text-decoration-none">Careers</a><a href="#" class="text-secondary text-decoration-none">Contact</a></div>
          </div>
        </div>
        <p class="text-center mb-0 small">&copy; 2026 Medico Hospital Management System. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.min-vh-75 { min-height: 75vh; }
</style>