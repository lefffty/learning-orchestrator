import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
  Typography,
} from '@mui/material'

function LessonResultForm({
  open,
  onClose,
  onSubmit,
  lesson,
  readOnly,
  value,
  onChange,
  error,
  saving,
}) {
  const title = readOnly
    ? `Результат занятия #${lesson?.lesson_id ?? ''}`
    : `Завершение занятия #${lesson?.lesson_id ?? ''}`

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>{title}</DialogTitle>
        <DialogContent>
          {lesson && (
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Заявка #{lesson.application_id} · занятие № {lesson.lesson_number}
              {lesson.topic ? ` · ${lesson.topic}` : ''}
            </Typography>
          )}
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <Stack spacing={2} sx={{ pt: 1 }}>
            <TextField
              label="Результат занятия"
              value={value.result}
              onChange={(event) => onChange('result', event.target.value)}
              multiline
              minRows={3}
              required={!readOnly}
              disabled={readOnly}
              fullWidth
            />
            <TextField
              label="Оценка уровня"
              value={value.level_assessment}
              onChange={(event) => onChange('level_assessment', event.target.value)}
              inputProps={{ maxLength: 100 }}
              disabled={readOnly}
              fullWidth
            />
            <TextField
              label="Рекомендации"
              value={value.recommendations}
              onChange={(event) => onChange('recommendations', event.target.value)}
              multiline
              minRows={3}
              disabled={readOnly}
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>
            {readOnly ? 'Закрыть' : 'Отмена'}
          </Button>
          {!readOnly && (
            <Button type="submit" variant="contained" disabled={saving}>
              {saving ? 'Сохранение...' : 'Завершить занятие'}
            </Button>
          )}
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default LessonResultForm
