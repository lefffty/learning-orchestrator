import {
  Box,
  Paper,
  Stack,
  Typography,
} from '@mui/material'
import CheckCircleOutlineRoundedIcon from '@mui/icons-material/CheckCircleOutlineRounded'
import PlayCircleOutlineRoundedIcon from '@mui/icons-material/PlayCircleOutlineRounded'

function formatDateTime(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function ProcessTrajectory({ createdAt, trajectory }) {
  return (
    <Paper className="process-trajectory-card" elevation={0}>
      <Stack spacing={2}>
        <Box>
          <Typography variant="h6" component="h2" fontWeight={700}>
            История переходов
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Последовательность выполненных решений и смены состояний.
          </Typography>
        </Box>

        <Box className="process-timeline">
          <Box className="process-timeline-item">
            <Box className="process-timeline-icon process-timeline-start">
              <PlayCircleOutlineRoundedIcon fontSize="small" />
            </Box>
            <Box className="process-timeline-content">
              <Typography fontWeight={700}>Процесс запущен</Typography>
              <Typography variant="body2" color="text.secondary">
                {formatDateTime(createdAt)}
              </Typography>
            </Box>
          </Box>
          {trajectory.map((entry) => (
            <Box className="process-timeline-item" key={entry.trajectory_id}>
              <Box className="process-timeline-icon">
                <CheckCircleOutlineRoundedIcon fontSize="small" />
              </Box>
              <Box className="process-timeline-content">
                <Typography fontWeight={700}>
                  {entry.decision_name || `Решение #${entry.decision_id}`}
                  {' → '}
                  {entry.state_name}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {formatDateTime(entry.entered_at)}
                  {entry.person_name ? ` · ${entry.person_name}` : ` · Пользователь #${entry.person_id}`}
                </Typography>
              </Box>
            </Box>
          ))}
          {!trajectory.length && (
            <Typography variant="body2" color="text.secondary" sx={{ pl: 5.5, pb: 1 }}>
              Переходов ещё не было.
            </Typography>
          )}
        </Box>
      </Stack>
    </Paper>
  )
}

export default ProcessTrajectory
