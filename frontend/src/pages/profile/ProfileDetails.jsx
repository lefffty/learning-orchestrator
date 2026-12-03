import {
  Avatar,
  Box,
  Button,
  Chip,
  Paper,
  Stack,
  Typography,
} from '@mui/material'
import EditOutlinedIcon from '@mui/icons-material/EditOutlined'
import PersonOutlineRoundedIcon from '@mui/icons-material/PersonOutlineRounded'

function ProfileDetails({ profile, onEdit }) {
  const roles = profile.roles ?? []

  return (
    <Paper className="profile-details-card" elevation={0}>
      <Stack spacing={3}>
        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'stretch', sm: 'center' }}
          spacing={2}
        >
          <Stack direction="row" spacing={2} alignItems="center">
            <Avatar sx={{ width: 56, height: 56, bgcolor: 'primary.main' }}>
              <PersonOutlineRoundedIcon />
            </Avatar>
            <Box>
              <Typography variant="h5" component="h2" fontWeight={700}>
                {profile.full_name}
              </Typography>
              <Typography color="text.secondary">{profile.email}</Typography>
            </Box>
          </Stack>
          <Button
            variant="outlined"
            startIcon={<EditOutlinedIcon />}
            onClick={onEdit}
          >
            Редактировать профиль
          </Button>
        </Stack>

        <Stack
          className="profile-details-grid"
          direction={{ xs: 'column', sm: 'row' }}
          spacing={3}
        >
          <Box>
            <Typography variant="caption" color="text.secondary">Телефон</Typography>
            <Typography fontWeight={600}>{profile.phone || 'Не указан'}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Специализация</Typography>
            <Typography fontWeight={600}>{profile.specialization || 'Не указана'}</Typography>
          </Box>
        </Stack>

        <Box>
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
            Роли
          </Typography>
          {roles.length ? (
            <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
              {roles.map((role) => (
                <Chip key={role.role_id} label={role.name} size="small" variant="outlined" />
              ))}
            </Stack>
          ) : (
            <Typography fontWeight={600}>Не назначены</Typography>
          )}
        </Box>
      </Stack>
    </Paper>
  )
}

export default ProfileDetails
