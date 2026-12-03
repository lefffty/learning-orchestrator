import { CssBaseline, ThemeProvider, createTheme } from '@mui/material'
import { Navigate, Route, Routes } from 'react-router-dom'
import AuthenticatedLayout from './components/AuthenticatedLayout.jsx'
import { AuthProvider } from './context/AuthContext.jsx'
import { useAuth } from './context/useAuth.js'
import AuthPage from './pages/auth/AuthPage.jsx'
import ApplicationsPage from './pages/applications/ApplicationsPage.jsx'
import CoursesPage from './pages/courses/CoursesPage.jsx'
import DashboardPage from './pages/dashboard/DashboardPage.jsx'
import LessonsPage from './pages/lessons/LessonsPage.jsx'
import PaymentsPage from './pages/payments/PaymentsPage.jsx'
import ProfilePage from './pages/profile/ProfilePage.jsx'
import UsersPage from './pages/users/UsersPage.jsx'
import ProcessTemplatesPage from './pages/templates/ProcessTemplatesPage.jsx'
import ProcessInstancesPage from './pages/processes/ProcessInstancesPage.jsx'
import ProcessDetailsPage from './pages/processes/ProcessDetailsPage.jsx'
import './styles/dashboard.css'

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: { main: '#6658d3', dark: '#5143b5' },
    background: { default: '#f5f6fb', paper: '#ffffff' },
    text: { primary: '#20233a', secondary: '#74788e' },
  },
  shape: { borderRadius: 14 },
  typography: {
    fontFamily: '"Inter", "Segoe UI", Arial, sans-serif',
    button: { textTransform: 'none', fontWeight: 600 },
  },
})

function HomeRedirect() {
  const { token } = useAuth()
  return <Navigate to={token ? '/dashboard' : '/login'} replace />
}

function AppRoutes() {
  const { token } = useAuth()

  return (
    <Routes>
      <Route path="/" element={<HomeRedirect />} />
      <Route
        path="/login"
        element={token ? <Navigate to="/dashboard" replace /> : <AuthPage mode="login" />}
      />
      <Route
        path="/register"
        element={token ? <Navigate to="/dashboard" replace /> : <AuthPage mode="register" />}
      />
      <Route
        element={token ? <AuthenticatedLayout /> : <Navigate to="/login" replace />}
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/applications" element={<ApplicationsPage />} />
        <Route path="/courses" element={<CoursesPage />} />
        <Route path="/lessons" element={<LessonsPage />} />
        <Route path="/payments" element={<PaymentsPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/users" element={<UsersPage />} />
        <Route path="/templates" element={<ProcessTemplatesPage />} />
        <Route path="/processes" element={<ProcessInstancesPage />} />
        <Route path="/processes/:processId" element={<ProcessDetailsPage />} />
      </Route>
      <Route path="*" element={<HomeRedirect />} />
    </Routes>
  )
}

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </ThemeProvider>
  )
}

export default App
