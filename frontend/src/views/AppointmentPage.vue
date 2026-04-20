<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const API_BASE = 'http://localhost:5000'

const departments = ref([])
const doctors = ref([])
const timeSlots = ref([])
const selectedDepartment = ref('')
const selectedDoctor = ref('')
const selectedDate = ref('')
const selectedTime = ref('')

const getHeaders = () => {
  const token = localStorage.getItem('auth_token')
  return { 'Authentication-token': `${token}`, 'Content-Type': 'application/json' }
}

const fetchDepartments = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/departments`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); departments.value = d.departments }
  } catch (e) { console.error(e) }
}

const fetchDoctors = async () => {
  if (!selectedDepartment.value) return
  try {
    const r = await fetch(`${API_BASE}/api/available-doctors?department=${selectedDepartment.value}`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); doctors.value = d.doctors }
  } catch (e) { console.error(e) }
}

const fetchTimeSlots = async () => {
  if (!selectedDoctor.value || !selectedDate.value) { timeSlots.value = []; selectedTime.value = ''; return }
  try {
    const r = await fetch(`${API_BASE}/api/time-slots?doctor_id=${selectedDoctor.value}&appointment_date=${selectedDate.value}`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); timeSlots.value = d.time_slots; if (!timeSlots.value.includes(selectedTime.value)) selectedTime.value = '' }
  } catch (e) { console.error(e) }
}

const bookAppointment = async () => {
  if (!selectedDoctor.value || !selectedDate.value || !selectedTime.value) { alert('Fill all fields'); return }
  try {
    const r = await fetch(`${API_BASE}/api/appointments`, {
      method: 'POST', headers: getHeaders(),
      body: JSON.stringify({ doctor_id: selectedDoctor.value, appointment_date: selectedDate.value, appointment_time: selectedTime.value })
    })
    if (r.ok) { alert('Appointment booked!'); router.push('/PatientDashboard') }
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { alert('Network error') }
}

const goBack = () => router.push('/PatientDashboard')

onMounted(() => fetchDepartments())

watch(selectedDepartment, (v) => {
  selectedDoctor.value = ''; selectedTime.value = ''; timeSlots.value = []
  if (v) fetchDoctors(); else doctors.value = []
})

watch([selectedDoctor, selectedDate], () => fetchTimeSlots())
</script>

<template>
  <div class="min-vh-100" style="background:linear-gradient(135deg,#f1f5f9 0%,#e0e7ff 100%)">
    <!-- Header -->
    <nav class="navbar bg-white shadow-sm border-bottom">
      <div class="container d-flex justify-content-between align-items-center">
        <button class="btn btn-link text-decoration-none text-muted" @click="goBack">
          <i class="bi bi-arrow-left fs-4"></i>
        </button>
        <h4 class="fw-bold mb-0">Book Appointment</h4>
        <div style="width:40px"></div>
      </div>
    </nav>

    <!-- Main -->
    <div class="container py-4">
      <div class="row g-4" style="max-width:900px;margin:0 auto">
        <!-- Form Card -->
        <div class="col-md-6">
          <div class="card border-0 shadow-sm">
            <div class="card-body p-4">
              <h4 class="fw-bold mb-4">Schedule Your Appointment</h4>

              <div class="mb-3">
                <label class="form-label fw-semibold">Department</label>
                <select v-model="selectedDepartment" class="form-select">
                  <option value="">Select Department</option>
                  <option v-for="dept in departments" :key="dept.id" :value="dept.name">{{ dept.name }}</option>
                </select>
              </div>

              <div class="mb-3">
                <label class="form-label fw-semibold">Doctor</label>
                <select v-model="selectedDoctor" class="form-select" :disabled="!selectedDepartment">
                  <option value="">Select Doctor</option>
                  <option v-for="doc in doctors" :key="doc.id" :value="doc.id">{{ doc.name }} - {{ doc.specialization }}</option>
                </select>
              </div>

              <!-- Doctor availability info -->
              <div v-if="selectedDoctor && doctors.length" class="alert alert-info small mb-3 py-2">
                <strong>Available slots:</strong>
                <span v-for="(doc, idx) in doctors.filter(d => d.id == selectedDoctor)" :key="idx">
                  <span v-for="(avail, i) in doc.availability" :key="avail.date + avail.slot">
                    {{ avail.date }} ({{ avail.slot }}){{ i < doc.availability.length - 1 ? ', ' : '' }}
                  </span>
                  <span v-if="!doc.availability || doc.availability.length === 0">No availability set</span>
                </span>
              </div>

              <div class="row g-3 mb-3">
                <div class="col-6">
                  <label class="form-label fw-semibold">Date</label>
                  <input type="date" v-model="selectedDate" class="form-control" />
                </div>
                <div class="col-6">
                  <label class="form-label fw-semibold">Time</label>
                  <select v-model="selectedTime" class="form-select" :disabled="!selectedDate || !selectedDoctor">
                    <option value="">Select Time</option>
                    <option v-for="slot in timeSlots" :key="slot" :value="slot">{{ slot }}</option>
                  </select>
                </div>
              </div>

              <button class="btn btn-primary w-100 fw-semibold mt-2" @click="bookAppointment">Confirm Booking</button>
            </div>
          </div>
        </div>

        <!-- Summary Card -->
        <div class="col-md-6">
          <div v-if="selectedDepartment || selectedDoctor || selectedDate || selectedTime" class="card border-0 shadow-sm" style="background:linear-gradient(135deg,#f0f9ff,#f3e8ff)">
            <div class="card-body p-4">
              <h5 class="fw-bold mb-4">Appointment Summary</h5>
              <div class="list-group list-group-flush">
                <div class="list-group-item bg-transparent border-bottom">
                  <div class="d-flex justify-content-between">
                    <span class="fw-semibold">Department:</span>
                    <span class="text-muted">{{ selectedDepartment || 'Not selected' }}</span>
                  </div>
                </div>
                <div class="list-group-item bg-transparent border-bottom">
                  <div class="d-flex justify-content-between">
                    <span class="fw-semibold">Doctor:</span>
                    <span class="text-muted">{{ doctors.find(d => d.id == selectedDoctor)?.name || 'Not selected' }}</span>
                  </div>
                </div>
                <div class="list-group-item bg-transparent border-bottom">
                  <div class="d-flex justify-content-between">
                    <span class="fw-semibold">Date:</span>
                    <span class="text-muted">{{ selectedDate || 'Not selected' }}</span>
                  </div>
                </div>
                <div class="list-group-item bg-transparent">
                  <div class="d-flex justify-content-between">
                    <span class="fw-semibold">Time:</span>
                    <span class="text-muted">{{ selectedTime || 'Not selected' }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>