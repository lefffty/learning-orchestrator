import { useState } from 'react'
import {
  AppBar,
  Avatar,
  Box,
  Button,
  Stack,
  Toolbar,
  Typography,
} from '@mui/material'
import LogoutRoundedIcon from '@mui/icons-material/LogoutRounded'
import SchoolRoundedIcon from '@mui/icons-material/SchoolRounded'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'
import { getApiErrorMessage } from '../api/client.js'

function MainNavigation() {
  const { logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [loggingOut, setLoggingOut] = useState(false)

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
    <AppBar position="static" color="inherit" elevation={0}>
      <Toolbar className="dashboard-toolbar">
        <Stack direction="row" spacing={1.2} alignItems="center">
          <Avatar sx={{ bgcolor: 'primary.main', width: 38, height: 38 }}>
            <SchoolRoundedIcon fontSize="small" />
          </Avatar>
          <Typography fontWeight={700}>Учебный процесс</Typography>
        </Stack>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: { xs: 0.5, sm: 1.5 } }}>
          <Button
            component={RouterLink}
            to="/dashboard"
            color={location.pathname === '/dashboard' ? 'primary' : 'inherit'}
          >
            Главная
          </Button>
          <Button
            component={RouterLink}
            to="/applications"
            color={location.pathname.startsWith('/applications') ? 'primary' : 'inherit'}
          >
            Реестр заявок
          </Button>
          <Button
            onClick={handleLogout}
            disabled={loggingOut}
            startIcon={<LogoutRoundedIcon />}
            color="inherit"
            aria-label="Выйти из аккаунта"
          >
            <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
              Выйти
            </Box>
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  )
}

export default MainNavigation
