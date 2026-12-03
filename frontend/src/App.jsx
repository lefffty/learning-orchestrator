import { CssBaseline, ThemeProvider, createTheme } from '@mui/material'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext.jsx'
import { useAuth } from './context/useAuth.js'
import AuthPage from './pages/AuthPage.jsx'
import ApplicationsPage from './pages/ApplicationsPage.jsx'
import CoursesPage from './pages/courses/CoursesPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import LessonsPage from './pages/LessonsPage.jsx'
import PaymentsPage from './pages/PaymentsPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import UsersPage from './pages/UsersPage.jsx'
import ProcessTemplatesPage from './pages/ProcessTemplatesPage.jsx'
import ProcessInstancesPage from './pages/ProcessInstancesPage.jsx'
import ProcessDetailsPage from './pages/ProcessDetailsPage.jsx'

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
        path="/dashboard"
        element={token ? <DashboardPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/applications"
        element={token ? <ApplicationsPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/courses"
        element={token ? <CoursesPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/lessons"
        element={token ? <LessonsPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/payments"
        element={token ? <PaymentsPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/profile"
        element={token ? <ProfilePage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/users"
        element={token ? <UsersPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/templates"
        element={token ? <ProcessTemplatesPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/processes"
        element={token ? <ProcessInstancesPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/processes/:processId"
        element={token ? <ProcessDetailsPage /> : <Navigate to="/login" replace />}
      />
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
