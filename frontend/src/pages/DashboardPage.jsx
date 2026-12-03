import { useEffect, useState } from 'react'
import {
  Alert,
  AppBar,
  Avatar,
  Box,
  Button,
  CircularProgress,
  Container,
  Paper,
  Stack,
  Toolbar,
  Typography,
} from '@mui/material'
import LogoutRoundedIcon from '@mui/icons-material/LogoutRounded'
import SchoolRoundedIcon from '@mui/icons-material/SchoolRounded'
import { useNavigate } from 'react-router-dom'
import api, { getApiErrorMessage } from '../api/client.js'
import { useAuth } from '../context/useAuth.js'

function DashboardPage() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [errorMessage, setErrorMessage] = useState('')
  const [loggingOut, setLoggingOut] = useState(false)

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

  async function handleLogout() {
    setLoggingOut(true)
    try {
      await logout()
      navigate('/login', { replace: true })
    } catch (error) {
      navigate('/login', {
        replace: true,
        state: { logoutError: getApiErrorMessage(error) },
      })
    } finally {
      setLoggingOut(false)
    }
  }

  return (
    <Box className="dashboard-page">
      <AppBar position="static" color="inherit" elevation={0}>
        <Toolbar className="dashboard-toolbar">
          <Stack direction="row" spacing={1.2} alignItems="center">
            <Avatar sx={{ bgcolor: 'primary.main', width: 38, height: 38 }}>
              <SchoolRoundedIcon fontSize="small" />
            </Avatar>
            <Typography fontWeight={700}>Учебный процесс</Typography>
          </Stack>
          <Button
            onClick={handleLogout}
            disabled={loggingOut}
            startIcon={<LogoutRoundedIcon />}
            color="inherit"
          >
            Выйти
          </Button>
        </Toolbar>
      </AppBar>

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
