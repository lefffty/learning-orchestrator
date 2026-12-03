import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Stack,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import LessonForm from './lessons/LessonForm.jsx'
import LessonResultForm from './lessons/LessonResultForm.jsx'
import LessonTable from './lessons/LessonTable.jsx'
import './LessonsPage.css'

const PAGE_SIZE = 100

async function fetchAll(path, extraParams = {}, signal) {
  const records = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get(path, {
      params: { skip, limit: PAGE_SIZE, ...extraParams },
      signal,
    })
    batch = data
    records.push(...batch)
    skip += batch.length
  } while (batch.length === PAGE_SIZE)

  return records
}

function createEmptyLessonForm() {
  return {
    application_id: '',
    scheduled_at: '',
    lesson_type: 'trial',
    lesson_number: '1',
    topic: '',
  }
}

function createEmptyResultForm() {
  return { result: '', level_assessment: '', recommendations: '' }
}

function LessonsPage() {
  const [lessons, setLessons] = useState([])
  const [applications, setApplications] = useState([])
  const [courses, setCourses] = useState([])
  const [currentUserId, setCurrentUserId] = useState(null)
  const [isAdmin, setIsAdmin] = useState(false)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [roleWarning, setRoleWarning] = useState('')
  const [lessonFormOpen, setLessonFormOpen] = useState(false)
  const [lessonForm, setLessonForm] = useState(createEmptyLessonForm)
  const [lessonFormError, setLessonFormError] = useState('')
  const [creatingLesson, setCreatingLesson] = useState(false)
  const [selectedLesson, setSelectedLesson] = useState(null)
  const [resultFormOpen, setResultFormOpen] = useState(false)
  const [resultReadOnly, setResultReadOnly] = useState(false)
  const [resultForm, setResultForm] = useState(createEmptyResultForm)
  const [resultFormError, setResultFormError] = useState('')
  const [savingResult, setSavingResult] = useState(false)

  const loadLessons = useCallback(async (signal) => {
    const [lessonData, applicationData, courseData, profileResponse] = await Promise.all([
      fetchAll('/lessons/', {}, signal),
      fetchAll('/applications/', { verified: true }, signal),
      fetchAll('/courses/', {}, signal),
      api.get('/auth/me', { signal }),
    ])

    setLessons(lessonData)
    setApplications(applicationData)
    setCourses(courseData)
    setCurrentUserId(profileResponse.data.person_id)

    try {
      const { data: person } = await api.get(
        `/persons/${profileResponse.data.person_id}`,
        { signal },
      )
      setIsAdmin(person.roles?.some((role) => role.name === 'admin') ?? false)
      setRoleWarning('')
    } catch (error) {
      if (signal?.aborted) return
      setIsAdmin(false)
      setRoleWarning(
        `Не удалось определить роль пользователя: ${getApiErrorMessage(error)}. Доступны только действия, разрешённые для вашей учётной записи.`,
      )
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadLessons(controller.signal))
      .catch((error) => {
        if (!controller.signal.aborted) {
          setErrorMessage(getApiErrorMessage(error))
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [loadLessons])

  const eligibleApplications = useMemo(
    () => applications.filter((application) => (
      isAdmin || (currentUserId !== null && application.teacher_id === currentUserId)
    )),
    [applications, currentUserId, isAdmin],
  )

  function updateLessonForm(field, value) {
    setLessonForm((current) => ({ ...current, [field]: value }))
  }

  function updateResultForm(field, value) {
    setResultForm((current) => ({ ...current, [field]: value }))
  }

  function openLessonForm() {
    setLessonForm(createEmptyLessonForm())
    setLessonFormError('')
    setLessonFormOpen(true)
  }

  async function handleCreateLesson(event) {
    event.preventDefault()
    setLessonFormError('')
    setCreatingLesson(true)

    try {
      const { data } = await api.post('/lessons/', {
        application_id: Number(lessonForm.application_id),
        scheduled_at: new Date(lessonForm.scheduled_at).toISOString(),
        lesson_type: lessonForm.lesson_type,
        lesson_number: Number(lessonForm.lesson_number),
        topic: lessonForm.topic.trim() || null,
      })
      setLessons((current) => [data, ...current])
      setLessonFormOpen(false)
    } catch (error) {
      setLessonFormError(getApiErrorMessage(error))
    } finally {
      setCreatingLesson(false)
    }
  }

  function openResultForm(lesson, readOnly) {
    setSelectedLesson(lesson)
    setResultReadOnly(readOnly)
    setResultFormError('')
    setResultForm({
      result: lesson.result ?? '',
      level_assessment: lesson.level_assessment ?? '',
      recommendations: lesson.recommendations ?? '',
    })
    setResultFormOpen(true)
  }

  async function handleCompleteLesson(event) {
    event.preventDefault()
    if (!selectedLesson) return

    setResultFormError('')
    if (!resultForm.result.trim()) {
      setResultFormError('Укажите результат занятия.')
      return
    }

    setSavingResult(true)
    try {
      const { data } = await api.patch(
        `/lessons/${selectedLesson.lesson_id}/complete`,
        {
          result: resultForm.result.trim(),
          level_assessment: resultForm.level_assessment.trim() || null,
          recommendations: resultForm.recommendations.trim() || null,
        },
      )
      setLessons((current) => current.map((lesson) => (
        lesson.lesson_id === data.lesson_id ? data : lesson
      )))
      setSelectedLesson(data)
      setResultFormOpen(false)
    } catch (error) {
      setResultFormError(getApiErrorMessage(error))
    } finally {
      setSavingResult(false)
    }
  }

  async function handleRefresh() {
    setRefreshing(true)
    setErrorMessage('')
    try {
      await loadLessons()
    } catch (error) {
      setErrorMessage(getApiErrorMessage(error))
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <Box className="dashboard-page lessons-page">
      <MainNavigation />
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="lessons-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              УПРАВЛЕНИЕ ОБУЧЕНИЕМ
            </Typography>
            <Typography variant="h4" component="h1" className="lessons-title">
              Занятия
            </Typography>
            <Typography color="text.secondary">
              Просматривайте расписание и результаты занятий по заявкам.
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
            {eligibleApplications.length > 0 && (
              <Button
                variant="contained"
                onClick={openLessonForm}
                startIcon={<AddRoundedIcon />}
              >
                Запланировать занятие
              </Button>
            )}
          </Stack>
        </Stack>

        {errorMessage && (
          <Alert severity="error" sx={{ mb: 3 }} role="alert">
            {errorMessage}
          </Alert>
        )}
        {roleWarning && !errorMessage && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            {roleWarning}
          </Alert>
        )}
        {!loading && !errorMessage && eligibleApplications.length === 0 && (
          <Alert severity="info" sx={{ mb: 3 }}>
            Запланировать занятие можно по подтверждённой заявке, где вы назначены преподавателем,
            или с правами администратора.
          </Alert>
        )}
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка занятий" />
          </Box>
        ) : !errorMessage ? (
          <LessonTable
            lessons={lessons}
            applications={applications}
            courses={courses}
            currentUserId={currentUserId}
            isAdmin={isAdmin}
            onComplete={(lesson) => openResultForm(lesson, false)}
            onViewResult={(lesson) => openResultForm(lesson, true)}
          />
        ) : null}
      </Container>

      <LessonForm
        open={lessonFormOpen}
        onClose={() => setLessonFormOpen(false)}
        onSubmit={handleCreateLesson}
        applications={eligibleApplications}
        courses={courses}
        value={lessonForm}
        onChange={updateLessonForm}
        error={lessonFormError}
        saving={creatingLesson}
      />
      <LessonResultForm
        open={resultFormOpen}
        onClose={() => setResultFormOpen(false)}
        onSubmit={handleCompleteLesson}
        lesson={selectedLesson}
        readOnly={resultReadOnly}
        value={resultForm}
        onChange={updateResultForm}
        error={resultFormError}
        saving={savingResult}
      />
    </Box>
  )
}

export default LessonsPage
