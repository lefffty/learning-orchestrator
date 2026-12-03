import { useState } from 'react'
import {
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  Typography,
} from '@mui/material'
import formatCurrency from '../../utils/formatCurrency.js'
import PaymentStatus from './PaymentStatus.jsx'

function formatDateTime(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function PaymentTable({
  payments,
  canConfirm,
  confirmingPaymentId,
  onConfirm,
}) {
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)
  const visiblePayments = payments.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  )

  return (
    <Paper className="payments-panel" elevation={0}>
      <TableContainer className="payments-table-wrap">
        <Table aria-label="Список оплат">
          <TableHead>
            <TableRow>
              <TableCell>Оплата</TableCell>
              <TableCell>Заявка</TableCell>
              <TableCell>Сумма</TableCell>
              <TableCell>Дата</TableCell>
              <TableCell>Статус</TableCell>
              {canConfirm && <TableCell align="right">Действия</TableCell>}
            </TableRow>
          </TableHead>
          <TableBody>
            {visiblePayments.length ? visiblePayments.map((payment) => (
              <TableRow hover key={payment.payment_id}>
                <TableCell>
                  <Typography fontWeight={700}>#{payment.payment_id}</Typography>
                </TableCell>
                <TableCell>#{payment.application_id}</TableCell>
                <TableCell>{formatCurrency(payment.amount)}</TableCell>
                <TableCell>{formatDateTime(payment.payment_date)}</TableCell>
                <TableCell><PaymentStatus status={payment.status} /></TableCell>
                {canConfirm && (
                  <TableCell align="right">
                    {payment.status === 'pending' ? (
                      <Button
                        size="small"
                        variant="outlined"
                        onClick={() => onConfirm(payment)}
                        disabled={confirmingPaymentId !== null}
                        aria-label={`Подтвердить оплату ${payment.payment_id}`}
                      >
                        {confirmingPaymentId === payment.payment_id
                          ? 'Подтверждение...'
                          : 'Подтвердить'}
                      </Button>
                    ) : '—'}
                  </TableCell>
                )}
              </TableRow>
            )) : (
              <TableRow>
                <TableCell colSpan={canConfirm ? 6 : 5} align="center" sx={{ py: 6 }}>
                  <Typography color="text.secondary">Оплат пока нет.</Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
      <TablePagination
        component="div"
        count={payments.length}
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

export default PaymentTable