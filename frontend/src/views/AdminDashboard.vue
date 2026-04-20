<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const API_BASE = 'http://localhost:5000'

const currentTab = ref('home')
const showCreateModal = ref(false)
const showEditModal = ref(false)
const searchCategory = ref('doctors')
const searchQuery = ref('')

const filteredResults = computed(() => {
  const query = searchQuery.value.toLowerCase()
  if (searchCategory.value === 'doctors') {
    return doctorsList.value.filter(d =>
      d.name.toLowerCase().includes(query) || d.dept.toLowerCase().includes(query)
    )
  } else {
    return patientsList.value.filter(p =>
      p.name.toLowerCase().includes(query) || (p.email || '').toLowerCase().includes(query) || (p.phone || '').includes(query)
    )
  }
})

const getHeaders = () => {
  const token = localStorage.getItem('auth_token')
  return { 'Authentication-token': `${token}`, 'Content-Type': 'application/json' }
}

const fetchStats = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/admin/stats`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); stats.value = d.stats }
  } catch (e) { console.error(e) }
}

const fetchDoctors = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/doctors`, { headers: getHeaders() })
    if (r.ok) {
      const d = await r.json()
      doctorsList.value = d.doctors.map(doctor => ({
        id: doctor.id, name: doctor.name, dept: doctor.department,
        exp: `${doctor.experience} Yrs`, specialization: doctor.specialization,
        email: doctor.email, is_active: doctor.is_active
      }))
    }
  } catch (e) { console.error(e) }
}

const fetchPatients = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/patients`, { headers: getHeaders() })
    if (r.ok) {
      const d = await r.json()
      patientsList.value = d.patients.map(p => ({
        id: p.id, name: p.name, age: p.age, phone: p.phone || 'N/A', email: p.email, gender: p.gender || ''
      }))
    }
  } catch (e) { console.error(e) }
}

const fetchAppointments = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/admin/appointments`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); appointmentsList.value = d.appointments }
  } catch (e) { console.error(e) }
}

onMounted(() => { fetchStats(); fetchDoctors(); fetchPatients(); fetchAppointments() })

const newDoctor = ref({ name: '', department: '', specialization: '', experience: '', email: '', password: '' })

const handleCreateDoctor = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/doctors`, {
      method: 'POST', headers: getHeaders(),
      body: JSON.stringify({
        name: newDoctor.value.name, department_name: newDoctor.value.department,
        experience: parseInt(newDoctor.value.experience),
        specialization: newDoctor.value.specialization,
        email: newDoctor.value.email, password: newDoctor.value.password
      })
    })
    if (r.ok) { await fetchDoctors(); await fetchStats(); closeModal() }
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { alert('Network error') }
}

const editDoctor = ref({ id: null, name: '', department: '', specialization: '', experience: '' })

const openEditModal = (doctor) => {
  editDoctor.value = { id: doctor.id, name: doctor.name, department: doctor.dept, specialization: doctor.specialization, experience: doctor.exp.replace(' Yrs', '') }
  showEditModal.value = true
}

const handleEditDoctor = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/doctors/${editDoctor.value.id}/edit`, {
      method: 'PUT', headers: getHeaders(),
      body: JSON.stringify({
        name: editDoctor.value.name, department_name: editDoctor.value.department,
        specialization: editDoctor.value.specialization, experience: parseInt(editDoctor.value.experience)
      })
    })
    if (r.ok) { await fetchDoctors(); showEditModal.value = false }
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { alert('Network error') }
}

const closeModal = () => {
  showCreateModal.value = false
  newDoctor.value = { name: '', department: '', specialization: '', experience: '', email: '', password: '' }
}

