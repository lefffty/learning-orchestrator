import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import ApplicationsPage from '../pages/applications/ApplicationsPage.jsx'
import api from '../api/client.js'

vi.mock('../api/client.js', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
  },
  getApiErrorMessage: vi.fn((error) => (
    error?.response?.data?.detail || error?.message || 'Ошибка API'
  )),
}))

const admin = {
  person_id: 7,
  full_name: 'Администратор',
  roles: [{ role_id: 1, name: 'admin' }],
}

const teacher = {
  person_id: 12,
  full_name: 'Анна Петрова',
  roles: [{ role_id: 2, name: 'teacher' }],
}

const application = {
  application_id: 51,
  student_id: 9,
  teacher_id: null,
  admin_id: null,
  course_id: 20,
  created_at: '2026-12-03T10:00:00Z',
  verified: false,
  agreed_price: '1500.00',
  agreed_lesson_count: 8,
}

afterEach(() => {
  cleanup()
  vi.clearAllMocks()
})

describe('назначение преподавателя заявке', () => {
  it('lets an admin assign a teacher from the teacher role list', async () => {
    api.get.mockImplementation(async (path) => {
      if (path === '/applications/') return { data: [application] }
      if (path === '/courses/') {
        return {
          data: [{
            course_id: 20,
            name: 'Алгебра',
            description: 'Курс алгебры',
            price: '1500.00',
            lesson_count: 8,
          }],
        }
      }
      if (path === '/auth/me') return { data: admin }
      if (path === `/persons/${admin.person_id}`) {
        return { data: { roles: admin.roles } }
      }
      if (path === '/persons/') return { data: [admin, teacher] }
      if (path === `/applications/${application.application_id}`) {
        return { data: application }
      }
      throw new Error(`Unexpected API request: GET ${path}`)
    })
    const assignedApplication = { ...application, teacher_id: teacher.person_id }
    api.patch.mockResolvedValue({ data: assignedApplication })

    render(
      <MemoryRouter>
        <ApplicationsPage />
      </MemoryRouter>,
    )

    expect(await screen.findByRole('heading', { name: 'Реестр заявок' }))
      .toBeInTheDocument()
    fireEvent.click(await screen.findByRole('button', { name: 'Просмотр' }))
    const dialog = await screen.findByRole('dialog', { name: 'Заявка #51' })
    await screen.findByRole('button', { name: 'Назначить преподавателя' })

    fireEvent.mouseDown(screen.getByRole('combobox', { name: 'Преподаватель' }))
    fireEvent.click(await screen.findByRole('option', { name: teacher.full_name }))
    fireEvent.click(screen.getByRole('button', { name: 'Назначить преподавателя' }))

    await waitFor(() => {
      expect(api.patch).toHaveBeenCalledWith(
        `/applications/${application.application_id}/assign-teacher`,
        { teacher_id: teacher.person_id },
      )
    })
    expect(await within(dialog).findByRole('button', {
      name: 'Сменить преподавателя',
    })).toBeDisabled()
  })
})
