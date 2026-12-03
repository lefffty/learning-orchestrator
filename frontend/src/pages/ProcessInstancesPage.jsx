import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import { useNavigate } from 'react-router-dom'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import ProcessTable from './processes/ProcessTable.jsx'
import './ProcessInstancesPage.css'

const PROCESS_BATCH_SIZE = 100

async function fetchAllPages(path, signal) {
  const records = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get(path, {
      params: { skip, limit: PROCESS_BATCH_SIZE },
      signal,
    })
    batch = data
    records.push(...batch)
    skip += batch.length
  } while (batch.length === PROCESS_BATCH_SIZE)

  return records
}

function ProcessInstancesPage() {
  const navigate = useNavigate()
  const [processes, setProcesses] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')
  const [createDialogOpen, setCreateDialogOpen] = useState(false)
  const [applications, setApplications] = useState([])
  const [templates, setTemplates] = useState([])
  const [selectedApplicationId, setSelectedApplicationId] = useState('')
  const [selectedTemplateId, setSelectedTemplateId] = useState('')
  const [choicesLoading, setChoicesLoading] = useState(false)
  const [choicesError, setChoicesError] = useState('')
  const [createError, setCreateError] = useState('')
  const [creating, setCreating] = useState(false)

  const loadProcesses = useCallback(async (signal) => {
    const data = await fetchAllPages('/process-instances/', signal)
    setProcesses(data)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadProcesses(controller.signal))
      .catch((requestError) => {
        if (!controller.signal.aborted) setError(getApiErrorMessage(requestError))
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [loadProcesses])

  const filteredProcesses = useMemo(() => {
    const query = search.trim().toLocaleLowerCase('ru')
    if (!query) return processes
    return processes.filter((process) => [
      process.process_id,
      process.type_process_id,
      process.type_process_name,
      process.application_id,
      process.current_state.name,
    ].some((value) => String(value).toLocaleLowerCase('ru').includes(query)))
  }, [processes, search])

  async function handleRefresh() {
    setError('')
    setRefreshing(true)
    try {
      await loadProcesses()
    } catch (requestError) {
      setError(getApiErrorMessage(requestError))
    } finally {
      setRefreshing(false)
    }
  }

  async function handleOpenCreateDialog() {
    setCreateDialogOpen(true)
    setChoicesLoading(true)
    setChoicesError('')
    setCreateError('')
    setSelectedApplicationId('')
    setSelectedTemplateId('')
    setApplications([])
    setTemplates([])

    try {
      const [applicationChoices, templateChoices] = await Promise.all([
        fetchAllPages('/applications/'),
        fetchAllPages('/templates/'),
      ])
      setApplications(applicationChoices)
      setTemplates(templateChoices.filter((template) => template.is_published))
    } catch (requestError) {
      setChoicesError(getApiErrorMessage(requestError))
    } finally {
      setChoicesLoading(false)
    }
  }

  async function handleCreateProcess(event) {
    event.preventDefault()
    setCreateError('')
    setCreating(true)
    try {
      const { data } = await api.post('/process-instances/', {
        application_id: Number(selectedApplicationId),
        type_process_id: Number(selectedTemplateId),
      })
      setCreateDialogOpen(false)
      navigate(`/processes/${data.process_id}`)
    } catch (requestError) {
      setCreateError(getApiErrorMessage(requestError))
    } finally {
      setCreating(false)
    }
  }

  return (
    <Box className="dashboard-page process-instances-page">
      <MainNavigation />
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
          sx={{ mb: 3 }}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              УПРАВЛЕНИЕ ПРОЦЕССАМИ
            </Typography>
            <Typography variant="h4" component="h1" fontWeight={700}>
              Реестр процессов
            </Typography>
            <Typography color="text.secondary">
              Текущие состояния и ход выполнения процессов по заявкам.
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
            <Button
              variant="contained"
              onClick={handleOpenCreateDialog}
              startIcon={<AddRoundedIcon />}
            >
              Создать процесс
            </Button>
          </Stack>
        </Stack>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        <Paper className="process-registry-card" elevation={0}>
          <Stack spacing={2}>
            <TextField
              label="Поиск процесса"
              placeholder="ID, шаблон, заявка или состояние"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              fullWidth
            />
            {loading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 6 }}>
                <CircularProgress aria-label="Загрузка реестра процессов" />
              </Box>
            ) : (
              <ProcessTable
                processes={filteredProcesses}
                onSelect={(process) => navigate(`/processes/${process.process_id}`)}
              />
            )}
          </Stack>
        </Paper>
      </Container>

      <Dialog
        open={createDialogOpen}
        onClose={() => !creating && setCreateDialogOpen(false)}
        fullWidth
        maxWidth="sm"
      >
        <Box component="form" onSubmit={handleCreateProcess}>
          <DialogTitle>Создать экземпляр процесса</DialogTitle>
          <DialogContent>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Выберите заявку и опубликованный шаблон. После создания откроется карточка процесса.
            </Typography>
            {choicesError && <Alert severity="error" sx={{ mb: 2 }}>{choicesError}</Alert>}
            {createError && <Alert severity="error" sx={{ mb: 2 }}>{createError}</Alert>}
            {choicesLoading ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
                <CircularProgress aria-label="Загрузка заявок и шаблонов" />
              </Box>
            ) : (
              <Stack spacing={2} sx={{ pt: 1 }}>
                {!applications.length && (
                  <Alert severity="info">
                    Нет доступных заявок. Создать процесс можно только по заявке, к которой у вас есть доступ.
                  </Alert>
                )}
                {!templates.length && (
                  <Alert severity="info">
                    Нет опубликованных шаблонов. Сначала опубликуйте корректно настроенный шаблон процесса.
                  </Alert>
                )}
                <FormControl fullWidth required disabled={!applications.length}>
                  <InputLabel id="process-application-label">Заявка</InputLabel>
                  <Select
                    labelId="process-application-label"
                    value={selectedApplicationId}
                    label="Заявка"
                    onChange={(event) => setSelectedApplicationId(event.target.value)}
                  >
                    {applications.map((application) => (
                      <MenuItem
                        key={application.application_id}
                        value={application.application_id}
                      >
                        Заявка #{application.application_id} · курс #{application.course_id}
                        {application.verified ? ' · подтверждена' : ''}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                <FormControl fullWidth required disabled={!templates.length}>
                  <InputLabel id="process-template-label">Шаблон процесса</InputLabel>
                  <Select
                    labelId="process-template-label"
                    value={selectedTemplateId}
                    label="Шаблон процесса"
                    onChange={(event) => setSelectedTemplateId(event.target.value)}
                  >
                    {templates.map((template) => (
                      <MenuItem
                        key={template.type_process_id}
                        value={template.type_process_id}
                      >
                        {template.name} · версия {template.version}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Stack>
            )}
          </DialogContent>
          <DialogActions sx={{ px: 3, pb: 2.5 }}>
            <Button
              onClick={() => setCreateDialogOpen(false)}
              disabled={creating}
            >
              Отмена
            </Button>
            <Button
              type="submit"
              variant="contained"
              disabled={
                creating
                || choicesLoading
                || !applications.length
                || !templates.length
                || selectedApplicationId === ''
                || selectedTemplateId === ''
              }
            >
              {creating ? 'Создание...' : 'Создать'}
            </Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}

export default ProcessInstancesPage
