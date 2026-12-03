import {
  Chip,
  IconButton,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Typography,
} from '@mui/material'
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined'

function formatDateTime(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function ProcessTable({ processes, onSelect }) {
  return (
    <TableContainer component={Paper} className="process-table-container" elevation={0}>
      <Table aria-label="Реестр экземпляров процессов">
        <TableHead>
          <TableRow>
            <TableCell>Процесс</TableCell>
            <TableCell>Шаблон</TableCell>
            <TableCell>Заявка</TableCell>
            <TableCell>Текущее состояние</TableCell>
            <TableCell>Создан</TableCell>
            <TableCell align="right">Карточка</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {processes.map((process) => (
            <TableRow key={process.process_id} hover>
              <TableCell>
                <Typography fontWeight={700}>#{process.process_id}</Typography>
              </TableCell>
              <TableCell>
                <Typography>{process.type_process_name}</Typography>
                <Typography variant="caption" color="text.secondary">
                  Шаблон #{process.type_process_id}
                </Typography>
              </TableCell>
              <TableCell>#{process.application_id}</TableCell>
              <TableCell>
                <Chip
                  size="small"
                  label={process.current_state.name}
                  color={process.current_state.ending_flag ? 'success' : 'primary'}
                  variant={process.current_state.ending_flag ? 'filled' : 'outlined'}
                />
              </TableCell>
              <TableCell>{formatDateTime(process.created_at)}</TableCell>
              <TableCell align="right">
                <Tooltip title="Открыть карточку процесса">
                  <IconButton
                    aria-label={`Открыть процесс ${process.process_id}`}
                    onClick={() => onSelect(process)}
                    color="primary"
                  >
                    <VisibilityOutlinedIcon />
                  </IconButton>
                </Tooltip>
              </TableCell>
            </TableRow>
          ))}
          {!processes.length && (
            <TableRow>
              <TableCell colSpan={6} align="center" sx={{ py: 5 }}>
                <Typography color="text.secondary">
                  Процессы не найдены.
                </Typography>
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>
    </TableContainer>
  )
}

export default ProcessTable
