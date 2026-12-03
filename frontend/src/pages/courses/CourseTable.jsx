import { useMemo, useState } from 'react'
import {
  Box,
  IconButton,
  Paper,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material'
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded'
import EditOutlinedIcon from '@mui/icons-material/EditOutlined'
import formatCurrency from '../../utils/formatCurrency.js'

function CourseTable({ courses, canManage, onEdit, onDelete }) {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)

  const filteredCourses = useMemo(() => {
    const query = search.trim().toLocaleLowerCase('ru')
    if (!query) return courses
    return courses.filter((course) => [
      course.course_id,
      course.name,
      course.description,
      course.lesson_count,
      course.price,
    ].some((value) => String(value ?? '').toLocaleLowerCase('ru').includes(query)))
  }, [courses, search])

  const visibleCourses = filteredCourses.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  )

  return (
    <Paper className="courses-panel" elevation={0}>
      <Stack className="courses-toolbar">
        <TextField
          label="Поиск курсов"
          placeholder="Название, описание или ID"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(0)
          }}
          size="small"
          fullWidth
        />
      </Stack>
      <TableContainer className="courses-table-wrap">
        <Table aria-label="Список курсов">
          <TableHead>
            <TableRow>
              <TableCell>Курс</TableCell>
              <TableCell>Описание</TableCell>
              <TableCell>Стоимость</TableCell>
              <TableCell>Занятия</TableCell>
              {canManage && <TableCell align="right">Действия</TableCell>}
            </TableRow>
          </TableHead>
          <TableBody>
            {visibleCourses.length ? visibleCourses.map((course) => (
              <TableRow hover key={course.course_id}>
                <TableCell>
                  <Typography fontWeight={700}>{course.name}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    Курс #{course.course_id}
                  </Typography>
                </TableCell>
                <TableCell className="course-description-cell">
                  {course.description}
                </TableCell>
                <TableCell>{formatCurrency(course.price)}</TableCell>
                <TableCell>{course.lesson_count}</TableCell>
                {canManage && (
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    <Tooltip title={`Редактировать курс ${course.name}`}>
                      <IconButton
                        aria-label={`Редактировать курс ${course.name}`}
                        onClick={() => onEdit(course)}
                        color="primary"
                      >
                        <EditOutlinedIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title={`Удалить курс ${course.name}`}>
                      <IconButton
                        aria-label={`Удалить курс ${course.name}`}
                        onClick={() => onDelete(course)}
                        color="error"
                      >
                        <DeleteOutlineRoundedIcon />
                      </IconButton>
                    </Tooltip>
                  </TableCell>
                )}
              </TableRow>
            )) : (
              <TableRow>
                <TableCell colSpan={canManage ? 5 : 4} align="center" sx={{ py: 6 }}>
                  <Typography color="text.secondary">
                    {search ? 'Курсы по запросу не найдены.' : 'Курсов пока нет.'}
                  </Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
      <Box className="courses-pagination">
        <TablePagination
          component="div"
          count={filteredCourses.length}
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
      </Box>
    </Paper>
  )
}

export default CourseTable
