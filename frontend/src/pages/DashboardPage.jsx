import {
  Box,
  Button,
  Container,
  Paper,
  Stack,
  Typography,
} from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import MainNavigation from '../components/MainNavigation.jsx'

function DashboardPage() {
  return (
    <Box className="dashboard-page">
      <MainNavigation />

      <Container maxWidth="md" sx={{ py: { xs: 5, md: 9 } }}>
        <Paper className="welcome-card" elevation={0}>
          <Typography variant="overline" color="primary.main">
            ВАШЕ ПРОСТРАНСТВО ДЛЯ ОБУЧЕНИЯ
          </Typography>
          <Typography variant="h4" component="h1" sx={{ mt: 1, mb: 1 }}>
            Добро пожаловать в «Учебный процесс»!
          </Typography>
          <Typography color="text.secondary">
            Планируйте занятия, управляйте курсами и следите за ходом обучения — всё в одном месте.
            Выберите нужный раздел в меню или начните с просмотра заявок.
          </Typography>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} sx={{ mt: 3 }}>
            <Button component={RouterLink} to="/applications" variant="contained">
              Перейти к заявкам
            </Button>
            <Button component={RouterLink} to="/courses" variant="outlined">
              Посмотреть курсы
            </Button>
          </Stack>
        </Paper>
      </Container>
    </Box>
  )
}

export default DashboardPage
