<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const API_BASE = 'http://localhost:5000'

const doctor = ref({ name: '', specialization: '', experience: 0, department: '' })
const todayAppointments = ref([])
const upcomingAppointments = ref([])
const pastAppointments = ref([])
const availability = ref([])
const availabilityDate = ref('')
const availabilitySlot = ref('morning')
const today = new Date().toISOString().split('T')[0]
const showNoteModal = ref(false)
const selectedAppointment = ref(null)
const noteData = ref({ appointmentId: null, subject: '', description: '' })

const getHeaders = () => {
  const token = localStorage.getItem('auth_token')
  return { 'Authentication-token': `${token}`, 'Content-Type': 'application/json' }
}

const fetchDashboard = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/doctor/dashboard`, { headers: getHeaders() })
    if (!r.ok) { if (r.status===401||r.status===403) { localStorage.removeItem('auth_token'); router.push('/login') } return }
    const d = await r.json()
    doctor.value = d.doctor
    todayAppointments.value = d.today_appointments || []
    pastAppointments.value = d.past_appointments || []
    upcomingAppointments.value = d.upcoming_appointments || []
    availability.value = d.availability || []
  } catch (e) { console.error(e) }
}

const addAvailability = async () => {
  if (!availabilityDate.value || !availabilitySlot.value) { alert('Please select date and slot'); return }
  try {
    const r = await fetch(`${API_BASE}/api/doctor/availability`, {
      method: 'POST', headers: getHeaders(),
      body: JSON.stringify({ date: availabilityDate.value, slot: availabilitySlot.value })
    })
    if (!r.ok) { const d = await r.json(); alert(d.message || 'Failed'); return }
    availabilityDate.value = ''; availabilitySlot.value = 'morning'
    await fetchDashboard()
  } catch (e) { alert('Network error') }
}

const openNoteModal = (apt) => {
  selectedAppointment.value = apt
  noteData.value = { appointmentId: apt.id, subject: '', description: '' }
  showNoteModal.value = true
}

const submitNote = async () => {
  if (!noteData.value.subject || !noteData.value.description) { alert('Fill in subject and description'); return }
  try {
    const r = await fetch(`${API_BASE}/api/appointments/${noteData.value.appointmentId}/notes`, {
      method: 'POST', headers: getHeaders(),
      body: JSON.stringify({ subject: noteData.value.subject, description: noteData.value.description })
    })
    if (!r.ok) { const d = await r.json(); alert(d.message || 'Failed'); return }
    alert('Note saved'); showNoteModal.value = false; await fetchDashboard()
  } catch (e) { console.error(e) }
}

const markCompleted = async (id) => {
  if (!confirm('Mark as completed?')) return
  try {
    const r = await fetch(`${API_BASE}/api/appointments/${id}/status`, {
      method: 'PUT', headers: getHeaders(), body: JSON.stringify({ status: 'completed' })
    })
    if (!r.ok) { const d = await r.json(); alert(d.message || 'Failed'); return }
    await fetchDashboard()
  } catch (e) { console.error(e) }
}

const cancelAppointment = async (id) => {
  if (!confirm('Cancel this appointment?')) return
  try {
    const r = await fetch(`${API_BASE}/api/appointments/${id}/status`, {
      method: 'PUT', headers: getHeaders(), body: JSON.stringify({ status: 'cancelled' })
    })
    if (!r.ok) { const d = await r.json(); alert(d.message || 'Failed'); return }
    await fetchDashboard()
  } catch (e) { console.error(e) }
}

const logout = () => {
  fetch(`${API_BASE}/api/logout`, { method: 'POST', headers: getHeaders() }).catch(() => {})
  localStorage.removeItem('auth_token'); localStorage.removeItem('user_roles')
  router.push('/login')
}

onMounted(() => fetchDashboard())
</script>

<template>
  <div class="d-flex min-vh-100 bg-light">
    <!-- Sidebar -->
    <aside class="bg-white border-end p-4 d-flex flex-column" style="width:250px">
      <div class="d-flex align-items-center gap-2 mb-4">
        <span class="badge bg-primary fs-5">M</span>
        <h6 class="mb-0 fw-bold">Doctor Panel</h6>
      </div>
      <nav class="nav flex-column gap-1">
        <a class="nav-link bg-primary text-white rounded-3"><i class="bi bi-house me-2"></i>Home</a>
        <a class="nav-link text-danger rounded-3 mt-auto" href="#" @click.prevent="logout"><i class="bi bi-box-arrow-right me-2"></i>Logout</a>
      </nav>
    </aside>

    <!-- Main -->
    <main class="flex-grow-1 p-4 overflow-auto d-flex flex-column gap-4">
      <div>
        <h1 class="fw-bold">Hello Dr. {{ doctor.name }}</h1>
        <p class="text-muted">{{ doctor.specialization }} &bull; {{ doctor.department }}</p>
      </div>

      <div class="row g-4">
        <!-- Today's Appointments -->
        <div class="col-lg-6">
          <div class="card border-0 shadow-sm h-100">
            <div class="card-body">
              <h5 class="fw-bold mb-3">Today's Appointments</h5>
              <div v-if="todayAppointments.length===0" class="text-center text-muted py-4">No appointments for today</div>
              <div v-else>
                <div v-for="apt in todayAppointments" :key="apt.id" class="d-flex justify-content-between align-items-center p-3 mb-2 border rounded-3">
                  <div>
                    <h6 class="mb-0 fw-bold">{{ apt.patient_name }}</h6>
                    <small class="text-muted">{{ apt.appointment_time }} &bull; Age {{ apt.patient_age || 'N/A' }}</small>
                    <div><span class="badge" :class="apt.status==='scheduled'?'bg-primary':apt.status==='completed'?'bg-success':'bg-secondary'">{{ apt.status }}</span></div>
                  </div>
                  <div v-if="apt.status==='scheduled'" class="d-flex gap-1">
                    <button class="btn btn-sm btn-primary" @click="openNoteModal(apt)">Note</button>
                    <button class="btn btn-sm btn-success" @click="markCompleted(apt.id)">Complete</button>
                    <button class="btn btn-sm btn-danger" @click="cancelAppointment(apt.id)">Cancel</button>
                  </div>
                  <span v-else class="badge" :class="apt.status==='completed'?'bg-success':'bg-secondary'">{{ apt.status }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Availability -->
        <div class="col-lg-6">
          <div class="card border-0 shadow-sm h-100">
            <div class="card-body">
              <h5 class="fw-bold mb-3">Set Availability</h5>
              <div class="mb-2">
                <label class="form-label fw-semibold">Date</label>
                <input type="date" v-model="availabilityDate" :min="today" class="form-control" />
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">Slot</label>
                <select v-model="availabilitySlot" class="form-select">
                  <option value="morning">Morning</option>
                  <option value="evening">Evening</option>
                </select>
              </div>
              <button class="btn btn-primary w-100 mb-3" @click="addAvailability">Add Availability</button>
              <h6 class="fw-bold">Available Slots</h6>
              <div v-if="availability.length===0" class="text-center text-muted py-3">No availability set</div>
              <div v-else>
                <div v-for="slot in availability" :key="slot.id" class="d-flex justify-content-between align-items-center p-2 mb-1 bg-light rounded-2">
                  <span>{{ slot.available_date }}</span>
                  <span class="badge bg-primary">{{ slot.slot }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Upcoming -->
      <div v-if="upcomingAppointments.length>0" class="card border-0 shadow-sm">
        <div class="card-body">
          <h5 class="fw-bold mb-3">Upcoming Appointments</h5>
          <div v-for="apt in upcomingAppointments" :key="apt.id" class="d-flex align-items-center p-3 mb-2 border rounded-3">
            <div>
              <h6 class="mb-0 fw-bold">{{ apt.patient_name }}</h6>
              <small class="text-muted">{{ apt.appointment_date }} &bull; {{ apt.appointment_time }}</small>
            </div>
            <span class="badge bg-primary ms-auto">{{ apt.status }}</span>
          </div>
        </div>
      </div>

      <!-- Past -->
      <div class="card border-0 shadow-sm">
        <div class="card-body">
          <h5 class="fw-bold mb-3">Past Appointments</h5>
          <div v-if="pastAppointments.length===0" class="text-center text-muted py-3">No past appointments</div>
          <div v-else>
            <div v-for="apt in pastAppointments" :key="apt.id" class="p-3 mb-2 border rounded-3">
              <div class="d-flex align-items-center">
                <div>
                  <h6 class="mb-0 fw-bold">{{ apt.patient_name }}</h6>
                  <small class="text-muted">{{ apt.appointment_date }} &bull; {{ apt.appointment_time }} &bull; Age {{ apt.patient_age || 'N/A' }}</small>
                </div>
                <span class="badge ms-auto" :class="apt.status==='completed'?'bg-success':'bg-secondary'">{{ apt.status }}</span>
              </div>
              <div v-if="apt.treatments && apt.treatments.length > 0" class="mt-2">
                <span v-for="t in apt.treatments" :key="t.id" class="badge bg-primary bg-opacity-10 text-primary me-1">{{ t.diagnosis || t.subject }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Note Modal -->
      <div v-if="showNoteModal" class="modal d-block" tabindex="-1" style="background:rgba(0,0,0,0.5)">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content border-0 shadow">
            <div class="modal-header border-0">
              <h5 class="modal-title fw-bold">Add Note for {{ selectedAppointment?.patient_name }}</h5>
              <button type="button" class="btn-close" @click="showNoteModal=false"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label fw-semibold">Subject / Diagnosis</label>
                <input v-model="noteData.subject" class="form-control" placeholder="Treatment subject" />
              </div>
              <div class="mb-3">
                <label class="form-label fw-semibold">Prescription / Notes</label>
                <textarea v-model="noteData.description" class="form-control" rows="4" placeholder="Treatment description and prescription"></textarea>
              </div>
            </div>
            <div class="modal-footer border-0">
              <button class="btn btn-secondary flex-fill" @click="showNoteModal=false">Cancel</button>
              <button class="btn btn-primary flex-fill" @click="submitNote">Save</button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
</style>