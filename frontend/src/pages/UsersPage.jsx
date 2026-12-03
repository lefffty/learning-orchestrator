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
  DialogContentText,
  DialogTitle,
  Stack,
  Tab,
  Tabs,
  Typography,
} from '@mui/material'
import AddRoundedIcon from '@mui/icons-material/AddRounded'
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded'
import MainNavigation from '../components/MainNavigation.jsx'
import api, { getApiErrorMessage } from '../api/client.js'
import { useAdminAccess } from '../hooks/useAdminAccess.js'
import RoleAssignment from './users/RoleAssignment.jsx'
import RoleForm from './users/RoleForm.jsx'
import RoleTable from './users/RoleTable.jsx'
import UserForm from './users/UserForm.jsx'
import UserTable from './users/UserTable.jsx'
import './UsersPage.css'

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

function UsersPage() {
  const access = useAdminAccess()
  const [users, setUsers] = useState([])
  const [roles, setRoles] = useState([])
  const [dataLoading, setDataLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [pageError, setPageError] = useState('')
  const [activeTab, setActiveTab] = useState(0)

  const [userDialogOpen, setUserDialogOpen] = useState(false)
  const [selectedUser, setSelectedUser] = useState(null)
  const [userForm, setUserForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    specialization: '',
  })
  const [userFormError, setUserFormError] = useState('')
  const [savingUser, setSavingUser] = useState(false)

  const [assignmentOpen, setAssignmentOpen] = useState(false)
  const [assignmentUser, setAssignmentUser] = useState(null)
  const [assignedRoleIds, setAssignedRoleIds] = useState([])
  const [assignmentError, setAssignmentError] = useState('')
  const [savingAssignment, setSavingAssignment] = useState(false)

  const [roleDialogOpen, setRoleDialogOpen] = useState(false)
  const [selectedRole, setSelectedRole] = useState(null)
  const [roleName, setRoleName] = useState('')
  const [roleFormError, setRoleFormError] = useState('')
  const [savingRole, setSavingRole] = useState(false)
  const [roleToDelete, setRoleToDelete] = useState(null)
  const [deletingRole, setDeletingRole] = useState(false)

  const loadData = useCallback(async (signal) => {
    const [userData, roleData] = await Promise.all([
      fetchAll('/persons/', signal),
      fetchAll('/roles/', signal),
    ])
    setUsers(userData)
    setRoles(roleData)
  }, [])

  useEffect(() => {
    if (access.loading || !access.isAdmin) return undefined

    const controller = new AbortController()
    Promise.resolve()
      .then(() => loadData(controller.signal))
      .catch((error) => {
        if (!controller.signal.aborted) {
          setPageError(getApiErrorMessage(error))
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setDataLoading(false)
          setRefreshing(false)
        }
      })

    return () => controller.abort()
  }, [access.isAdmin, access.loading, loadData])

  const assignedRoleCounts = useMemo(() => {
    const counts = new Map()
    for (const user of users) {
      for (const role of user.roles ?? []) {
        counts.set(role.role_id, (counts.get(role.role_id) ?? 0) + 1)
      }
    }
    return counts
  }, [users])

  function openUserForm(user) {
    setSelectedUser(user)
    setUserForm({
      full_name: user.full_name ?? '',
      email: user.email ?? '',
      phone: user.phone ?? '',
      specialization: user.specialization ?? '',
    })
    setUserFormError('')
    setUserDialogOpen(true)
  }

  function updateUserForm(field, value) {
    setUserForm((current) => ({ ...current, [field]: value }))
  }

  async function handleSaveUser(event) {
    event.preventDefault()
    if (!selectedUser) return

    setUserFormError('')
    setSavingUser(true)
    try {
      const { data } = await api.patch(`/persons/${selectedUser.person_id}`, {
        full_name: userForm.full_name.trim(),
        email: userForm.email.trim(),
        phone: userForm.phone.trim(),
        specialization: userForm.specialization.trim(),
      })
      setUsers((current) => current.map((user) => (
        user.person_id === data.person_id ? data : user
      )))
      setUserDialogOpen(false)
    } catch (error) {
      setUserFormError(getApiErrorMessage(error))
    } finally {
      setSavingUser(false)
    }
  }

  function openRoleAssignment(user) {
    setAssignmentUser(user)
    setAssignedRoleIds((user.roles ?? []).map((role) => role.role_id))
    setAssignmentError('')
    setAssignmentOpen(true)
  }

  async function handleSaveRoleAssignment(event) {
    event.preventDefault()
    if (!assignmentUser) return

    setAssignmentError('')
    setSavingAssignment(true)
    try {
      const { data } = await api.put(
        `/persons/${assignmentUser.person_id}/roles`,
        { role_ids: assignedRoleIds },
      )
      setUsers((current) => current.map((user) => (
        user.person_id === data.person_id ? data : user
      )))
      setAssignmentOpen(false)
    } catch (error) {
      setAssignmentError(getApiErrorMessage(error))
    } finally {
      setSavingAssignment(false)
    }
  }

  function openRoleForm(role = null) {
    setSelectedRole(role)
    setRoleName(role?.name ?? '')
    setRoleFormError('')
    setRoleDialogOpen(true)
  }

  async function handleSaveRole(event) {
    event.preventDefault()
    setRoleFormError('')
    setSavingRole(true)
    try {
      const request = selectedRole
        ? api.patch(`/roles/${selectedRole.role_id}`, { name: roleName.trim() })
        : api.post('/roles/', { name: roleName.trim() })
      const { data } = await request
      setRoles((current) => (
        selectedRole
          ? current.map((role) => role.role_id === data.role_id ? data : role)
          : [...current, data]
      ))
      setRoleDialogOpen(false)
    } catch (error) {
      setRoleFormError(getApiErrorMessage(error))
    } finally {
      setSavingRole(false)
    }
  }

  async function handleDeleteRole() {
    if (!roleToDelete) return
    setPageError('')
    setDeletingRole(true)
    try {
      await api.delete(`/roles/${roleToDelete.role_id}`)
      setRoles((current) => current.filter((role) => role.role_id !== roleToDelete.role_id))
      setRoleToDelete(null)
    } catch (error) {
      setPageError(getApiErrorMessage(error))
    } finally {
      setDeletingRole(false)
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
    <Box className="dashboard-page users-page">
      <MainNavigation />
      <Container maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        <Stack
          className="users-heading"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Box>
            <Typography variant="overline" color="primary.main">
              АДМИНИСТРИРОВАНИЕ
            </Typography>
            <Typography variant="h4" component="h1" className="users-title">
              Пользователи и роли
            </Typography>
            <Typography color="text.secondary">
              Управляйте данными пользователей и доступом к разделам системы.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} justifyContent="flex-end">
            <Button
              variant="outlined"
              onClick={handleRefresh}
              disabled={dataLoading || refreshing}
              startIcon={refreshing ? <CircularProgress size={16} /> : <RefreshRoundedIcon />}
            >
              Обновить
            </Button>
            {activeTab === 1 && (
              <Button
                variant="contained"
                onClick={() => openRoleForm()}
                startIcon={<AddRoundedIcon />}
              >
                Создать роль
              </Button>
            )}
          </Stack>
        </Stack>

        {access.loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Проверка прав доступа" />
          </Box>
        ) : access.error ? (
          <Alert severity="error" role="alert">
            Не удалось проверить права администратора: {access.error}
          </Alert>
        ) : !access.isAdmin ? (
          <Alert severity="warning" role="alert">
            Для просмотра пользователей и управления ролями нужны права администратора.
          </Alert>
        ) : dataLoading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress aria-label="Загрузка пользователей и ролей" />
          </Box>
        ) : (
          <>
            {pageError && (
              <Alert severity="error" sx={{ mb: 3 }} role="alert">
                {pageError}
              </Alert>
            )}
            <Tabs
              value={activeTab}
              onChange={(_, value) => setActiveTab(value)}
              aria-label="Управление пользователями и ролями"
              sx={{ mb: 2 }}
            >
              <Tab label={`Пользователи (${users.length})`} />
              <Tab label={`Роли (${roles.length})`} />
            </Tabs>
            {activeTab === 0 ? (
              <UserTable
                users={users}
                onEdit={openUserForm}
                onManageRoles={openRoleAssignment}
              />
            ) : (
              <RoleTable
                roles={roles}
                assignedCounts={assignedRoleCounts}
                onEdit={openRoleForm}
                onDelete={setRoleToDelete}
              />
            )}
          </>
        )}
      </Container>

      <UserForm
        open={userDialogOpen}
        value={userForm}
        onChange={updateUserForm}
        onSubmit={handleSaveUser}
        onClose={() => setUserDialogOpen(false)}
        saving={savingUser}
        error={userFormError}
      />
      <RoleAssignment
        open={assignmentOpen}
        user={assignmentUser}
        roles={roles}
        roleIds={assignedRoleIds}
        onChange={setAssignedRoleIds}
        onSubmit={handleSaveRoleAssignment}
        onClose={() => setAssignmentOpen(false)}
        saving={savingAssignment}
        error={assignmentError}
      />
      <RoleForm
        open={roleDialogOpen}
        role={selectedRole}
        name={roleName}
        onChange={setRoleName}
        onSubmit={handleSaveRole}
        onClose={() => setRoleDialogOpen(false)}
        saving={savingRole}
        error={roleFormError}
      />

      <Dialog
        open={Boolean(roleToDelete)}
        onClose={() => !deletingRole && setRoleToDelete(null)}
        maxWidth="xs"
        fullWidth
      >
        <DialogTitle>Удалить роль?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Роль «{roleToDelete?.name}» будет удалена. Если она назначена пользователям,
            сервер отклонит удаление.
          </DialogContentText>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={() => setRoleToDelete(null)} disabled={deletingRole}>
            Отмена
          </Button>
          <Button
            color="error"
            variant="contained"
            onClick={handleDeleteRole}
            disabled={deletingRole}
          >
            {deletingRole ? 'Удаление...' : 'Удалить'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

export default UsersPage
