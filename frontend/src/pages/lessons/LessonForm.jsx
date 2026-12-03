import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
} from '@mui/material'

function LessonForm({
  open,
  onClose,
  onSubmit,
  applications,
  courses,
  value,
  onChange,
  error,
  saving,
}) {
  const courseById = new Map(courses.map((course) => [course.course_id, course]))

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>Запланировать занятие</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ mb: 2 }}>
            Занятие можно запланировать только по подтверждённой заявке, к которой у вас есть доступ.
          </DialogContentText>
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <Stack spacing={2} sx={{ pt: 1 }}>
            <FormControl fullWidth required>
              <InputLabel id="lesson-application-label">Заявка / курс</InputLabel>
              <Select
                labelId="lesson-application-label"
                value={value.application_id}
                label="Заявка / курс"
                onChange={(event) => onChange('application_id', event.target.value)}
              >
                {applications.map((application) => (
                  <MenuItem
                    key={application.application_id}
                    value={String(application.application_id)}
                  >
                    {courseById.get(application.course_id)?.name
                      ?? `Курс #${application.course_id}`}
                    {' — заявка #'}
                    {application.application_id}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <TextField
              label="Дата и время"
              type="datetime-local"
              value={value.scheduled_at}
              onChange={(event) => onChange('scheduled_at', event.target.value)}
              InputLabelProps={{ shrink: true }}
              required
              fullWidth
            />
            <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
              <FormControl fullWidth required>
                <InputLabel id="lesson-type-label">Тип занятия</InputLabel>
                <Select
                  labelId="lesson-type-label"
                  value={value.lesson_type}
                  label="Тип занятия"
                  onChange={(event) => onChange('lesson_type', event.target.value)}
                >
                  <MenuItem value="trial">Пробное</MenuItem>
                  <MenuItem value="regular">Основное</MenuItem>
                </Select>
              </FormControl>
              <TextField
                label="Номер занятия"
                type="number"
                value={value.lesson_number}
                onChange={(event) => onChange('lesson_number', event.target.value)}
                inputProps={{ min: 1, step: 1 }}
                required
                fullWidth
              />
            </Stack>
            <TextField
              label="Тема занятия"
              value={value.topic}
              onChange={(event) => onChange('topic', event.target.value)}
              inputProps={{ maxLength: 200 }}
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>Отмена</Button>
          <Button type="submit" variant="contained" disabled={saving || applications.length === 0}>
            {saving ? 'Сохранение...' : 'Запланировать'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default LessonForm
