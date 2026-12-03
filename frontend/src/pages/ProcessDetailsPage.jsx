import { useCallback, useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Stack,
  Typography,
} from '@mui/material'
import ArrowBackRoundedIcon from '@mui/icons-material/ArrowBackRounded'
import { Link as RouterLink, useParams } from 'react-router-dom'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import ProcessDetails from './processes/ProcessDetails.jsx'
import ProcessTrajectory from './processes/ProcessTrajectory.jsx'
import './ProcessInstancesPage.css'

function ProcessDetailsPage() {
  const { processId } = useParams()
  return <ProcessDetailsPageContent key={processId} processId={processId} />
}

function ProcessDetailsPageContent({ processId }) {
  const [process, setProcess] = useState(null)
  const [trajectory, setTrajectory] = useState([])
  const [actions, setActions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadDetails = useCallback(async (signal) => {
    const [processResponse, trajectoryResponse, actionsResponse] = await Promise.all([
      api.get(`/process-instances/${processId}`, { signal }),
      api.get(`/process-instances/${processId}/trajectory`, { signal }),
      api.get(`/process-instances/${processId}/available-actions`, { signal }),
    ])
    setProcess(processResponse.data)
    setTrajectory(trajectoryResponse.data)
    setActions(actionsResponse.data)
  }, [processId])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadDetails(controller.signal))
      .catch((requestError) => {
        if (!controller.signal.aborted) setError(getApiErrorMessage(requestError))
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [loadDetails])

  async function executeAction(decisionId, parameters) {
    await api.post(`/workflow-actions/${processId}/execute`, {
      decision_id: decisionId,
      parameters,
    })
    try {
      await loadDetails()
      setError('')
    } catch (requestError) {
      setError(
        `Решение выполнено, но карточку не удалось обновить: ${getApiErrorMessage(requestError)}`,
      )
    }
  }

  return (
    <Box className="dashboard-page process-instances-page">
      <MainNavigation />
      <Container maxWidth="lg" sx={{ py: { xs: 3, md: 5 } }}>
        <Button
          component={RouterLink}
          to="/processes"
          startIcon={<ArrowBackRoundedIcon />}
          sx={{ mb: 2 }}
        >
          К реестру процессов
        </Button>

        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка карточки процесса" />
          </Box>
        ) : error ? (
          <Stack spacing={2}>
            <Alert severity="error">{error}</Alert>
            <Typography color="text.secondary">
              Проверьте доступ к процессу или вернитесь к реестру.
            </Typography>
          </Stack>
        ) : process ? (
          <Stack spacing={2.5}>
            {error && <Alert severity="warning">{error}</Alert>}
            <ProcessDetails
              process={process}
              actions={actions}
              onExecute={executeAction}
            />
            <ProcessTrajectory
              createdAt={process.created_at}
              trajectory={trajectory}
            />
          </Stack>
        ) : null}
      </Container>
    </Box>
  )
}

export default ProcessDetailsPage
