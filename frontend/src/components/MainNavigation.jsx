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
import DashboardOutlinedIcon from '@mui/icons-material/DashboardOutlined'
import EventNoteOutlinedIcon from '@mui/icons-material/EventNoteOutlined'
import GroupsOutlinedIcon from '@mui/icons-material/GroupsOutlined'
import ListAltRoundedIcon from '@mui/icons-material/ListAltRounded'
import LogoutRoundedIcon from '@mui/icons-material/LogoutRounded'
import SchoolRoundedIcon from '@mui/icons-material/SchoolRounded'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/useAuth.js'
import { getApiErrorMessage } from '../api/client.js'
import { useAdminAccess } from '../hooks/useAdminAccess.js'

function MainNavigation() {
  const { logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const { isAdmin } = useAdminAccess()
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
          <Typography fontWeight={700} sx={{ display: { xs: 'none', sm: 'block' } }}>
            Учебный процесс
          </Typography>
        </Stack>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: { xs: 0.5, sm: 1.5 } }}>
          <Button
            component={RouterLink}
            to="/dashboard"
            startIcon={<DashboardOutlinedIcon />}
            color={location.pathname === '/dashboard' ? 'primary' : 'inherit'}
            aria-label="Главная"
          >
            <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
              Главная
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/applications"
            startIcon={<ListAltRoundedIcon />}
            color={location.pathname.startsWith('/applications') ? 'primary' : 'inherit'}
            aria-label="Реестр заявок"
          >
            <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
              Реестр заявок
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/lessons"
            startIcon={<EventNoteOutlinedIcon />}
            color={location.pathname.startsWith('/lessons') ? 'primary' : 'inherit'}
            aria-label="Занятия"
          >
            <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
              Занятия
            </Box>
          </Button>
          {isAdmin && (
            <Button
              component={RouterLink}
              to="/users"
              startIcon={<GroupsOutlinedIcon />}
              color={location.pathname.startsWith('/users') ? 'primary' : 'inherit'}
              aria-label="Пользователи и роли"
            >
              <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>
                Пользователи
              </Box>
            </Button>
          )}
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
