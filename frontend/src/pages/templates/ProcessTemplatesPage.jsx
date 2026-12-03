import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Container,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemButton,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import api, { getApiErrorMessage } from '../../api/client.js'
import { useAdminAccess } from '../../hooks/useAdminAccess.js'
import ProcessTemplateEditor from './ProcessTemplateEditor.jsx'
import './ProcessTemplatesPage.css'

const PAGE_SIZE = 100

async function fetchAll(path, signal) {
  const records = []
  let skip = 0
  let batch

  do {
    const { data } = await api.get(path, {
      params: { skip, limit: PAGE_SIZE },
      signal,
    })
    batch = data
    records.push(...batch)
    skip += batch.length
  } while (batch.length === PAGE_SIZE)

  return records
}

function emptyDefinition(typeProcessId) {
  return { type_process_id: typeProcessId, process_states: [] }
}

function emptyState(stateId) {
  return {
    state_id: stateId,
    beginning_flag: false,
    ending_flag: false,
    role_ids: [],
    decision_ids: [],
    transitions: [],
  }
}

function ProcessTemplatesPage() {
  const access = useAdminAccess()
  const [templates, setTemplates] = useState([])
  const [catalogStates, setCatalogStates] = useState([])
  const [decisions, setDecisions] = useState([])
  const [roles, setRoles] = useState([])
  const [resourcesLoading, setResourcesLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [pageError, setPageError] = useState('')

  const [selectedTemplateId, setSelectedTemplateId] = useState(null)
  const [metadata, setMetadata] = useState({
    name: '',
    short_name: '',
    version: '1',
    is_published: false,
  })
  const [definition, setDefinition] = useState(emptyDefinition(null))
  const [definitionLoading, setDefinitionLoading] = useState(false)
  const [definitionReady, setDefinitionReady] = useState(false)
  const [definitionSaving, setDefinitionSaving] = useState(false)
  const [definitionError, setDefinitionError] = useState('')
  const [metadataSaving, setMetadataSaving] = useState(false)
  const [metadataError, setMetadataError] = useState('')
  const definitionRequestRef = useRef(null)

  const [templateDialogOpen, setTemplateDialogOpen] = useState(false)
  const [newTemplate, setNewTemplate] = useState({
    name: '',
    short_name: '',
    version: '1',
  })
  const [templateError, setTemplateError] = useState('')
  const [creatingTemplate, setCreatingTemplate] = useState(false)

  const [catalogDialogType, setCatalogDialogType] = useState(null)
  const [catalogForm, setCatalogForm] = useState({ name: '', short_name: '' })
  const [catalogError, setCatalogError] = useState('')
  const [creatingCatalogEntry, setCreatingCatalogEntry] = useState(false)

  const loadResources = useCallback(async (signal) => {
    const [templateData, stateData, decisionData, roleData] = await Promise.all([
      fetchAll('/templates/', signal),
      fetchAll('/type-states/', signal),
      fetchAll('/type-decisions/', signal),
      fetchAll('/roles/', signal),
    ])
    setTemplates(templateData)
    setCatalogStates(stateData)
    setDecisions(decisionData)
    setRoles(roleData)
  }, [])

  useEffect(() => {
    if (access.loading || !access.isAdmin) return undefined

    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadResources(controller.signal))
      .catch((error) => {
        if (!controller.signal.aborted) {
          setPageError(getApiErrorMessage(error))
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setResourcesLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [access.isAdmin, access.loading, loadResources])

  useEffect(() => () => definitionRequestRef.current?.abort(), [])

  const selectedTemplate = useMemo(
    () => templates.find((template) => template.type_process_id === selectedTemplateId) ?? null,
    [selectedTemplateId, templates],
  )

  async function loadDefinition(templateId) {
    definitionRequestRef.current?.abort()
    const controller = new AbortController()
    definitionRequestRef.current = controller
    setDefinitionLoading(true)
    setDefinitionError('')
    try {
      const { data } = await api.get(
        `/templates/${templateId}/definition`,
        { signal: controller.signal },
      )
      if (!controller.signal.aborted) {
        setDefinition(data)
        setDefinitionReady(true)
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setDefinitionReady(false)
        setDefinitionError(getApiErrorMessage(error))
      }
    } finally {
      if (!controller.signal.aborted) setDefinitionLoading(false)
    }
  }

  function selectTemplate(template) {
    setSelectedTemplateId(template.type_process_id)
    setMetadata({
      name: template.name,
      short_name: template.short_name,
      version: String(template.version),
      is_published: template.is_published,
    })
    setMetadataError('')
    setDefinition(emptyDefinition(template.type_process_id))
    setDefinitionReady(false)
    loadDefinition(template.type_process_id)
  }

  function updateMetadata(field, value) {
    setMetadata((current) => ({ ...current, [field]: value }))
  }

  function addCatalogState(stateId) {
    setDefinition((current) => {
      if (current.process_states.some((state) => state.state_id === stateId)) {
        return current
      }
      return {
        ...current,
        process_states: [...current.process_states, emptyState(stateId)],
      }
    })
  }

  function removeTemplateState(stateId) {
    setDefinition((current) => ({
      ...current,
      process_states: current.process_states.filter((state) => state.state_id !== stateId),
    }))
  }

  async function handleSaveMetadata(event) {
    event.preventDefault()
    if (!selectedTemplate) return

    setMetadataError('')
    setMetadataSaving(true)
    try {
      const { data } = await api.patch(
        `/templates/${selectedTemplate.type_process_id}`,
        {
          name: metadata.name.trim(),
          short_name: metadata.short_name.trim(),
          version: Number(metadata.version),
          is_published: metadata.is_published,
        },
      )
      setTemplates((current) => current.map((template) => (
        template.type_process_id === data.type_process_id ? data : template
      )))
    } catch (error) {
      setMetadataError(getApiErrorMessage(error))
    } finally {
      setMetadataSaving(false)
    }
  }

  async function handleSaveDefinition() {
    if (!selectedTemplate) return

    setDefinitionError('')
    setDefinitionSaving(true)
    const processStates = definition.process_states.map((state) => ({
      state_id: state.state_id,
      beginning_flag: state.beginning_flag,
      ending_flag: state.ending_flag,
      role_ids: state.role_ids,
      decision_ids: state.decision_ids,
      transitions: state.transitions.map((transition) => ({
        decision_id: transition.decision_id,
        target_state_id: transition.target_state_id,
        disjunctions: transition.disjunctions.map((conjunction) => (
          conjunction.map((predicate) => ({
            predicate_type: predicate.predicate_type || 'parameter',
            parameter_code: predicate.parameter_code.trim(),
            comparison_operator: predicate.comparison_operator,
            expected_value: predicate.expected_value,
          }))
        )),
      })),
    }))

    try {
      const { data } = await api.put(
        `/templates/${selectedTemplate.type_process_id}/definition`,
        { process_states: processStates },
      )
      setDefinition(data)
      setDefinitionReady(true)
    } catch (error) {
      setDefinitionError(getApiErrorMessage(error))
    } finally {
      setDefinitionSaving(false)
    }
  }

  async function handleCreateTemplate(event) {
    event.preventDefault()
    setTemplateError('')
    setCreatingTemplate(true)
    try {
      const { data } = await api.post('/templates/', {
        name: newTemplate.name.trim(),
        short_name: newTemplate.short_name.trim(),
        version: Number(newTemplate.version),
        is_published: false,
      })
      setTemplates((current) => [...current, data])
      setSelectedTemplateId(data.type_process_id)
      setMetadata({
        name: data.name,
        short_name: data.short_name,
        version: String(data.version),
        is_published: data.is_published,
      })
      setDefinition(emptyDefinition(data.type_process_id))
      setDefinitionReady(true)
      setDefinitionError('')
      setTemplateDialogOpen(false)
      setNewTemplate({ name: '', short_name: '', version: '1' })
    } catch (error) {
      setTemplateError(getApiErrorMessage(error))
    } finally {
      setCreatingTemplate(false)
    }
  }

  function openCatalogDialog(type) {
    setCatalogDialogType(type)
    setCatalogForm({ name: '', short_name: '' })
    setCatalogError('')
  }

  async function handleCreateCatalogEntry(event) {
    event.preventDefault()
    setCatalogError('')
    setCreatingCatalogEntry(true)
    try {
      if (catalogDialogType === 'state') {
        const { data } = await api.post('/type-states/', {
          name: catalogForm.name.trim(),
          short_name: catalogForm.short_name.trim(),
        })
        setCatalogStates((current) => [...current, data])
      } else {
        const { data } = await api.post('/type-decisions/', {
          name: catalogForm.name.trim(),
          short_name: catalogForm.short_name.trim(),
        })
        setDecisions((current) => [...current, data])
      }
      setCatalogDialogType(null)
    } catch (error) {
      setCatalogError(getApiErrorMessage(error))
    } finally {
      setCreatingCatalogEntry(false)
    }
  }

  async function handleRefresh() {
    setPageError('')
    setRefreshing(true)
    try {
      await loadResources()
      if (selectedTemplateId !== null) {
        await loadDefinition(selectedTemplateId)
      }
    } catch (error) {
      setPageError(getApiErrorMessage(error))
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <Box className="dashboard-page templates-page">
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="templates-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              КОНСТРУКТОР ПРОЦЕССОВ
            </Typography>
            <Typography variant="h4" component="h1" className="templates-title">
              Шаблоны процессов
            </Typography>
            <Typography color="text.secondary">
              Настраивайте состояния, решения, права доступа и условия переходов.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} justifyContent="flex-end">
            <Button
              variant="outlined"
              onClick={handleRefresh}
              disabled={resourcesLoading || refreshing}
              startIcon={refreshing ? <CircularProgress size={16} /> : <RefreshRoundedIcon />}
            >
              Обновить
            </Button>
            {access.isAdmin && !access.loading && (
              <Button
                variant="contained"
                onClick={() => {
                  setTemplateError('')
                  setTemplateDialogOpen(true)
                }}
                startIcon={<AddRoundedIcon />}
              >
                Новый шаблон
              </Button>
            )}
          </Stack>
        </Stack>

        {pageError && <Alert severity="error" sx={{ mb: 3 }}>{pageError}</Alert>}
        {access.isAdmin && !access.loading && !resourcesLoading && !pageError && (
          <Paper
            elevation={0}
            sx={{
              mb: 2.5,
              p: { xs: 2, sm: 2.5 },
              border: '1px solid rgba(31, 35, 67, 0.06)',
              boxShadow: '0 18px 60px rgba(39, 43, 82, 0.07)',
            }}
          >
            <Stack spacing={2.5}>
              <Stack
                direction={{ xs: 'column', md: 'row' }}
                justifyContent="space-between"
                alignItems={{ xs: 'stretch', md: 'center' }}
                spacing={2}
              >
                <Box>
                  <Typography variant="h6" component="h2" fontWeight={700}>
                    Типовые элементы
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Просматривайте каталог и создавайте элементы независимо от выбранного шаблона.
                  </Typography>
                </Box>
                <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
                  <Button
                    variant="outlined"
                    startIcon={<AddRoundedIcon />}
                    onClick={() => openCatalogDialog('state')}
                  >
                    Создать типовое состояние
                  </Button>
                  <Button
                    variant="outlined"
                    startIcon={<AddRoundedIcon />}
                    onClick={() => openCatalogDialog('decision')}
                  >
                    Создать типовое решение
                  </Button>
                </Stack>
              </Stack>
              <Stack direction={{ xs: 'column', md: 'row' }} spacing={2}>
                <Paper variant="outlined" sx={{ flex: 1, minWidth: 0, p: 1.5 }}>
                  <Typography variant="subtitle1" fontWeight={700} sx={{ px: 1, pb: 0.5 }}>
                    Типовые состояния ({catalogStates.length})
                  </Typography>
                  {catalogStates.length ? (
                    <List aria-label="Список типовых состояний" dense disablePadding>
                      {catalogStates.map((state) => (
                        <ListItem key={state.state_id} divider disableGutters sx={{ px: 1 }}>
                          <ListItemText
                            primary={state.name}
                            secondary={`Краткое имя: ${state.short_name} · ID ${state.state_id}`}
                          />
                        </ListItem>
                      ))}
                    </List>
                  ) : (
                    <Typography variant="body2" color="text.secondary" sx={{ px: 1, py: 2 }}>
                      Типовых состояний пока нет.
                    </Typography>
                  )}
                </Paper>
                <Paper variant="outlined" sx={{ flex: 1, minWidth: 0, p: 1.5 }}>
                  <Typography variant="subtitle1" fontWeight={700} sx={{ px: 1, pb: 0.5 }}>
                    Типовые решения ({decisions.length})
                  </Typography>
                  {decisions.length ? (
                    <List aria-label="Список типовых решений" dense disablePadding>
                      {decisions.map((decision) => (
                        <ListItem key={decision.decision_id} divider disableGutters sx={{ px: 1 }}>
                          <ListItemText
                            primary={decision.name}
                            secondary={`Краткое имя: ${decision.short_name} · ID ${decision.decision_id}`}
                          />
                        </ListItem>
                      ))}
                    </List>
                  ) : (
                    <Typography variant="body2" color="text.secondary" sx={{ px: 1, py: 2 }}>
                      Типовых решений пока нет.
                    </Typography>
                  )}
                </Paper>
              </Stack>
            </Stack>
          </Paper>
        )}
        {access.loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка редактора шаблонов" />
          </Box>
        ) : access.error ? (
          <Alert severity="error" role="alert">
            Не удалось проверить права администратора: {access.error}
          </Alert>
        ) : !access.isAdmin ? (
          <Alert severity="warning" role="alert">
            Редактор шаблонов доступен только администраторам.
          </Alert>
        ) : resourcesLoading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка шаблонов" />
          </Box>
        ) : pageError ? null : (
          <Stack className="templates-workspace" direction={{ xs: 'column', lg: 'row' }} spacing={2.5}>
            <Paper className="templates-list-panel" elevation={0}>
              <Stack spacing={1.5}>
                <Typography variant="h6" component="h2" fontWeight={700}>
                  Список шаблонов
                </Typography>
                <List aria-label="Шаблоны процессов" disablePadding className="template-list">
                  {templates.map((template) => (
                    <ListItemButton
                      key={template.type_process_id}
                      selected={template.type_process_id === selectedTemplateId}
                      onClick={() => selectTemplate(template)}
                      aria-label={`${template.name}, версия ${template.version}, ${template.is_published ? 'опубликован' : 'черновик'}`}
                      sx={{
                        display: 'block',
                        border: '1px solid',
                        borderColor: 'divider',
                        borderRadius: 2,
                        px: 1.5,
                        py: 1.25,
                        '&.Mui-selected': {
                          bgcolor: 'primary.50',
                          borderColor: 'primary.light',
                        },
                        '&.Mui-selected:hover': { bgcolor: 'primary.50' },
                      }}
                    >
                      <Stack direction="row" spacing={1} alignItems="flex-start" justifyContent="space-between">
                        <Box sx={{ minWidth: 0 }}>
                          <Typography fontWeight={700} sx={{ overflowWrap: 'anywhere' }}>
                            {template.name}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {template.short_name}
                          </Typography>
                        </Box>
                        <Chip
                          size="small"
                          variant="outlined"
                          color={template.is_published ? 'success' : 'default'}
                          label={template.is_published ? 'Опубликован' : 'Черновик'}
                        />
                      </Stack>
                      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.75 }}>
                        Версия {template.version}
                      </Typography>
                    </ListItemButton>
                  ))}
                  {!templates.length && (
                    <Typography color="text.secondary" variant="body2" sx={{ py: 3, textAlign: 'center' }}>
                      Шаблонов пока нет.
                    </Typography>
                  )}
                </List>
              </Stack>
            </Paper>
            <Box className="template-editor-column">
              {selectedTemplate ? (
                <ProcessTemplateEditor
                  template={selectedTemplate}
                  metadata={metadata}
                  onMetadataChange={updateMetadata}
                  onSaveMetadata={handleSaveMetadata}
                  metadataSaving={metadataSaving}
                  metadataError={metadataError}
                  definition={definition}
                  definitionReady={definitionReady}
                  catalogStates={catalogStates}
                  decisions={decisions}
                  roles={roles}
                  definitionLoading={definitionLoading}
                  definitionSaving={definitionSaving}
                  definitionError={definitionError}
                  onDefinitionChange={(processStates) => setDefinition((current) => ({
                    ...current,
                    process_states: processStates,
                  }))}
                  onSaveDefinition={handleSaveDefinition}
                  onAddState={addCatalogState}
                  onCreateState={() => openCatalogDialog('state')}
                  onCreateDecision={() => openCatalogDialog('decision')}
                  onRemoveState={removeTemplateState}
                />
              ) : (
                <Paper className="template-empty-panel" elevation={0}>
                  <Typography variant="h6" fontWeight={700}>
                    Выберите шаблон для редактирования
                  </Typography>
                  <Typography color="text.secondary">
                    Или создайте новый черновик, чтобы определить процесс с нуля.
                  </Typography>
                </Paper>
              )}
            </Box>
          </Stack>
        )}
      </Container>

      <Dialog
        open={templateDialogOpen}
        onClose={() => !creatingTemplate && setTemplateDialogOpen(false)}
        fullWidth
        maxWidth="xs"
      >
        <Box component="form" onSubmit={handleCreateTemplate}>
          <DialogTitle>Создать шаблон процесса</DialogTitle>
          <DialogContent>
            <DialogContentText sx={{ mb: 2 }}>
              Новый шаблон будет создан как черновик. Опубликовать его можно после настройки структуры.
            </DialogContentText>
            {templateError && <Alert severity="error" sx={{ mb: 2 }}>{templateError}</Alert>}
            <Stack spacing={2} sx={{ pt: 1 }}>
              <TextField
                label="Название"
                value={newTemplate.name}
                onChange={(event) => setNewTemplate((current) => ({
                  ...current,
                  name: event.target.value,
                }))}
                inputProps={{ maxLength: 150 }}
                required
                fullWidth
              />
              <TextField
                label="Краткое название"
                value={newTemplate.short_name}
                onChange={(event) => setNewTemplate((current) => ({
                  ...current,
                  short_name: event.target.value,
                }))}
                inputProps={{ maxLength: 50 }}
                required
                fullWidth
              />
              <TextField
                label="Версия"
                type="number"
                value={newTemplate.version}
                onChange={(event) => setNewTemplate((current) => ({
                  ...current,
                  version: event.target.value,
                }))}
                inputProps={{ min: 1, step: 1 }}
                required
                fullWidth
              />
            </Stack>
          </DialogContent>
          <DialogActions sx={{ px: 3, pb: 2.5 }}>
            <Button onClick={() => setTemplateDialogOpen(false)} disabled={creatingTemplate}>
              Отмена
            </Button>
            <Button type="submit" variant="contained" disabled={creatingTemplate}>
              {creatingTemplate ? 'Создание...' : 'Создать'}
            </Button>
          </DialogActions>
        </Box>
      </Dialog>

      <Dialog
        open={Boolean(catalogDialogType)}
        onClose={() => !creatingCatalogEntry && setCatalogDialogType(null)}
        fullWidth
        maxWidth="xs"
      >
        <Box component="form" onSubmit={handleCreateCatalogEntry}>
          <DialogTitle>
            {catalogDialogType === 'state' ? 'Создать типовое состояние' : 'Создать типовое решение'}
          </DialogTitle>
          <DialogContent>
            {catalogError && <Alert severity="error" sx={{ mb: 2 }}>{catalogError}</Alert>}
            <Stack spacing={2} sx={{ pt: 1 }}>
              <TextField
                label="Название"
                value={catalogForm.name}
                onChange={(event) => setCatalogForm((current) => ({
                  ...current,
                  name: event.target.value,
                }))}
                inputProps={{ maxLength: 150 }}
                required
                fullWidth
              />
              <TextField
                label="Краткое название"
                value={catalogForm.short_name}
                onChange={(event) => setCatalogForm((current) => ({
                  ...current,
                  short_name: event.target.value,
                }))}
                inputProps={{ maxLength: 50 }}
                required
                fullWidth
              />
            </Stack>
          </DialogContent>
          <DialogActions sx={{ px: 3, pb: 2.5 }}>
            <Button onClick={() => setCatalogDialogType(null)} disabled={creatingCatalogEntry}>
              Отмена
            </Button>
            <Button type="submit" variant="contained" disabled={creatingCatalogEntry}>
              {creatingCatalogEntry ? 'Создание...' : 'Создать'}
            </Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}

export default ProcessTemplatesPage
