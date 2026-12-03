import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Stack,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import { useAdminAccess } from '../hooks/useAdminAccess.js'
import PaymentForm from './payments/PaymentForm.jsx'
import PaymentTable from './payments/PaymentTable.jsx'
import './PaymentsPage.css'

const PAGE_SIZE = 100

async function fetchAll(path, params = {}, signal) {
  const records = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get(path, {
      params: { skip, limit: PAGE_SIZE, ...params },
      signal,
    })
    batch = data
    records.push(...batch)
    skip += batch.length
  } while (batch.length === PAGE_SIZE)

  return records
}

function PaymentsPage() {
  const access = useAdminAccess()
  const [payments, setPayments] = useState([])
  const [applications, setApplications] = useState([])
  const [currentUserId, setCurrentUserId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [pageError, setPageError] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [applicationId, setApplicationId] = useState('')
  const [formError, setFormError] = useState('')
  const [creatingPayment, setCreatingPayment] = useState(false)
  const [confirmingPaymentId, setConfirmingPaymentId] = useState(null)

  const loadData = useCallback(async (signal) => {
    const [paymentData, applicationData, profileResponse] = await Promise.all([
      fetchAll('/payments/', {}, signal),
      fetchAll('/applications/', { verified: true }, signal),
      api.get('/auth/me', { signal }),
    ])
    setPayments(paymentData)
    setApplications(applicationData)
    setCurrentUserId(profileResponse.data.person_id)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadData(controller.signal))
      .catch((error) => {
        if (!controller.signal.aborted) setPageError(getApiErrorMessage(error))
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [loadData])

  const eligibleApplications = useMemo(
    () => applications.filter((application) => (
      application.verified
      && application.student_id === currentUserId
      && Number(application.agreed_price) > 0
    )),
    [applications, currentUserId],
  )

  function openPaymentForm() {
    setApplicationId(String(eligibleApplications[0].application_id))
    setFormError('')
    setFormOpen(true)
  }

  async function handleCreatePayment(event) {
    event.preventDefault()
    setFormError('')
    const application = eligibleApplications.find(
      (item) => String(item.application_id) === applicationId,
    )
    if (!application) {
      setFormError('Выберите подтверждённую заявку с положительной суммой.')
      return
    }

    setCreatingPayment(true)
    try {
      const { data } = await api.post('/payments/', {
        application_id: application.application_id,
        amount: Number(application.agreed_price),
      })
      setPayments((current) => [data, ...current])
      setFormOpen(false)
    } catch (error) {
      setFormError(getApiErrorMessage(error))
    } finally {
      setCreatingPayment(false)
    }
  }

  async function handleConfirmPayment(payment) {
    setPageError('')
    setConfirmingPaymentId(payment.payment_id)
    try {
      const { data } = await api.patch(`/payments/${payment.payment_id}/confirm`)
      setPayments((current) => current.map((item) => (
        item.payment_id === data.payment_id ? data : item
      )))
    } catch (error) {
      setPageError(getApiErrorMessage(error))
    } finally {
      setConfirmingPaymentId(null)
    }
  }

  async function handleRefresh() {
    setPageError('')
    setRefreshing(true)
    try {
      await loadData()
    } catch (error) {
      setPageError(getApiErrorMessage(error))
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <Box className="dashboard-page payments-page">
      <MainNavigation />
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="payments-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              УПРАВЛЕНИЕ ОПЛАТАМИ
            </Typography>
            <Typography variant="h4" component="h1" className="payments-title">
              Оплаты
            </Typography>
            <Typography color="text.secondary">
              Статусы платежей по подтверждённым заявкам.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} justifyContent="flex-end">
            <Button
              variant="outlined"
              onClick={handleRefresh}
              disabled={loading || refreshing}
              startIcon={refreshing ? <CircularProgress size={16} /> : <RefreshRoundedIcon />}
            >
              Обновить
            </Button>
            {eligibleApplications.length > 0 && (
              <Button
                variant="contained"
                onClick={openPaymentForm}
                startIcon={<AddRoundedIcon />}
              >
                Создать платёж
              </Button>
            )}
          </Stack>
        </Stack>

        {pageError && <Alert severity="error" sx={{ mb: 3 }} role="alert">{pageError}</Alert>}
        {access.error && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            Не удалось проверить права администратора. Подтверждение платежей недоступно.
          </Alert>
        )}
        {!loading && !pageError && eligibleApplications.length === 0 && (
          <Alert severity="info" sx={{ mb: 3 }}>
            Создать платёж можно по своей подтверждённой заявке с положительной согласованной суммой.
          </Alert>
        )}
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка оплат" />
          </Box>
        ) : !pageError ? (
          <PaymentTable
            payments={payments}
            canConfirm={access.isAdmin}
            confirmingPaymentId={confirmingPaymentId}
            onConfirm={handleConfirmPayment}
          />
        ) : null}
      </Container>

      <PaymentForm
        open={formOpen}
        applications={eligibleApplications}
        applicationId={applicationId}
        onApplicationChange={setApplicationId}
        onSubmit={handleCreatePayment}
        onClose={() => setFormOpen(false)}
        error={formError}
        saving={creatingPayment}
      />
    </Box>
  )
}

export default PaymentsPage