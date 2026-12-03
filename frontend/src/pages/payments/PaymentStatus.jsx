import Chip from '@mui/material/Chip'

const paymentStatuses = {
  pending: { label: 'Ожидает подтверждения', color: 'warning' },
  confirmed: { label: 'Подтверждена', color: 'success' },
}

function PaymentStatus({ status }) {
  const knownStatus = paymentStatuses[status]

  return (
    <Chip
      size="small"
      variant="outlined"
      label={knownStatus?.label ?? status ?? 'Статус неизвестен'}
      color={knownStatus?.color ?? 'default'}
    />
  )
}

export default PaymentStatus