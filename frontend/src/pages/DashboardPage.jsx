import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Paper,
  Typography,
} from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import api, { getApiErrorMessage } from '../api/client.js'
import MainNavigation from '../components/MainNavigation.jsx'

function DashboardPage() {
  const [profile, setProfile] = useState(null)
  const [errorMessage, setErrorMessage] = useState('')

  useEffect(() => {
    let active = true

    api.get('/auth/me')
      .then(({ data }) => {
        if (active) setProfile(data)
      })
      .catch((error) => {
        if (active) setErrorMessage(getApiErrorMessage(error))
      })

    return () => {
      active = false
    }
  }, [])

  return (
    <Box className="dashboard-page">
      <MainNavigation />

      <Container maxWidth="md" sx={{ py: { xs: 5, md: 9 } }}>
        {errorMessage && <Alert severity="error" sx={{ mb: 3 }}>{errorMessage}</Alert>}
        <Paper className="welcome-card" elevation={0}>
          {profile ? (
            <>
              <Typography variant="overline" color="primary.main">
                ЛИЧНЫЙ КАБИНЕТ
              </Typography>
              <Typography variant="h4" component="h1" sx={{ mt: 1, mb: 1 }}>
                Здравствуйте, {profile.full_name}!
              </Typography>
              <Typography color="text.secondary">
                Вы вошли под адресом {profile.email}.
              </Typography>
              {profile.specialization && (
                <Typography color="text.secondary" sx={{ mt: 1 }}>
                  Специализация: {profile.specialization}
                </Typography>
              )}
              <Button
                component={RouterLink}
                to="/applications"
                variant="contained"
                sx={{ mt: 3 }}
              >
                Перейти в реестр заявок
              </Button>
            </>
          ) : errorMessage ? (
            <Typography variant="h5" component="h1">
              Не удалось загрузить профиль
            </Typography>
          ) : (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
              <CircularProgress aria-label="Загрузка профиля" />
            </Box>
          )}
        </Paper>
      </Container>
    </Box>
  )
}

export default DashboardPage
