import {
  Alert,
  Chip,
  Paper,
  Stack,
  Typography,
} from '@mui/material'
import DecisionActions from './DecisionActions.jsx'

function formatDateTime(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function ProcessDetails({ process, actions, onExecute }) {
  const currentState = process.current_state

  return (
    <Paper className="process-details-card" elevation={0}>
      <Stack spacing={2.5}>
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'flex-start', sm: 'center' }}
          spacing={1}
        >
          <div>
            <Typography variant="overline" color="primary.main">
              КАРТОЧКА ЭКЗЕМПЛЯРА
            </Typography>
            <Typography variant="h5" component="h2" fontWeight={700}>
              Процесс #{process.process_id}
            </Typography>
          </div>
          {currentState && (
            <Chip
              label={currentState.ending_flag ? 'Завершён' : 'В работе'}
              color={currentState.ending_flag ? 'success' : 'primary'}
            />
          )}
        </Stack>

        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={{ xs: 1.5, sm: 4 }}>
          <div>
            <Typography variant="caption" color="text.secondary">Шаблон процесса</Typography>
            <Typography fontWeight={600}>
              {process.type_process_name || `Шаблон #${process.type_process_id}`}
            </Typography>
          </div>
          <div>
            <Typography variant="caption" color="text.secondary">Заявка</Typography>
            <Typography fontWeight={600}>#{process.application_id}</Typography>
          </div>
          <div>
            <Typography variant="caption" color="text.secondary">Создан</Typography>
            <Typography fontWeight={600}>{formatDateTime(process.created_at)}</Typography>
          </div>
        </Stack>

        {currentState ? (
          <Alert severity={currentState.ending_flag ? 'success' : 'info'}>
            Текущее состояние: <strong>{currentState.name}</strong>
            {currentState.short_name ? ` (${currentState.short_name})` : ''}
          </Alert>
        ) : (
          <Alert severity="warning">
            Для процесса не удалось определить текущее состояние.
          </Alert>
        )}

        <DecisionActions
          actions={actions}
          isFinished={Boolean(currentState?.ending_flag)}
          onExecute={onExecute}
        />
      </Stack>
    </Paper>
  )
}

export default ProcessDetails
