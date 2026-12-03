import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Container,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  TextField,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import EditOutlinedIcon from '@mui/icons-material/EditOutlined'
import LibraryAddRoundedIcon from '@mui/icons-material/LibraryAddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined'
import api, { getApiErrorMessage } from '../../api/client.js'
import formatCurrency from '../../utils/formatCurrency.js'
import './ApplicationsPage.css'

const APPLICATIONS_BATCH_SIZE = 100

async function fetchApplications(verified, signal) {
  const applications = []
  let skip = 0
  let batch

  do {
    const params = { skip, limit: APPLICATIONS_BATCH_SIZE }
    if (verified !== 'all') {
      params.verified = verified === 'verified'
    }

    const { data } = await api.get('/applications/', { params, signal })
    batch = data
    applications.push(...batch)
    skip += batch.length
  } while (batch.length === APPLICATIONS_BATCH_SIZE)

  return applications
}

async function fetchAllPeople(signal) {
  const people = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get('/persons/', {
      params: { skip, limit: APPLICATIONS_BATCH_SIZE },
      signal,
    })
    batch = data
    people.push(...batch)
    skip += batch.length
  } while (batch.length === APPLICATIONS_BATCH_SIZE)

  return people
}

function ApplicationsPage() {
  const [applications, setApplications] = useState([])
  const [courses, setCourses] = useState([])
  const [teachers, setTeachers] = useState([])
  const [isAdmin, setIsAdmin] = useState(false)
  const [roleWarning, setRoleWarning] = useState('')
  const [teacherLoadError, setTeacherLoadError] = useState('')
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [filter, setFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)
  const [createOpen, setCreateOpen] = useState(false)
  const [selectedCourseId, setSelectedCourseId] = useState('')
  const [createError, setCreateError] = useState('')
  const [creating, setCreating] = useState(false)
  const [courseDialogOpen, setCourseDialogOpen] = useState(false)
  const [courseForm, setCourseForm] = useState({
    name: '',
    description: '',
    price: '',
    lesson_count: '',
  })
  const [courseError, setCourseError] = useState('')
  const [creatingCourse, setCreatingCourse] = useState(false)
  const [applicationToVerify, setApplicationToVerify] = useState(null)
  const [verifyError, setVerifyError] = useState('')
  const [verifying, setVerifying] = useState(false)
  const [detailOpen, setDetailOpen] = useState(false)
  const [selectedApplication, setSelectedApplication] = useState(null)
  const [selectedTeacherId, setSelectedTeacherId] = useState('')
  const [assigningTeacher, setAssigningTeacher] = useState(false)
  const [teacherAssignmentError, setTeacherAssignmentError] = useState('')
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')
  const [editMode, setEditMode] = useState(false)
  const [editForm, setEditForm] = useState({
    course_id: '',
    agreed_price: '',
    agreed_lesson_count: '',
  })
  const [editError, setEditError] = useState('')
  const [savingEdit, setSavingEdit] = useState(false)
  const detailRequestRef = useRef(null)

  const loadRegistry = useCallback(async (signal) => {
    const [applicationData, courseResponse, profileResponse] = await Promise.all([
      fetchApplications(filter, signal),
      api.get('/courses/', { params: { skip: 0, limit: 100 }, signal }),
      api.get('/auth/me', { signal }),
    ])

    setApplications(applicationData)
    setCourses(courseResponse.data)

    let requesterIsAdmin = false
    try {
      const { data: person } = await api.get(
        `/persons/${profileResponse.data.person_id}`,
        { signal },
      )
      requesterIsAdmin = person.roles?.some((role) => role.name === 'admin') ?? false
      setIsAdmin(requesterIsAdmin)
      setRoleWarning('')
    } catch (error) {
      if (signal?.aborted) return
      setIsAdmin(false)
      setRoleWarning(
        `Не удалось определить роль пользователя: ${getApiErrorMessage(error)}. Доступны только действия, разрешённые для вашей учётной записи.`,
      )
    }

    setTeacherLoadError('')
    if (!requesterIsAdmin) {
      setTeachers([])
      return
    }

    try {
      const people = await fetchAllPeople(signal)
      if (!signal?.aborted) {
        setTeachers(people.filter((person) => (
          person.roles?.some((role) => role.name === 'teacher')
        )))
      }
    } catch (error) {
      if (signal?.aborted) return
      setTeachers([])
      setTeacherLoadError(
        `Не удалось загрузить список преподавателей: ${getApiErrorMessage(error)}`,
      )
    }
  }, [filter])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadRegistry(controller.signal))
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
  }, [loadRegistry])

  useEffect(() => () => detailRequestRef.current?.abort(), [])

  const courseById = useMemo(
    () => new Map(courses.map((course) => [course.course_id, course])),
    [courses],
  )

  const filteredApplications = useMemo(() => {
    const normalizedSearch = search.trim().toLocaleLowerCase('ru')
    if (!normalizedSearch) return applications

    return applications.filter((application) => {
      const courseName = courseById.get(application.course_id)?.name ?? ''
      return [
        application.application_id,
        application.student_id,
        application.teacher_id,
        courseName,
      ].some((value) => String(value ?? '').toLocaleLowerCase('ru').includes(normalizedSearch))
    })
  }, [applications, courseById, search])

  const visibleApplications = filteredApplications.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  )

  function handleFilterChange(event) {
    setPage(0)
    setLoading(true)
    setErrorMessage('')
    setFilter(event.target.value)
  }

  async function handleCreateApplication() {
    setCreateError('')
    setCreating(true)
    try {
      const { data } = await api.post('/applications/', {
        course_id: Number(selectedCourseId),
      })
      setFilter('all')
      setApplications((current) => [data, ...current])
      setPage(0)
      setCreateOpen(false)
      setSelectedCourseId('')
    } catch (error) {
      setCreateError(getApiErrorMessage(error))
    } finally {
      setCreating(false)
    }
  }

  async function handleCreateCourse(event) {
    event.preventDefault()
    setCourseError('')

    const courseData = {
      name: courseForm.name.trim(),
      description: courseForm.description.trim(),
      price: courseForm.price,
      lesson_count: Number(courseForm.lesson_count),
    }

    if (!courseData.name || !courseData.description) {
      setCourseError('Заполните название и описание курса.')
      return
    }

    setCreatingCourse(true)
    try {
      const { data } = await api.post('/courses/', courseData)
      setCourses((current) => [...current, data])
      setCourseDialogOpen(false)
      setCourseForm({ name: '', description: '', price: '', lesson_count: '' })
    } catch (error) {
      setCourseError(getApiErrorMessage(error))
    } finally {
      setCreatingCourse(false)
    }
  }

  async function handleVerifyApplication() {
    if (!applicationToVerify) return
    setVerifyError('')
    setVerifying(true)
    try {
      const { data } = await api.patch(
        `/applications/${applicationToVerify.application_id}/verify`,
        {
          agreed_price: applicationToVerify.agreed_price,
          agreed_lesson_count: applicationToVerify.agreed_lesson_count,
        },
      )
      setApplications((current) => current.map((application) => (
        application.application_id === data.application_id ? data : application
      )))
      setApplicationToVerify(null)
    } catch (error) {
      setVerifyError(getApiErrorMessage(error))
    } finally {
      setVerifying(false)
    }
  }

  async function handleOpenApplication(application) {
    detailRequestRef.current?.abort()
    const controller = new AbortController()
    detailRequestRef.current = controller
    setSelectedApplication(application)
    setSelectedTeacherId(application.teacher_id ? String(application.teacher_id) : '')
    setDetailOpen(true)
    setDetailLoading(true)
    setDetailError('')
    setTeacherAssignmentError('')
    setEditError('')
    setEditMode(false)

    try {
      const { data } = await api.get(
        `/applications/${application.application_id}`,
        { signal: controller.signal },
      )
      if (!controller.signal.aborted) {
        setSelectedApplication(data)
        setSelectedTeacherId(data.teacher_id ? String(data.teacher_id) : '')
        setEditForm({
          course_id: String(data.course_id),
          agreed_price: String(data.agreed_price),
          agreed_lesson_count: String(data.agreed_lesson_count),
        })
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setDetailError(getApiErrorMessage(error))
      }
    } finally {
      if (!controller.signal.aborted) {
        setDetailLoading(false)
      }
    }
  }

  function closeApplicationDetails() {
    detailRequestRef.current?.abort()
    detailRequestRef.current = null
    setDetailOpen(false)
    setEditMode(false)
  }

  function startEditingApplication() {
    if (!selectedApplication) return
    setEditError('')
    setEditForm({
      course_id: String(selectedApplication.course_id),
      agreed_price: String(selectedApplication.agreed_price),
      agreed_lesson_count: String(selectedApplication.agreed_lesson_count),
    })
    setEditMode(true)
  }

  async function handleSaveApplication(event) {
    event.preventDefault()
    if (!selectedApplication) return

    setEditError('')
    setSavingEdit(true)
    try {
      const { data } = await api.patch(
        `/applications/${selectedApplication.application_id}`,
        {
          course_id: Number(editForm.course_id),
          agreed_price: editForm.agreed_price,
          agreed_lesson_count: Number(editForm.agreed_lesson_count),
        },
      )
      setSelectedApplication(data)
      setApplications((current) => current.map((application) => (
        application.application_id === data.application_id ? data : application
      )))
      setEditMode(false)
    } catch (error) {
      setEditError(getApiErrorMessage(error))
    } finally {
      setSavingEdit(false)
    }
  }

  async function handleAssignTeacher() {
    if (!selectedApplication || !selectedTeacherId) return

    setTeacherAssignmentError('')
    setAssigningTeacher(true)
    try {
      const { data } = await api.patch(
        `/applications/${selectedApplication.application_id}/assign-teacher`,
        { teacher_id: Number(selectedTeacherId) },
      )
      setSelectedApplication(data)
      setApplications((current) => current.map((application) => (
        application.application_id === data.application_id ? data : application
      )))
    } catch (error) {
      setTeacherAssignmentError(getApiErrorMessage(error))
    } finally {
      setAssigningTeacher(false)
    }
  }

  async function handleRefresh() {
    setRefreshing(true)
    setErrorMessage('')
    try {
      await loadRegistry()
    } catch (error) {
      setErrorMessage(getApiErrorMessage(error))
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <Box className="dashboard-page applications-page">
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="applications-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              УПРАВЛЕНИЕ ОБУЧЕНИЕМ
            </Typography>
            <Typography variant="h4" component="h1" className="applications-title">
              Реестр заявок
            </Typography>
            <Typography color="text.secondary">
              Просматривайте заявки и их состояние в процессе обработки.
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
            {isAdmin && (
              <Button
                variant="outlined"
                onClick={() => {
                  setCourseError('')
                  setCourseDialogOpen(true)
                }}
                startIcon={<LibraryAddRoundedIcon />}
              >
                Добавить курс
              </Button>
            )}
            <Button
              variant="contained"
              onClick={() => {
                setCreateError('')
                setCreateOpen(true)
              }}
              startIcon={<AddRoundedIcon />}
              disabled={courses.length === 0}
            >
              Новая заявка
            </Button>
          </Stack>
        </Stack>

        {errorMessage && (
          <Alert severity="error" sx={{ mt: 3 }} role="alert">
            {errorMessage}
          </Alert>
        )}
        {roleWarning && !errorMessage && (
          <Alert severity="warning" sx={{ mt: 3 }}>
            {roleWarning}
          </Alert>
        )}
        {verifyError && (
          <Alert severity="error" sx={{ mt: 3 }} role="alert">
            {verifyError}
          </Alert>
        )}
        {!loading && !errorMessage && courses.length === 0 && (
          <Alert severity="info" sx={{ mt: 3 }}>
            {isAdmin
              ? 'Курсов пока нет. Добавьте курс, чтобы создавать заявки на обучение.'
              : 'Курсов пока нет. Обратитесь к администратору, чтобы он добавил курс.'}
          </Alert>
        )}

        <Paper className="applications-panel" elevation={0}>
          <Stack
            className="applications-toolbar"
            direction={{ xs: 'column', sm: 'row' }}
            spacing={2}
          >
            <TextField
              label="Поиск"
              placeholder="Номер, курс или ID участника"
              value={search}
              onChange={(event) => {
                setSearch(event.target.value)
                setPage(0)
              }}
              size="small"
              fullWidth
            />
            <FormControl size="small" sx={{ minWidth: { sm: 190 } }}>
              <InputLabel id="application-status-label">Статус</InputLabel>
              <Select
                labelId="application-status-label"
                id="application-status"
                value={filter}
                label="Статус"
                onChange={handleFilterChange}
              >
                <MenuItem value="all">Все заявки</MenuItem>
                <MenuItem value="pending">Ожидают подтверждения</MenuItem>
                <MenuItem value="verified">Подтверждённые</MenuItem>
              </Select>
            </FormControl>
          </Stack>

          <TableContainer className="applications-table-wrap">
            <Table aria-label="Реестр заявок">
              <TableHead>
                <TableRow>
                  <TableCell>Заявка</TableCell>
                  <TableCell>Курс</TableCell>
                  <TableCell>Ученик</TableCell>
                  <TableCell>Создана</TableCell>
                  <TableCell align="right">Стоимость</TableCell>
                  <TableCell align="right">Занятий</TableCell>
                  <TableCell>Статус</TableCell>
                  <TableCell align="right">Действия</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {loading ? (
                  <TableRow>
                    <TableCell colSpan={8} align="center" sx={{ py: 7 }}>
                      <CircularProgress aria-label="Загрузка заявок" />
                    </TableCell>
                  </TableRow>
                ) : errorMessage ? (
                  <TableRow>
                    <TableCell colSpan={8} align="center" sx={{ py: 5 }}>
                      Не удалось загрузить реестр.
                    </TableCell>
                  </TableRow>
                ) : visibleApplications.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={8} align="center" sx={{ py: 6 }}>
                      {search ? 'Заявки по вашему запросу не найдены.' : 'Заявок пока нет.'}
                    </TableCell>
                  </TableRow>
                ) : visibleApplications.map((application) => (
                  <TableRow hover key={application.application_id}>
                    <TableCell>
                      <Typography fontWeight={700}>#{application.application_id}</Typography>
                    </TableCell>
                    <TableCell>
                      <Typography fontWeight={600}>
                        {courseById.get(application.course_id)?.name ?? `Курс #${application.course_id}`}
                      </Typography>
                    </TableCell>
                    <TableCell>Пользователь #{application.student_id}</TableCell>
                    <TableCell>
                      {new Date(application.created_at).toLocaleDateString('ru-RU')}
                    </TableCell>
                    <TableCell align="right">{formatCurrency(application.agreed_price)}</TableCell>
                    <TableCell align="right">{application.agreed_lesson_count}</TableCell>
                    <TableCell>
                      <Chip
                        size="small"
                        label={application.verified ? 'Подтверждена' : 'Ожидает'}
                        color={application.verified ? 'success' : 'warning'}
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                      <Stack direction="row" spacing={0.5} justifyContent="flex-end">
                        <Button
                          size="small"
                          startIcon={<VisibilityOutlinedIcon />}
                          onClick={() => handleOpenApplication(application)}
                        >
                          Просмотр
                        </Button>
                        {isAdmin && !application.verified && (
                          <Button
                            size="small"
                            onClick={() => {
                              setVerifyError('')
                              setApplicationToVerify(application)
                            }}
                          >
                            Подтвердить
                          </Button>
                        )}
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
          <TablePagination
            component="div"
            count={filteredApplications.length}
            page={page}
            onPageChange={(_, nextPage) => setPage(nextPage)}
            rowsPerPage={rowsPerPage}
            onRowsPerPageChange={(event) => {
              setRowsPerPage(Number(event.target.value))
              setPage(0)
            }}
            rowsPerPageOptions={[10, 25, 50]}
            labelRowsPerPage="Строк на странице:"
            labelDisplayedRows={({ from, to, count }) => `${from}–${to} из ${count}`}
          />
        </Paper>
      </Container>

      <Dialog
        open={detailOpen}
        onClose={() => !savingEdit && closeApplicationDetails()}
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>
          Заявка{selectedApplication ? ` #${selectedApplication.application_id}` : ''}
        </DialogTitle>
        <DialogContent dividers>
          {detailLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 5 }}>
              <CircularProgress aria-label="Загрузка заявки" />
            </Box>
          ) : detailError ? (
            <Alert severity="error" role="alert">{detailError}</Alert>
          ) : selectedApplication && editMode ? (
            <Box component="form" id="application-edit-form" onSubmit={handleSaveApplication}>
              {editError && (
                <Alert severity="error" sx={{ mb: 2 }} role="alert">
                  {editError}
                </Alert>
              )}
              <Stack spacing={2} sx={{ pt: 1 }}>
                <FormControl fullWidth required>
                  <InputLabel id="edit-application-course-label">Курс</InputLabel>
                  <Select
                    labelId="edit-application-course-label"
                    value={editForm.course_id}
                    label="Курс"
                    onChange={(event) => setEditForm((current) => ({
                      ...current,
                      course_id: event.target.value,
                    }))}
                  >
                    {!courseById.has(selectedApplication.course_id) && (
                      <MenuItem value={String(selectedApplication.course_id)}>
                        Курс #{selectedApplication.course_id}
                      </MenuItem>
                    )}
                    {courses.map((course) => (
                      <MenuItem key={course.course_id} value={String(course.course_id)}>
                        {course.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                <TextField
                  label="Согласованная стоимость, ₽"
                  type="number"
                  value={editForm.agreed_price}
                  onChange={(event) => setEditForm((current) => ({
                    ...current,
                    agreed_price: event.target.value,
                  }))}
                  inputProps={{ min: 0, step: 0.01 }}
                  required
                  fullWidth
                />
                <TextField
                  label="Количество занятий"
                  type="number"
                  value={editForm.agreed_lesson_count}
                  onChange={(event) => setEditForm((current) => ({
                    ...current,
                    agreed_lesson_count: event.target.value,
                  }))}
                  inputProps={{ min: 0, step: 1 }}
                  required
                  fullWidth
                />
              </Stack>
            </Box>
          ) : selectedApplication ? (
            <Stack spacing={2} sx={{ py: 1 }}>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Typography color="text.secondary">Статус</Typography>
                <Chip
                  size="small"
                  label={selectedApplication.verified ? 'Подтверждена' : 'Ожидает подтверждения'}
                  color={selectedApplication.verified ? 'success' : 'warning'}
                  variant="outlined"
                />
              </Stack>
              <Box>
                <Typography variant="body2" color="text.secondary">Курс</Typography>
                <Typography fontWeight={600}>
                  {courseById.get(selectedApplication.course_id)?.name
                    ?? `Курс #${selectedApplication.course_id}`}
                </Typography>
                {courseById.get(selectedApplication.course_id)?.description && (
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                    {courseById.get(selectedApplication.course_id).description}
                  </Typography>
                )}
              </Box>
              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3}>
                <Box>
                  <Typography variant="body2" color="text.secondary">Ученик</Typography>
                  <Typography>Пользователь #{selectedApplication.student_id}</Typography>
                </Box>
                <Box>
                  <Typography variant="body2" color="text.secondary">Преподаватель</Typography>
                  <Typography>
                    {selectedApplication.teacher_id
                      ? teachers.find((teacher) => (
                        teacher.person_id === selectedApplication.teacher_id
                      ))?.full_name ?? `Пользователь #${selectedApplication.teacher_id}`
                      : 'Не назначен'}
                  </Typography>
                </Box>
                <Box>
                  <Typography variant="body2" color="text.secondary">Администратор</Typography>
                  <Typography>
                    {selectedApplication.admin_id
                      ? `Пользователь #${selectedApplication.admin_id}`
                      : 'Не назначен'}
                  </Typography>
                </Box>
              </Stack>
              {isAdmin && (
                <Box>
                  <Typography variant="subtitle2" fontWeight={700} sx={{ mb: 1 }}>
                    Назначение преподавателя
                  </Typography>
                  {teacherLoadError ? (
                    <Alert severity="error" sx={{ mb: 1 }} role="alert">
                      {teacherLoadError}
                    </Alert>
                  ) : teachers.length === 0 ? (
                    <Alert severity="info" sx={{ mb: 1 }}>
                      В системе пока нет пользователей с ролью преподавателя.
                    </Alert>
                  ) : null}
                  {teacherAssignmentError && (
                    <Alert severity="error" sx={{ mb: 1 }} role="alert">
                      {teacherAssignmentError}
                    </Alert>
                  )}
                  <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
                    <FormControl fullWidth>
                      <InputLabel id="assign-application-teacher-label">
                        Преподаватель
                      </InputLabel>
                      <Select
                        labelId="assign-application-teacher-label"
                        label="Преподаватель"
                        value={selectedTeacherId}
                        onChange={(event) => setSelectedTeacherId(event.target.value)}
                        disabled={!teachers.length || Boolean(teacherLoadError) || assigningTeacher}
                      >
                        {teachers.map((teacher) => (
                          <MenuItem
                            key={teacher.person_id}
                            value={String(teacher.person_id)}
                          >
                            {teacher.full_name}
                          </MenuItem>
                        ))}
                      </Select>
                    </FormControl>
                    <Button
                      variant="contained"
                      onClick={handleAssignTeacher}
                      disabled={
                        !selectedTeacherId
                        || selectedTeacherId === String(selectedApplication.teacher_id ?? '')
                        || assigningTeacher
                        || Boolean(teacherLoadError)
                      }
                      sx={{ flexShrink: 0 }}
                    >
                      {assigningTeacher
                        ? 'Сохранение...'
                        : selectedApplication.teacher_id
                          ? 'Сменить преподавателя'
                          : 'Назначить преподавателя'}
                    </Button>
                  </Stack>
                </Box>
              )}
              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3}>
                <Box>
                  <Typography variant="body2" color="text.secondary">Стоимость</Typography>
                  <Typography>{formatCurrency(selectedApplication.agreed_price)}</Typography>
                </Box>
                <Box>
                  <Typography variant="body2" color="text.secondary">Количество занятий</Typography>
                  <Typography>{selectedApplication.agreed_lesson_count}</Typography>
                </Box>
                <Box>
                  <Typography variant="body2" color="text.secondary">Дата создания</Typography>
                  <Typography>
                    {new Date(selectedApplication.created_at).toLocaleString('ru-RU')}
                  </Typography>
                </Box>
              </Stack>
              {isAdmin && selectedApplication.verified && (
                <Alert severity="info">
                  Подтверждённые заявки нельзя редактировать.
                </Alert>
              )}
            </Stack>
          ) : null}
        </DialogContent>
        <DialogActions sx={{ px: 3, py: 2 }}>
          {editMode ? (
            <>
              <Button onClick={() => setEditMode(false)} disabled={savingEdit}>
                Отмена
              </Button>
              <Button
                type="submit"
                form="application-edit-form"
                variant="contained"
                disabled={savingEdit}
              >
                {savingEdit ? 'Сохранение...' : 'Сохранить'}
              </Button>
            </>
          ) : (
            <>
              {isAdmin && selectedApplication && !selectedApplication.verified && !detailLoading && !detailError && (
                <Button
                  onClick={startEditingApplication}
                  startIcon={<EditOutlinedIcon />}
                >
                  Редактировать
                </Button>
              )}
              <Button onClick={closeApplicationDetails}>Закрыть</Button>
            </>
          )}
        </DialogActions>
      </Dialog>

      <Dialog
        open={courseDialogOpen}
        onClose={() => !creatingCourse && setCourseDialogOpen(false)}
        fullWidth
        maxWidth="sm"
      >
        <Box component="form" onSubmit={handleCreateCourse}>
          <DialogTitle>Добавить курс</DialogTitle>
          <DialogContent>
            <DialogContentText sx={{ mb: 2 }}>
              Укажите название, описание, стоимость и количество занятий.
            </DialogContentText>
            {courseError && (
              <Alert severity="error" sx={{ mb: 2 }} role="alert">
                {courseError}
              </Alert>
            )}
            <Stack spacing={2} sx={{ pt: 1 }}>
              <TextField
                label="Название курса"
                value={courseForm.name}
                onChange={(event) => setCourseForm((current) => ({
                  ...current,
                  name: event.target.value,
                }))}
                inputProps={{ maxLength: 150 }}
                required
                fullWidth
              />
              <TextField
                label="Описание"
                value={courseForm.description}
                onChange={(event) => setCourseForm((current) => ({
                  ...current,
                  description: event.target.value,
                }))}
                multiline
                minRows={3}
                required
                fullWidth
              />
              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
                <TextField
                  label="Стоимость, ₽"
                  type="number"
                  value={courseForm.price}
                  onChange={(event) => setCourseForm((current) => ({
                    ...current,
                    price: event.target.value,
                  }))}
                  inputProps={{ min: 0.01, step: 0.01 }}
                  required
                  fullWidth
                />
                <TextField
                  label="Количество занятий"
                  type="number"
                  value={courseForm.lesson_count}
                  onChange={(event) => setCourseForm((current) => ({
                    ...current,
                    lesson_count: event.target.value,
                  }))}
                  inputProps={{ min: 1, step: 1 }}
                  required
                  fullWidth
                />
              </Stack>
            </Stack>
          </DialogContent>
          <DialogActions sx={{ px: 3, pb: 2.5 }}>
            <Button
              onClick={() => setCourseDialogOpen(false)}
              disabled={creatingCourse}
            >
              Отмена
            </Button>
            <Button
              type="submit"
              variant="contained"
              disabled={creatingCourse}
            >
              {creatingCourse ? 'Добавление...' : 'Добавить курс'}
            </Button>
          </DialogActions>
        </Box>
      </Dialog>

      <Dialog
        open={createOpen}
        onClose={() => !creating && setCreateOpen(false)}
        fullWidth
        maxWidth="xs"
      >
        <DialogTitle>Новая заявка на обучение</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ mb: 2 }}>
            Выберите курс. Заявка будет создана для текущей учётной записи.
          </DialogContentText>
          {createError && <Alert severity="error" sx={{ mb: 2 }}>{createError}</Alert>}
          <FormControl fullWidth>
            <InputLabel id="course-select-label">Курс</InputLabel>
            <Select
              labelId="course-select-label"
              value={selectedCourseId}
              label="Курс"
              onChange={(event) => setSelectedCourseId(event.target.value)}
            >
              {courses.map((course) => (
                <MenuItem key={course.course_id} value={String(course.course_id)}>
                  {course.name} — {formatCurrency(course.price)}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={() => setCreateOpen(false)} disabled={creating}>Отмена</Button>
          <Button
            variant="contained"
            onClick={handleCreateApplication}
            disabled={creating || !selectedCourseId}
          >
            {creating ? 'Создание...' : 'Отправить заявку'}
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog
        open={Boolean(applicationToVerify)}
        onClose={() => !verifying && setApplicationToVerify(null)}
        fullWidth
        maxWidth="xs"
      >
        <DialogTitle>Подтвердить заявку</DialogTitle>
        <DialogContent>
          {verifyError && <Alert severity="error" sx={{ mb: 2 }}>{verifyError}</Alert>}
          <DialogContentText>
            Подтвердить заявку #{applicationToVerify?.application_id} на{' '}
            {applicationToVerify && formatCurrency(applicationToVerify.agreed_price)} и{' '}
            {applicationToVerify?.agreed_lesson_count} занятий?
          </DialogContentText>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={() => setApplicationToVerify(null)} disabled={verifying}>
            Отмена
          </Button>
          <Button
            variant="contained"
            onClick={handleVerifyApplication}
            disabled={verifying || !applicationToVerify?.agreed_lesson_count}
          >
            {verifying ? 'Подтверждение...' : 'Подтвердить'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

export default ApplicationsPage
