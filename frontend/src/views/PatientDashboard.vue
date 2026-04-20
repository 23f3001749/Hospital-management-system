<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const API_BASE = 'http://localhost:5000'

const patientDetails = ref({ name: '', email: '', age: '', gender: '', phone: '', medical_history: '' })
const upcomingAppointments = ref([])
const pastAppointments = ref([])
const departments = ref([])
const showTreatmentDetails = ref(false)
const selectedTreatment = ref(null)
const showProfileEdit = ref(false)
const editProfile = ref({ name: '', age: '', gender: '', phone: '', medical_history: '' })
const currentTab = ref('home')
const exportStatus = ref('')
const exportTaskId = ref('')

const getHeaders = () => {
  const token = localStorage.getItem('auth_token')
  return { 'Authentication-token': `${token}`, 'Content-Type': 'application/json' }
}

const getPatientDetails = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/patient/dashboard`, { headers: getHeaders() })
    if (!r.ok) return
    const d = await r.json()
    patientDetails.value = d.patient_details
    upcomingAppointments.value = d.upcoming_appointments || []
    pastAppointments.value = d.past_appointments || []
    editProfile.value = { name: d.patient_details.name||'', age: d.patient_details.age||'', gender: d.patient_details.gender||'', phone: d.patient_details.phone||'', medical_history: d.patient_details.medical_history||'' }
  } catch (e) { console.error(e) }
}

const fetchDepartments = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/departments`, { headers: getHeaders() })
    if (r.ok) { const d = await r.json(); departments.value = d.departments }
  } catch (e) { console.error(e) }
}

const goToBookAppointment = () => router.push('/AppointmentPage')

const viewTreatment = (treatment, doctorName) => {
  selectedTreatment.value = { ...treatment, doctorName }
  showTreatmentDetails.value = true
}