const handleDelete = async (id, type) => {
  if (!confirm(`Delete this ${type.slice(0, -1)}?`)) return
  try {
    const endpoint = type === 'doctors' ? 'doctors' : 'patients'
    const r = await fetch(`${API_BASE}/api/${endpoint}?id=${id}`, { method: 'DELETE', headers: getHeaders() })
    if (r.ok) {
      if (type === 'doctors') doctorsList.value = doctorsList.value.filter(d => d.id !== id)
      else patientsList.value = patientsList.value.filter(p => p.id !== id)
      await fetchStats()
    } else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { alert('Network error') }
}

const handleBlacklist = async (doctorId) => {
  try {
    const r = await fetch(`${API_BASE}/api/doctors/${doctorId}/blacklist`, { method: 'PUT', headers: getHeaders() })
    if (r.ok) await fetchDoctors()
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { alert('Network error') }
}

const handleLogout = () => {
  fetch(`${API_BASE}/api/logout`, { method: 'POST', headers: getHeaders() }).catch(() => {})
  localStorage.removeItem('auth_token'); localStorage.removeItem('user_roles')
  router.push('/login')
}

const stats = ref({ totalPatients: 0, totalDoctors: 0, availableToday: 0, totalAppointments: 0 })
const doctorsList = ref([])
const patientsList = ref([])
const appointmentsList = ref([])
</script>

<template>
  <div class="d-flex min-vh-100 bg-light">
    <!-- Sidebar -->
    <aside class="bg-white border-end p-4 d-flex flex-column" style="width:260px">
      <div class="d-flex align-items-center gap-2 mb-4">
        <span class="badge bg-primary fs-5">+</span>
        <span class="fs-5 fw-bold">Medico</span>
      </div>
      <nav class="nav flex-column gap-1">
        <a href="#" class="nav-link rounded-3" :class="currentTab==='home'?'bg-primary bg-opacity-10 text-primary fw-semibold':'text-secondary'" @click.prevent="currentTab='home'">
          <i class="bi bi-house me-2"></i>Home
        </a>
        <a href="#" class="nav-link rounded-3" :class="currentTab==='search'?'bg-primary bg-opacity-10 text-primary fw-semibold':'text-secondary'" @click.prevent="currentTab='search'">
          <i class="bi bi-search me-2"></i>Search
        </a>
        <a href="#" class="nav-link rounded-3" :class="currentTab==='appointments'?'bg-primary bg-opacity-10 text-primary fw-semibold':'text-secondary'" @click.prevent="currentTab='appointments'">
          <i class="bi bi-calendar me-2"></i>Appointments
        </a>
        <a href="#" class="nav-link rounded-3 text-danger mt-auto" @click.prevent="handleLogout">
          <i class="bi bi-box-arrow-right me-2"></i>Logout
        </a>
      </nav>
    </aside>

    <!-- Main -->
    <main class="flex-grow-1 p-4 overflow-auto">
      <!-- Home -->
      <div v-if="currentTab==='home'">
        <h1 class="fw-bold mb-4">Hello Admin!</h1>
        <div class="row g-4 mb-4">
          <div class="col-md-4">
            <div class="card border-0 shadow-sm text-center p-4">
              <h6 class="text-muted">Total Patients</h6>
              <h2 class="fw-bold">{{ stats.totalPatients }}</h2>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card border-0 shadow-sm text-center p-4">
              <h6 class="text-muted">Total Doctors</h6>
              <h2 class="fw-bold">{{ stats.totalDoctors }}</h2>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card border-0 shadow-sm text-center p-4">
              <h6 class="text-muted">Appointments</h6>
              <h2 class="fw-bold">{{ stats.totalAppointments }}</h2>
            </div>
          </div>
        </div>
        <div class="row g-4">
          <div class="col-md-6">
            <div class="card border-0 shadow-sm p-5 text-center" style="cursor:pointer" @click="showCreateModal=true">
              <div class="bg-primary bg-opacity-10 text-primary rounded-3 d-inline-flex align-items-center justify-content-center mx-auto mb-3" style="width:64px;height:64px">
                <i class="bi bi-plus-lg fs-3"></i>
              </div>
              <h4 class="fw-bold">Create Doctor</h4>
            </div>
          </div>
          <div class="col-md-6">
            <div class="card border-0 shadow-sm p-5 text-center" style="cursor:pointer" @click="currentTab='appointments'">
              <div class="bg-success bg-opacity-10 text-success rounded-3 d-inline-flex align-items-center justify-content-center mx-auto mb-3" style="width:64px;height:64px">
                <i class="bi bi-calendar-check fs-3"></i>
              </div>
              <h4 class="fw-bold">View Appointments</h4>
            </div>
          </div>
        </div>
      </div>

      <!-- Search -->
      <div v-if="currentTab==='search'" class="card border-0 shadow-sm p-4">
        <h2 class="fw-bold text-center mb-3">Search Directory</h2>
        <div class="input-group input-group-lg mb-3 mx-auto" style="max-width:600px">
          <span class="input-group-text bg-white border-end-0"><i class="bi bi-search"></i></span>
          <input type="text" v-model="searchQuery" class="form-control border-start-0" placeholder="Search by name, specialization, email..." />
        </div>
        <div class="d-flex justify-content-center gap-2 mb-4">
          <button class="btn" :class="searchCategory==='doctors'?'btn-primary':'btn-outline-primary'" @click="searchCategory='doctors'">Doctors</button>
          <button class="btn" :class="searchCategory==='patients'?'btn-primary':'btn-outline-primary'" @click="searchCategory='patients'">Patients</button>
        </div>

        <template v-if="searchCategory==='doctors'">
          <div v-for="doc in filteredResults" :key="doc.id" class="d-flex justify-content-between align-items-center p-3 mb-2 bg-white border rounded-3">
            <div class="d-flex align-items-center gap-3">
              <div class="bg-primary text-white rounded-3 d-flex align-items-center justify-content-center fw-bold" style="width:48px;height:48px">{{ doc.name.charAt(0) }}</div>
              <div>
                <h6 class="mb-0 fw-bold">{{ doc.name }}</h6>
                <small class="text-muted">{{ doc.dept }} &bull; {{ doc.exp }} &bull; {{ doc.specialization }}</small>
                <span v-if="!doc.is_active" class="badge bg-danger ms-2">Blacklisted</span>
              </div>
            </div>
            <div class="d-flex gap-1">
              <button class="btn btn-sm btn-outline-primary" @click="openEditModal(doc)"><i class="bi bi-pencil"></i></button>
              <button class="btn btn-sm btn-outline-warning" @click="handleBlacklist(doc.id)">{{ doc.is_active?'Block':'Unblock' }}</button>
              <button class="btn btn-sm btn-outline-danger" @click="handleDelete(doc.id,'doctors')"><i class="bi bi-trash"></i></button>
            </div>
          </div>
        </template>

        <template v-if="searchCategory==='patients'">
          <div v-for="pat in filteredResults" :key="pat.id" class="d-flex justify-content-between align-items-center p-3 mb-2 bg-white border rounded-3">
            <div class="d-flex align-items-center gap-3">
              <div class="bg-success text-white rounded-3 d-flex align-items-center justify-content-center fw-bold" style="width:48px;height:48px">{{ pat.name.charAt(0) }}</div>
              <div>
                <h6 class="mb-0 fw-bold">{{ pat.name }}</h6>
                <small class="text-muted">Age: {{ pat.age }} &bull; Ph: {{ pat.phone }}</small>
              </div>
            </div>
            <button class="btn btn-sm btn-outline-danger" @click="handleDelete(pat.id,'patients')"><i class="bi bi-trash"></i></button>
          </div>
        </template>

        <div v-if="filteredResults.length===0" class="text-center text-muted py-5">No {{ searchCategory }} found matching "{{ searchQuery }}"</div>
      </div>

      <!-- Appointments -->
      <div v-if="currentTab==='appointments'">
        <h2 class="fw-bold mb-4">All Appointments</h2>
        <div v-if="appointmentsList.length===0" class="text-center text-muted py-5">No appointments found</div>
        <div v-else class="card border-0 shadow-sm overflow-hidden">
          <table class="table table-hover mb-0">
            <thead class="table-light">
              <tr><th>Patient</th><th>Doctor</th><th>Date</th><th>Time</th><th>Status</th></tr>
            </thead>
            <tbody>
              <tr v-for="apt in appointmentsList" :key="apt.id">
                <td>{{ apt.patient_name }}</td>
                <td>{{ apt.doctor_name }} <small class="text-muted">({{ apt.doctor_specialization }})</small></td>
                <td>{{ apt.appointment_date }}</td>
                <td>{{ apt.appointment_time }}</td>
                <td><span class="badge" :class="apt.status==='scheduled'?'bg-primary':apt.status==='completed'?'bg-success':'bg-secondary'">{{ apt.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </main>

    <!-- Create Doctor Modal -->
    <div v-if="showCreateModal" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">Create Doctor</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <form @submit.prevent="handleCreateDoctor">
            <div class="modal-body">
              <div class="mb-3"><label class="form-label fw-semibold">Name</label><input type="text" v-model="newDoctor.name" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Department</label><input type="text" v-model="newDoctor.department" class="form-control" placeholder="e.g. Cardiology" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Specialization</label><input type="text" v-model="newDoctor.specialization" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Experience</label><input type="text" v-model="newDoctor.experience" class="form-control" placeholder="e.g. 5" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Email</label><input type="email" v-model="newDoctor.email" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Password</label><input type="password" v-model="newDoctor.password" class="form-control" required /></div>
            </div>
            <div class="modal-footer border-0">
              <button type="submit" class="btn btn-primary w-100 fw-semibold">Create Doctor</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Edit Doctor Modal -->
    <div v-if="showEditModal" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">Edit Doctor</h5>
            <button type="button" class="btn-close" @click="showEditModal=false"></button>
          </div>
          <form @submit.prevent="handleEditDoctor">
            <div class="modal-body">
              <div class="mb-3"><label class="form-label fw-semibold">Name</label><input type="text" v-model="editDoctor.name" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Department</label><input type="text" v-model="editDoctor.department" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Specialization</label><input type="text" v-model="editDoctor.specialization" class="form-control" required /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Experience</label><input type="text" v-model="editDoctor.experience" class="form-control" required /></div>
            </div>
            <div class="modal-footer border-0">
              <button type="submit" class="btn btn-primary w-100 fw-semibold">Update Doctor</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>