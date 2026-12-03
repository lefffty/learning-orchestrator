import { useMemo, useState } from 'react'
import {
  Box,
  Button,
  Chip,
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
import FactCheckOutlinedIcon from '@mui/icons-material/FactCheckOutlined'
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined'

function formatLessonType(type) {
  const labels = {
    trial: 'Пробное',
    regular: 'Основное',
    individual: 'Индивидуальное',
    group: 'Групповое',
  }
  return labels[type] ?? type
}

function formatLessonStatus(status) {
  if (status === 'completed') return 'Завершено'
  if (status === 'scheduled') return 'Запланировано'
  return status
}

function LessonTable({
  lessons,
  applications,
  courses,
  currentUserId,
  isAdmin,
  onComplete,
  onViewResult,
}) {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)

  const applicationById = useMemo(
    () => new Map(applications.map((application) => [application.application_id, application])),
    [applications],
  )
  const courseById = useMemo(
    () => new Map(courses.map((course) => [course.course_id, course])),
    [courses],
  )

  const filteredLessons = useMemo(() => {
    const query = search.trim().toLocaleLowerCase('ru')
    return lessons.filter((lesson) => {
      if (statusFilter !== 'all' && lesson.status !== statusFilter) return false
      if (!query) return true

      const application = applicationById.get(lesson.application_id)
      const courseName = courseById.get(application?.course_id)?.name ?? ''
      return [
        lesson.lesson_id,
        lesson.application_id,
        lesson.lesson_number,
        lesson.topic,
        courseName,
      ].some((value) => String(value ?? '').toLocaleLowerCase('ru').includes(query))
    })
  }, [applicationById, courseById, lessons, search, statusFilter])

  const visibleLessons = filteredLessons.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  )

  return (
    <Paper className="lessons-panel" elevation={0}>
      <Stack
        className="lessons-toolbar"
        direction={{ xs: 'column', sm: 'row' }}
        spacing={2}
      >
        <TextField
          label="Поиск"
          placeholder="Номер, заявка, тема или курс"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(0)
          }}
          size="small"
          fullWidth
        />
        <FormControl size="small" sx={{ minWidth: { sm: 200 } }}>
          <InputLabel id="lesson-status-label">Статус занятия</InputLabel>
          <Select
            labelId="lesson-status-label"
            value={statusFilter}
            label="Статус занятия"
            onChange={(event) => {
              setStatusFilter(event.target.value)
              setPage(0)
            }}
          >
            <MenuItem value="all">Все занятия</MenuItem>
            <MenuItem value="scheduled">Запланированные</MenuItem>
            <MenuItem value="completed">Завершённые</MenuItem>
          </Select>
        </FormControl>
      </Stack>

      <TableContainer className="lessons-table-wrap">
        <Table aria-label="Список занятий">
          <TableHead>
            <TableRow>
              <TableCell>Занятие</TableCell>
              <TableCell>Курс и заявка</TableCell>
              <TableCell>Дата и время</TableCell>
              <TableCell>Тип</TableCell>
              <TableCell>Тема</TableCell>
              <TableCell>Статус</TableCell>
              <TableCell align="right">Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {visibleLessons.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} align="center" sx={{ py: 6 }}>
                  {search || statusFilter !== 'all'
                    ? 'Занятия по выбранным условиям не найдены.'
                    : 'Занятий пока нет.'}
                </TableCell>
              </TableRow>
            ) : visibleLessons.map((lesson) => {
              const application = applicationById.get(lesson.application_id)
              const course = courseById.get(application?.course_id)
              const canComplete = isAdmin
                || (currentUserId !== null && application?.teacher_id === currentUserId)
              const completed = lesson.status === 'completed'

              return (
                <TableRow hover key={lesson.lesson_id}>
                  <TableCell>
                    <Typography fontWeight={700}>#{lesson.lesson_id}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      № {lesson.lesson_number}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography fontWeight={600}>
                      {course?.name ?? `Заявка #${lesson.application_id}`}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      Заявка #{lesson.application_id}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    {new Date(lesson.scheduled_at).toLocaleString('ru-RU')}
                  </TableCell>
                  <TableCell>{formatLessonType(lesson.lesson_type)}</TableCell>
                  <TableCell>
                    {lesson.topic || <Typography variant="body2" color="text.secondary">—</Typography>}
                  </TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={formatLessonStatus(lesson.status)}
                      color={completed ? 'success' : 'info'}
                      variant="outlined"
                    />
                  </TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    {canComplete && !completed ? (
                      <Button
                        size="small"
                        startIcon={<FactCheckOutlinedIcon />}
                        onClick={() => onComplete(lesson)}
                      >
                        Завершить
                      </Button>
                    ) : (
                      <Button
                        size="small"
                        startIcon={<VisibilityOutlinedIcon />}
                        onClick={() => onViewResult(lesson)}
                      >
                        Результат
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
      </TableContainer>
      <TablePagination
        component="div"
        count={filteredLessons.length}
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
      {lessons.length > 0 && (
        <Box className="lessons-summary">
          <Typography variant="body2" color="text.secondary">
            Всего занятий: {lessons.length}
          </Typography>
        </Box>
      )}
    </Paper>
  )
}

export default LessonTable
