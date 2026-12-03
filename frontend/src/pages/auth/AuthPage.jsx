import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Divider,
  IconButton,
  InputAdornment,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import AlternateEmailRoundedIcon from '@mui/icons-material/AlternateEmailRounded'
import ArrowForwardRoundedIcon from '@mui/icons-material/ArrowForwardRounded'
import LockOutlinedIcon from '@mui/icons-material/LockOutlined'
import PersonOutlineRoundedIcon from '@mui/icons-material/PersonOutlineRounded'
import PhoneOutlinedIcon from '@mui/icons-material/PhoneOutlined'
import SchoolRoundedIcon from '@mui/icons-material/SchoolRounded'
import VisibilityOffOutlinedIcon from '@mui/icons-material/VisibilityOffOutlined'
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import api, { getApiErrorMessage } from '../../api/client.js'
import PhoneNumberField from '../../components/PhoneNumberField.jsx'
import { useAuth } from '../../context/useAuth.js'
import './AuthPage.css'

function AuthPage({ mode }) {
  const isRegister = mode === 'register'
  const navigate = useNavigate()
  const location = useLocation()
  const { login } = useAuth()
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [passwordConfirmation, setPasswordConfirmation] = useState('')
  const [phone, setPhone] = useState('')
  const registrationComplete = location.state?.registrationComplete
  const logoutError = location.state?.logoutError

  async function handleSubmit(event) {
    event.preventDefault()
    setErrorMessage('')

    const formData = new FormData(event.currentTarget)
    const email = String(formData.get('email')).trim()
    const password = String(formData.get('password'))

    if (isRegister) {
      if (password !== passwordConfirmation) {
        setErrorMessage('Пароли не совпадают.')
        return
      }

      setSubmitting(true)
      try {
        await api.post('/auth/signup', {
          full_name: String(formData.get('full_name')).trim(),
          email,
          phone: phone.trim(),
          password,
          specialization: String(formData.get('specialization')).trim(),
        })
        navigate('/login', {
          replace: true,
          state: { registrationComplete: true },
        })
      } catch (error) {
        setErrorMessage(getApiErrorMessage(error))
      } finally {
        setSubmitting(false)
      }
      return
    }

    setSubmitting(true)
    try {
      await login(email, password)
      navigate('/dashboard', { replace: true })
    } catch (error) {
      setErrorMessage(getApiErrorMessage(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Box className="auth-page">
      <Paper className="auth-card" elevation={0}>
        <Box className="auth-aside">
          <Box className="brand">
            <Box className="brand-mark">
              <SchoolRoundedIcon />
            </Box>
            <Typography variant="h6" component="span">Учебный процесс</Typography>
          </Box>

          <Box className="aside-copy">
            <Typography className="aside-eyebrow">ПЛАТФОРМА ОБУЧЕНИЯ</Typography>
            <Typography className="aside-description">
              Курсы, занятия и прогресс обучения — в одном удобном пространстве.
            </Typography>
          </Box>

          <Box className="aside-footer">
            <Box className="status-dot" />
            <Typography variant="body2">Всё для комфортного обучения</Typography>
          </Box>
        </Box>

        <Box className="auth-content">
          <Box className="auth-heading">
            <Typography variant="overline" className="auth-overline">
              РАДЫ ВАС ВИДЕТЬ
            </Typography>
            <Typography variant="h4" component="h2" className="auth-title">
              {isRegister ? 'Создать аккаунт' : 'С возвращением'}
            </Typography>
            <Typography color="text.secondary">
              {isRegister
                ? 'Заполните данные, чтобы начать обучение.'
                : 'Войдите в аккаунт, чтобы продолжить обучение.'}
            </Typography>
          </Box>

          {registrationComplete && !isRegister && (
            <Alert severity="success" sx={{ mb: 2 }}>
              Аккаунт создан. Теперь войдите, используя свою почту и пароль.
            </Alert>
          )}
          {logoutError && !isRegister && (
            <Alert severity="warning" sx={{ mb: 2 }}>
              Сеанс завершён на этом устройстве, но сервер не подтвердил выход: {logoutError}
            </Alert>
          )}
          {errorMessage && (
            <Alert severity="error" sx={{ mb: 2 }} role="alert">
              {errorMessage}
            </Alert>
          )}

          <Box component="form" onSubmit={handleSubmit}>
            <Stack spacing={1.8}>
              {isRegister && (
                <>
                  <TextField
                    name="full_name"
                    label="ФИО"
                    placeholder="Иван Иванов"
                    autoComplete="name"
                    required
                    fullWidth
                    slotProps={{
                      input: {
                        startAdornment: (
                          <InputAdornment position="start">
                            <PersonOutlineRoundedIcon fontSize="small" />
                          </InputAdornment>
                        ),
                      },
                    }}
                  />
                  <PhoneNumberField
                    label="Телефон"
                    value={phone}
                    onChange={setPhone}
                    autoComplete="tel"
                    required
                    fullWidth
                    slotProps={{
                      input: {
                        startAdornment: (
                          <InputAdornment position="start">
                            <PhoneOutlinedIcon fontSize="small" />
                          </InputAdornment>
                        ),
                      },
                    }}
                  />
                  <TextField
                    name="specialization"
                    label="Специализация"
                    placeholder="Например, математика"
                    required
                    fullWidth
                    slotProps={{
                      input: {
                        startAdornment: (
                          <InputAdornment position="start">
                            <SchoolRoundedIcon fontSize="small" />
                          </InputAdornment>
                        ),
                      },
                    }}
                  />
                </>
              )}

              <TextField
                name="email"
                label="Электронная почта"
                type="email"
                placeholder="name@example.com"
                autoComplete="email"
                required
                fullWidth
                slotProps={{
                  input: {
                    startAdornment: (
                      <InputAdornment position="start">
                        <AlternateEmailRoundedIcon fontSize="small" />
                      </InputAdornment>
                    ),
                  },
                }}
              />
              <TextField
                name="password"
                label="Пароль"
                type={showPassword ? 'text' : 'password'}
                autoComplete={isRegister ? 'new-password' : 'current-password'}
                required
                fullWidth
                slotProps={{
                  htmlInput: isRegister ? { minLength: 8 } : undefined,
                  input: {
                    startAdornment: (
                      <InputAdornment position="start">
                        <LockOutlinedIcon fontSize="small" />
                      </InputAdornment>
                    ),
                    endAdornment: (
                      <InputAdornment position="end">
                        <IconButton
                          aria-label={showPassword ? 'Скрыть пароль' : 'Показать пароль'}
                          onClick={() => setShowPassword((visible) => !visible)}
                          edge="end"
                        >
                          {showPassword
                            ? <VisibilityOffOutlinedIcon fontSize="small" />
                            : <VisibilityOutlinedIcon fontSize="small" />}
                        </IconButton>
                      </InputAdornment>
                    ),
                  },
                }}
              />
              {isRegister && (
                <TextField
                  label="Повторите пароль"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  required
                  fullWidth
                  value={passwordConfirmation}
                  onChange={(event) => setPasswordConfirmation(event.target.value)}
                  slotProps={{
                    input: {
                      startAdornment: (
                        <InputAdornment position="start">
                          <LockOutlinedIcon fontSize="small" />
                        </InputAdornment>
                      ),
                    },
                  }}
                />
              )}
              <Button
                type="submit"
                variant="contained"
                size="large"
                disabled={submitting}
                endIcon={<ArrowForwardRoundedIcon />}
                className="auth-submit"
              >
                {submitting
                  ? 'Подождите...'
                  : isRegister
                    ? 'Зарегистрироваться'
                    : 'Войти в аккаунт'}
              </Button>
            </Stack>
          </Box>

          <Divider sx={{ my: 2.5 }} />
          <Typography className="auth-switch" color="text.secondary">
            {isRegister ? 'Уже есть аккаунт?' : 'Впервые на платформе?'}{' '}
            <Button
              component={RouterLink}
              to={isRegister ? '/login' : '/register'}
              variant="text"
              size="small"
              disableRipple
              sx={{ minWidth: 0, p: 0, verticalAlign: 'baseline' }}
            >
              {isRegister ? 'Войти' : 'Создать аккаунт'}
            </Button>
          </Typography>
        </Box>
      </Paper>
    </Box>
  )
}

export default AuthPage
