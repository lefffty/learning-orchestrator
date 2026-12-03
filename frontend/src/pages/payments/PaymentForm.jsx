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
import formatCurrency from '../../utils/formatCurrency.js'

function PaymentForm({
  open,
  applications,
  applicationId,
  onApplicationChange,
  onSubmit,
  onClose,
  error,
  saving,
}) {
  const selectedApplication = applications.find(
    (application) => String(application.application_id) === applicationId,
  )

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="sm"
    >
      <form onSubmit={onSubmit}>
        <DialogTitle>Создать платёж</DialogTitle>
        <DialogContent>
          <DialogContentText sx={{ mb: 2 }}>
            Платёж создаётся для подтверждённой заявки. Сумма берётся из согласованной стоимости.
          </DialogContentText>
          {error && <Alert severity="error" sx={{ mb: 2 }} role="alert">{error}</Alert>}
          <Stack spacing={2} sx={{ pt: 1 }}>
            <FormControl fullWidth required>
              <InputLabel id="payment-application-label">Заявка</InputLabel>
              <Select
                labelId="payment-application-label"
                value={applicationId}
                label="Заявка"
                onChange={(event) => onApplicationChange(event.target.value)}
              >
                {applications.map((application) => (
                  <MenuItem
                    key={application.application_id}
                    value={String(application.application_id)}
                  >
                    Заявка #{application.application_id} · курс #{application.course_id}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <TextField
              label="Сумма"
              value={selectedApplication
                ? formatCurrency(selectedApplication.agreed_price)
                : ''}
              slotProps={{ input: { readOnly: true } }}
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={onClose} disabled={saving}>Отмена</Button>
          <Button
            type="submit"
            variant="contained"
            disabled={saving || !selectedApplication}
          >
            {saving ? 'Создание...' : 'Создать платёж'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  )
}

export default PaymentForm