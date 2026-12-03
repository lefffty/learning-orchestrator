import { useCallback, useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Stack,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import MainNavigation from '../../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../../api/client.js'
import { useAdminAccess } from '../../hooks/useAdminAccess.js'
import CourseForm from './CourseForm.jsx'
import CourseTable from './CourseTable.jsx'
import '../CoursesPage.css'

const PAGE_SIZE = 100

async function fetchAllCourses(signal) {
  const courses = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get('/courses/', {
      params: { skip, limit: PAGE_SIZE },
      signal,
    })
    batch = data
    courses.push(...batch)
    skip += batch.length
  } while (batch.length === PAGE_SIZE)

  return courses
}

function emptyCourseForm() {
  return { name: '', description: '', price: '', lesson_count: '' }
}

function CoursesPage() {
  const access = useAdminAccess()
  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [pageError, setPageError] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [selectedCourse, setSelectedCourse] = useState(null)
  const [formValue, setFormValue] = useState(emptyCourseForm)
  const [formError, setFormError] = useState('')
  const [savingCourse, setSavingCourse] = useState(false)
  const [courseToDelete, setCourseToDelete] = useState(null)
  const [deleteError, setDeleteError] = useState('')
  const [deletingCourse, setDeletingCourse] = useState(false)

  const loadCourses = useCallback(async (signal) => {
    setCourses(await fetchAllCourses(signal))
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadCourses(controller.signal))
      .catch((error) => {
        if (!controller.signal.aborted) setPageError(getApiErrorMessage(error))
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [loadCourses])

  function openCreateForm() {
    setSelectedCourse(null)
    setFormValue(emptyCourseForm())
    setFormError('')
    setFormOpen(true)
  }

  function openEditForm(course) {
    setSelectedCourse(course)
    setFormValue({
      name: course.name,
      description: course.description,
      price: String(course.price),
      lesson_count: String(course.lesson_count),
    })
    setFormError('')
    setFormOpen(true)
  }

  function updateForm(field, value) {
    setFormValue((current) => ({ ...current, [field]: value }))
  }

  async function handleSaveCourse(event) {
    event.preventDefault()
    setFormError('')
    setSavingCourse(true)
    const payload = {
      name: formValue.name.trim(),
      description: formValue.description.trim(),
      price: Number(formValue.price),
      lesson_count: Number(formValue.lesson_count),
    }

    try {
      const { data } = selectedCourse
        ? await api.patch(`/courses/${selectedCourse.course_id}`, payload)
        : await api.post('/courses/', payload)
      setCourses((current) => (
        selectedCourse
          ? current.map((course) => course.course_id === data.course_id ? data : course)
          : [data, ...current]
      ))
      setFormOpen(false)
    } catch (error) {
      setFormError(getApiErrorMessage(error))
    } finally {
      setSavingCourse(false)
    }
  }

  async function handleDeleteCourse() {
    if (!courseToDelete) return
    setDeleteError('')
    setDeletingCourse(true)
    try {
      await api.delete(`/courses/${courseToDelete.course_id}`)
      setCourses((current) => current.filter(
        (course) => course.course_id !== courseToDelete.course_id,
      ))
      setCourseToDelete(null)
    } catch (error) {
      setDeleteError(getApiErrorMessage(error))
    } finally {
      setDeletingCourse(false)
    }
  }

  async function handleRefresh() {
    setPageError('')
    setRefreshing(true)
    try {
      await loadCourses()
    } catch (error) {
      setPageError(getApiErrorMessage(error))
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <Box className="dashboard-page courses-page">
      <MainNavigation />
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="courses-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              КАТАЛОГ ОБУЧЕНИЯ
            </Typography>
            <Typography variant="h4" component="h1" className="courses-title">
              Курсы
            </Typography>
            <Typography color="text.secondary">
              Просматривайте учебные курсы и их условия.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} justifyContent="flex-end">
            <Button
              variant="outlined"
              onClick={handleRefresh}
              disabled={loading || refreshing}
              startIcon={refreshing ? <CircularProgress size={16} /> : <RefreshRoundedIcon />}
            >
              Обновить
            </Button>
            {access.isAdmin && !access.loading && (
              <Button
                variant="contained"
                onClick={openCreateForm}
                startIcon={<AddRoundedIcon />}
              >
                Новый курс
              </Button>
            )}
          </Stack>
        </Stack>

        {pageError && <Alert severity="error" sx={{ mb: 3 }} role="alert">{pageError}</Alert>}
        {access.error && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            Не удалось проверить права администратора. Просмотр доступен, управление курсами скрыто.
          </Alert>
        )}
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка курсов" />
          </Box>
        ) : !pageError ? (
          <CourseTable
            courses={courses}
            canManage={access.isAdmin}
            onEdit={openEditForm}
            onDelete={(course) => {
              setDeleteError('')
              setCourseToDelete(course)
            }}
          />
        ) : null}
      </Container>

      <CourseForm
        open={formOpen}
        course={selectedCourse}
        value={formValue}
        onChange={updateForm}
        onSubmit={handleSaveCourse}
        onClose={() => setFormOpen(false)}
        error={formError}
        saving={savingCourse}
      />

      <Dialog
        open={Boolean(courseToDelete)}
        onClose={() => !deletingCourse && setCourseToDelete(null)}
        maxWidth="xs"
        fullWidth
      >
        <DialogTitle>Удалить курс?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Курс «{courseToDelete?.name}» будет удалён. Если к нему привязаны заявки,
            сервер отклонит удаление.
          </DialogContentText>
          {deleteError && (
            <Alert severity="error" sx={{ mt: 2 }} role="alert">{deleteError}</Alert>
          )}
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={() => setCourseToDelete(null)} disabled={deletingCourse}>
            Отмена
          </Button>
          <Button
            color="error"
            variant="contained"
            onClick={handleDeleteCourse}
            disabled={deletingCourse}
          >
            {deletingCourse ? 'Удаление...' : 'Удалить'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

export default CoursesPage