const cancelAppointment = async (id) => {
  if (!confirm('Cancel this appointment?')) return
  try {
    const r = await fetch(`${API_BASE}/api/appointments/${id}/cancel`, { method: 'PUT', headers: getHeaders() })
    if (r.ok) await getPatientDetails()
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { console.error(e) }
}

const openProfileEdit = () => { showProfileEdit.value = true }

const saveProfile = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/patient/profile`, { method: 'PUT', headers: getHeaders(), body: JSON.stringify(editProfile.value) })
    if (r.ok) { await getPatientDetails(); showProfileEdit.value = false }
    else { const d = await r.json(); alert(d.message || 'Failed') }
  } catch (e) { console.error(e) }
}

const handleLogout = () => {
  fetch(`${API_BASE}/api/logout`, { method: 'POST', headers: getHeaders() }).catch(() => {})
  localStorage.removeItem('auth_token'); localStorage.removeItem('user_roles')
  router.push('/login')
}

// CSV Export
const triggerExport = async () => {
  exportStatus.value = 'exporting'
  try {
    const r = await fetch(`${API_BASE}/api/patient/export-csv`, { method: 'POST', headers: getHeaders() })
    if (r.ok) {
      const d = await r.json()
      exportTaskId.value = d.task_id
      exportStatus.value = 'processing'
      // Poll for completion
      const poll = setInterval(async () => {
        try {
          const sr = await fetch(`${API_BASE}/api/task-status/${exportTaskId.value}`, { headers: getHeaders() })
          const sd = await sr.json()
          if (sd.status === 'completed') { exportStatus.value = 'completed'; clearInterval(poll) }
        } catch (e) { clearInterval(poll); exportStatus.value = 'error' }
      }, 2000)
    } else { exportStatus.value = 'error' }
  } catch (e) { exportStatus.value = 'error' }
}

onMounted(() => { getPatientDetails(); fetchDepartments() })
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
          <i class="bi bi-house me-2"></i>Dashboard
        </a>
        <a href="#" class="nav-link rounded-3" :class="currentTab==='departments'?'bg-primary bg-opacity-10 text-primary fw-semibold':'text-secondary'" @click.prevent="currentTab='departments'">
          <i class="bi bi-people me-2"></i>Departments
        </a>
        <a href="#" class="nav-link rounded-3 text-secondary" @click.prevent="openProfileEdit">
          <i class="bi bi-person me-2"></i>Edit Profile
        </a>
        <a href="#" class="nav-link rounded-3 text-danger mt-auto" @click.prevent="handleLogout">
          <i class="bi bi-box-arrow-right me-2"></i>Logout
        </a>
      </nav>
    </aside>

    <!-- Main -->
    <main class="flex-grow-1 p-4 overflow-auto d-flex flex-column gap-4">
      <!-- Header -->
      <div class="card border-0 shadow-sm">
        <div class="card-body d-flex justify-content-between align-items-center">
          <div>
            <h2 class="fw-bold mb-1">Hello {{ patientDetails.name }}</h2>
            <p class="text-muted mb-0">Manage your healthcare</p>
          </div>
          <div class="d-flex align-items-center gap-2">
            <span class="badge bg-primary fs-6">+</span>
            <span class="fs-5 fw-bold">Medico</span>
          </div>
        </div>
      </div>

      <!-- Home Tab -->
      <div v-if="currentTab==='home'">
        <div class="row g-4 mb-4">
          <!-- Book Appointment -->
          <div class="col-md-6">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body text-center p-4">
                <div class="bg-primary bg-opacity-10 text-primary rounded-3 d-inline-flex align-items-center justify-content-center mb-3" style="width:60px;height:60px">
                  <i class="bi bi-calendar-plus fs-3"></i>
                </div>
                <h5 class="fw-bold">Book Appointment</h5>
                <p class="text-muted">Schedule a new appointment with your preferred doctor</p>
                <button class="btn btn-primary" @click="goToBookAppointment">Go to Booking Portal</button>
              </div>
            </div>
          </div>

          <!-- Upcoming -->
          <div class="col-md-6">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body">
                <h5 class="fw-bold mb-3">Upcoming Appointments</h5>
                <div v-if="upcomingAppointments.length===0" class="text-center text-muted py-4">No upcoming appointments</div>
                <div v-for="apt in upcomingAppointments" :key="apt.id" class="d-flex justify-content-between align-items-start p-3 mb-2 border rounded-3">
                  <div>
                    <strong>Dr. {{ apt.doctor_name }}</strong>
                    <p class="text-muted mb-1 small">{{ apt.doctor_specialization }}</p>
                    <small class="text-muted">{{ apt.date }} &bull; {{ apt.time }}</small>
                    <div><span class="badge bg-primary">{{ apt.status }}</span></div>
                  </div>
                  <button class="btn btn-sm btn-outline-danger" @click="cancelAppointment(apt.id)">Cancel</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Medical Records + Export -->
        <div class="card border-0 shadow-sm">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h5 class="fw-bold mb-0">Medical Records</h5>
              <button class="btn btn-outline-primary btn-sm" @click="triggerExport" :disabled="exportStatus==='exporting'||exportStatus==='processing'">
                <i class="bi bi-download me-1"></i>
                <span v-if="exportStatus==='exporting'||exportStatus==='processing'">Processing...</span>
                <span v-else-if="exportStatus==='completed'">Export Complete!</span>
                <span v-else>Export CSV</span>
              </button>
            </div>
            <div v-if="exportStatus==='completed'" class="alert alert-success py-2 small">CSV export completed! Check the server exports folder.</div>
            <div v-if="pastAppointments.length===0" class="text-center text-muted py-3">No past records yet</div>
            <div v-for="apt in pastAppointments" :key="apt.id" class="p-3 mb-2 border rounded-3">
              <div class="d-flex justify-content-between align-items-start">
                <div>
                  <strong>Dr. {{ apt.doctor_name }}</strong>
                  <p class="text-muted mb-1 small">{{ apt.date }} &bull; {{ apt.time }}</p>
                  <span class="badge" :class="apt.status==='completed'?'bg-success':'bg-secondary'">{{ apt.status }}</span>
                </div>
              </div>
              <div v-if="apt.treatments && apt.treatments.length > 0" class="mt-2">
                <p v-for="t in apt.treatments" :key="t.id" class="small mb-1">
                  <strong>Diagnosis:</strong> {{ t.diagnosis || t.subject }}
                  <button class="btn btn-link btn-sm p-0 ms-2" @click="viewTreatment(t, apt.doctor_name)">View Details</button>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Departments Tab -->
      <div v-if="currentTab==='departments'">
        <h3 class="fw-bold mb-4">Available Departments</h3>
        <div class="row g-4">
          <div v-for="dept in departments" :key="dept.id" class="col-md-4">
            <div class="card border-0 shadow-sm h-100" style="cursor:pointer" @click="goToBookAppointment">
              <div class="card-body">
                <h5 class="fw-bold">{{ dept.name }}</h5>
                <p class="text-muted">{{ dept.description }}</p>
                <span class="badge bg-primary bg-opacity-10 text-primary">{{ dept.doctor_count || 0 }} Doctors</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Treatment Details Modal -->
      <div v-if="showTreatmentDetails" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)" @click.self="showTreatmentDetails=false">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content border-0 shadow" v-if="selectedTreatment">
            <div class="modal-header border-0">
              <h5 class="fw-bold">Treatment Details</h5>
              <button type="button" class="btn-close" @click="showTreatmentDetails=false"></button>
            </div>
            <div class="modal-body">
              <table class="table table-borderless mb-0">
                <tr><td class="fw-semibold">Doctor:</td><td>{{ selectedTreatment.doctorName || 'N/A' }}</td></tr>
                <tr><td class="fw-semibold">Diagnosis:</td><td>{{ selectedTreatment.diagnosis || selectedTreatment.subject }}</td></tr>
                <tr><td class="fw-semibold">Prescription:</td><td>{{ selectedTreatment.prescription || 'N/A' }}</td></tr>
                <tr><td class="fw-semibold">Notes:</td><td>{{ selectedTreatment.notes || selectedTreatment.description }}</td></tr>
                <tr><td class="fw-semibold">Date:</td><td>{{ selectedTreatment.date || 'N/A' }}</td></tr>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- Profile Edit Modal -->
      <div v-if="showProfileEdit" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)" @click.self="showProfileEdit=false">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content border-0 shadow">
            <div class="modal-header border-0">
              <h5 class="fw-bold">Edit Profile</h5>
              <button type="button" class="btn-close" @click="showProfileEdit=false"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3"><label class="form-label fw-semibold">Name</label><input v-model="editProfile.name" type="text" class="form-control" /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Age</label><input v-model="editProfile.age" type="number" class="form-control" /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Gender</label>
                <select v-model="editProfile.gender" class="form-select">
                  <option value="">Select</option><option value="Male">Male</option><option value="Female">Female</option><option value="Other">Other</option>
                </select>
              </div>
              <div class="mb-3"><label class="form-label fw-semibold">Phone</label><input v-model="editProfile.phone" type="text" class="form-control" /></div>
              <div class="mb-3"><label class="form-label fw-semibold">Medical History</label><textarea v-model="editProfile.medical_history" class="form-control" rows="3"></textarea></div>
            </div>
            <div class="modal-footer border-0">
              <button class="btn btn-primary w-100" @click="saveProfile">Save Changes</button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
</style>