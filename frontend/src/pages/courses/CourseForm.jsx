import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
} from '@mui/material'

function CourseForm({
  open,
  course,
  value,
  onChange,
  onSubmit,
  onClose,
  error,
  saving,
}) {
  const isEditing = Boolean(course)

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>{isEditing ? 'Редактировать курс' : 'Новый курс'}</DialogTitle>
        <DialogContent>
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <Stack spacing={2} sx={{ pt: 1 }}>
            <TextField
              label="Название курса"
              value={value.name}
              onChange={(event) => onChange('name', event.target.value)}
              slotProps={{ htmlInput: { maxLength: 150 } }}
              required
              fullWidth
              autoFocus
            />
            <TextField
              label="Описание"
              value={value.description}
              onChange={(event) => onChange('description', event.target.value)}
              multiline
              minRows={3}
              required
              fullWidth
            />
            <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
              <TextField
                label="Стоимость, ₽"
                type="number"
                value={value.price}
                onChange={(event) => onChange('price', event.target.value)}
                slotProps={{ htmlInput: { min: 0.01, step: 0.01 } }}
                required
                fullWidth
              />
              <TextField
                label="Количество занятий"
                type="number"
                value={value.lesson_count}
                onChange={(event) => onChange('lesson_count', event.target.value)}
                slotProps={{ htmlInput: { min: 1, step: 1 } }}
                required
                fullWidth
              />
            </Stack>
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>Отмена</Button>
          <Button type="submit" variant="contained" disabled={saving}>
            {saving ? 'Сохранение...' : 'Сохранить'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default CourseForm
