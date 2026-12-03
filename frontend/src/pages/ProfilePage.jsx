import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  CircularProgress,
  Container,
  Typography,
} from '@mui/material'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import ProfileDetails from './ProfileDetails.jsx'
import ProfileForm from './ProfileForm.jsx'
import './ProfilePage.css'

function createProfileForm(profile) {
  return {
    full_name: profile.full_name ?? '',
    email: profile.email ?? '',
    phone: profile.phone ?? '',
    specialization: profile.specialization ?? '',
  }
}

function ProfilePage() {
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [formValue, setFormValue] = useState({
    full_name: '',
    email: '',
    phone: '',
    specialization: '',
  })
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    const controller = new AbortController()
    api.get('/auth/me', { signal: controller.signal })
      .then(({ data }) => {
        if (!controller.signal.aborted) setProfile(data)
      })
      .catch((error) => {
        if (!controller.signal.aborted) setPageError(getApiErrorMessage(error))
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [])

  function openForm() {
    setFormValue(createProfileForm(profile))
    setFormError('')
    setFormOpen(true)
  }

  function updateForm(field, value) {
    setFormValue((current) => ({ ...current, [field]: value }))
  }

  async function handleSave(event) {
    event.preventDefault()
    if (!profile) return

    setFormError('')
    setSaving(true)
    try {
      const { data } = await api.patch(`/persons/${profile.person_id}`, {
        full_name: formValue.full_name.trim(),
        email: formValue.email.trim(),
        phone: formValue.phone.trim(),
        specialization: formValue.specialization.trim(),
      })
      setProfile(data)
      setFormOpen(false)
    } catch (error) {
      setFormError(getApiErrorMessage(error))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Box className="dashboard-page profile-page">
      <MainNavigation />
      <Container maxWidth="md" sx={{ py: { xs: 3, md: 5 } }}>
        <Typography variant="overline" color="primary.main">
          ЛИЧНЫЙ КАБИНЕТ
        </Typography>
        <Typography variant="h4" component="h1" className="profile-title">
          Профиль пользователя
        </Typography>
        {pageError && <Alert severity="error" sx={{ mb: 3 }} role="alert">{pageError}</Alert>}
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка профиля" />
          </Box>
        ) : profile ? (
          <ProfileDetails profile={profile} onEdit={openForm} />
        ) : null}
      </Container>
      {profile && (
        <ProfileForm
          open={formOpen}
          value={formValue}
          onChange={updateForm}
          onSubmit={handleSave}
          onClose={() => setFormOpen(false)}
          error={formError}
          saving={saving}
        />
      )}
    </Box>
  )
}

export default ProfilePage
