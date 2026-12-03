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
import AccountTreeOutlinedIcon from '@mui/icons-material/AccountTreeOutlined'
import AccountCircleOutlinedIcon from '@mui/icons-material/AccountCircleOutlined'
import ListAltRoundedIcon from '@mui/icons-material/ListAltRounded'
import LogoutRoundedIcon from '@mui/icons-material/LogoutRounded'
import MenuBookRoundedIcon from '@mui/icons-material/MenuBookRounded'
import PaymentsOutlinedIcon from '@mui/icons-material/PaymentsOutlined'
import PlayCircleOutlineRoundedIcon from '@mui/icons-material/PlayCircleOutlineRounded'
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
        <Stack
          component={RouterLink}
          to="/dashboard"
          aria-label="На главную страницу приложения"
          direction="row"
          spacing={1.2}
          alignItems="center"
          sx={{
            flexShrink: 0,
            color: 'inherit',
            textDecoration: 'none',
            borderRadius: 2,
            '&:focus-visible': {
              outline: '2px solid',
              outlineColor: 'primary.main',
              outlineOffset: 4,
            },
          }}
        >
          <Avatar
            sx={{
              background: 'linear-gradient(135deg, #5143b5 0%, #8878f3 100%)',
              boxShadow: '0 4px 12px rgba(81, 67, 181, 0.24)',
              width: 40,
              height: 40,
            }}
          >
            <SchoolRoundedIcon fontSize="small" />
          </Avatar>
          <Typography
            fontWeight={800}
            sx={{
              display: { xs: 'none', sm: 'flex' },
              alignItems: 'center',
              minHeight: 40,
              lineHeight: 1,
              fontSize: '1.05rem',
              letterSpacing: '-0.035em',
              background: 'linear-gradient(90deg, #403692 0%, #6658d3 100%)',
              backgroundClip: 'text',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}
          >
            Учебный процесс
          </Typography>
        </Stack>
        <Box
          sx={{
            display: 'flex',
            flex: { xs: '1 1 100%', sm: '1 1 auto' },
            minWidth: 0,
            alignItems: 'center',
            justifyContent: { xs: 'center', sm: 'flex-end' },
            flexWrap: 'wrap',
            gap: { xs: 0.5, sm: 0.75, lg: 1.25 },
          }}
        >
          <Button
            component={RouterLink}
            to="/dashboard"
            startIcon={<DashboardOutlinedIcon />}
            color={location.pathname === '/dashboard' ? 'primary' : 'inherit'}
            aria-label="Главная"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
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
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
              Реестр заявок
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/courses"
            startIcon={<MenuBookRoundedIcon />}
            color={location.pathname.startsWith('/courses') ? 'primary' : 'inherit'}
            aria-label="Курсы"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
              Курсы
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/lessons"
            startIcon={<EventNoteOutlinedIcon />}
            color={location.pathname.startsWith('/lessons') ? 'primary' : 'inherit'}
            aria-label="Занятия"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
              Занятия
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/processes"
            startIcon={<PlayCircleOutlineRoundedIcon />}
            color={location.pathname.startsWith('/processes') ? 'primary' : 'inherit'}
            aria-label="Реестр процессов"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
            Процессы
            </Box>
          </Button>
          <Button
            component={RouterLink}
            to="/payments"
            startIcon={<PaymentsOutlinedIcon />}
            color={location.pathname.startsWith('/payments') ? 'primary' : 'inherit'}
            aria-label="Оплаты"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
            Оплаты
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
              <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
                Пользователи
              </Box>
            </Button>
          )}
          {isAdmin && (
            <Button
              component={RouterLink}
              to="/templates"
              startIcon={<AccountTreeOutlinedIcon />}
              color={location.pathname.startsWith('/templates') ? 'primary' : 'inherit'}
              aria-label="Шаблоны процессов"
            >
              <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
                Шаблоны
              </Box>
            </Button>
          )}
          <Button
            component={RouterLink}
            to="/profile"
            startIcon={<AccountCircleOutlinedIcon />}
            color={location.pathname.startsWith('/profile') ? 'primary' : 'inherit'}
            aria-label="Профиль"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
              Профиль
            </Box>
          </Button>
          <Button
            onClick={handleLogout}
            disabled={loggingOut}
            startIcon={<LogoutRoundedIcon />}
            color="inherit"
            aria-label="Выйти из аккаунта"
          >
            <Box component="span" sx={{ display: { xs: 'none', lg: 'inline' } }}>
              Выйти
            </Box>
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  )
}

export default MainNavigation
