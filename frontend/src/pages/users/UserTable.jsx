import { useMemo, useState } from 'react'
import {
  Button,
  Chip,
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
  Typography,
} from '@mui/material'
import EditOutlinedIcon from '@mui/icons-material/EditOutlined'
import ManageAccountsOutlinedIcon from '@mui/icons-material/ManageAccountsOutlined'

function UserTable({ users, onEdit, onManageRoles }) {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)

  const filteredUsers = useMemo(() => {
    const query = search.trim().toLocaleLowerCase('ru')
    if (!query) return users

    return users.filter((user) => [
      user.person_id,
      user.full_name,
      user.email,
      user.phone,
      user.specialization,
      ...(user.roles ?? []).map((role) => role.name),
    ].some((value) => String(value ?? '').toLocaleLowerCase('ru').includes(query)))
  }, [search, users])

  const visibleUsers = filteredUsers.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  )

  return (
    <Paper className="users-panel" elevation={0}>
      <Stack className="users-toolbar" direction="row">
        <TextField
          label="Поиск пользователей"
          placeholder="Имя, почта, телефон или роль"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(0)
          }}
          size="small"
          fullWidth
        />
      </Stack>
      <TableContainer className="users-table-wrap">
        <Table aria-label="Пользователи системы">
          <TableHead>
            <TableRow>
              <TableCell>Пользователь</TableCell>
              <TableCell>Контакты</TableCell>
              <TableCell>Специализация</TableCell>
              <TableCell>Роли</TableCell>
              <TableCell align="right">Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {visibleUsers.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} align="center" sx={{ py: 6 }}>
                  {search ? 'Пользователи не найдены.' : 'Пользователей пока нет.'}
                </TableCell>
              </TableRow>
            ) : visibleUsers.map((user) => (
              <TableRow hover key={user.person_id}>
                <TableCell>
                  <Typography fontWeight={700}>{user.full_name}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    ID: {user.person_id}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2">{user.email}</Typography>
                  <Typography variant="body2" color="text.secondary">{user.phone}</Typography>
                </TableCell>
                <TableCell>{user.specialization || '—'}</TableCell>
                <TableCell>
                  <Stack direction="row" spacing={0.75} useFlexGap flexWrap="wrap">
                    {(user.roles ?? []).length > 0
                      ? user.roles.map((role) => (
                        <Chip key={role.role_id} label={role.name} size="small" variant="outlined" />
                      ))
                      : <Typography variant="body2" color="text.secondary">Роли не назначены</Typography>}
                  </Stack>
                </TableCell>
                <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                  <Button
                    size="small"
                    startIcon={<EditOutlinedIcon />}
                    onClick={() => onEdit(user)}
                  >
                    Изменить
                  </Button>
                  <Button
                    size="small"
                    startIcon={<ManageAccountsOutlinedIcon />}
                    onClick={() => onManageRoles(user)}
                  >
                    Роли
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
      <TablePagination
        component="div"
        count={filteredUsers.length}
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
  )
}

export default UserTable
