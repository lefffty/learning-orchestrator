import {
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import DeleteOutlineRoundedIcon from '@mui/icons-material/DeleteOutlineRounded'
import EditOutlinedIcon from '@mui/icons-material/EditOutlined'

function RoleTable({ roles, assignedCounts, onEdit, onDelete }) {
  return (
    <Paper className="users-panel" elevation={0}>
      <TableContainer className="users-table-wrap">
        <Table aria-label="Роли системы">
          <TableHead>
            <TableRow>
              <TableCell>Роль</TableCell>
              <TableCell>Пользователей</TableCell>
              <TableCell align="right">Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {roles.length === 0 ? (
              <TableRow>
                <TableCell colSpan={3} align="center" sx={{ py: 6 }}>
                  Ролей пока нет.
                </TableCell>
              </TableRow>
            ) : roles.map((role) => (
              <TableRow hover key={role.role_id}>
                <TableCell>
                  <Typography fontWeight={700}>{role.name}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    ID: {role.role_id}
                  </Typography>
                </TableCell>
                <TableCell>{assignedCounts.get(role.role_id) ?? 0}</TableCell>
                <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                  <Button
                    size="small"
                    startIcon={<EditOutlinedIcon />}
                    onClick={() => onEdit(role)}
                  >
                    Изменить
                  </Button>
                  <Button
                    size="small"
                    color="error"
                    startIcon={<DeleteOutlineRoundedIcon />}
                    onClick={() => onDelete(role)}
                    disabled={role.name === 'admin'}
                  >
                    Удалить
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  )
}

export default RoleTable
