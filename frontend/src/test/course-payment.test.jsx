import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
  waitFor,
} from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import App from '../App.jsx'
import api from '../api/client.js'

vi.mock('../api/client.js', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
  getApiErrorMessage: vi.fn((error) => (
    error?.response?.data?.detail || error?.message || 'Ошибка API'
  )),
}))

const profile = {
  person_id: 7,
  full_name: 'Тестовый пользователь',
  email: 'test@example.com',
}

const course = {
  course_id: 12,
  name: 'Алгебра',
  description: 'Курс алгебры',
  price: '1500.00',
  lesson_count: 8,
}

const application = {
  application_id: 51,
  student_id: profile.person_id,
  course_id: course.course_id,
  verified: true,
  agreed_price: '1500.00',
}

const payment = {
  payment_id: 25,
  application_id: application.application_id,
  amount: '1500.00',
  payment_date: '2026-12-03T10:00:00Z',
  status: 'pending',
}

function renderApp(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  )
}

function mockAuthenticatedGet({ isAdmin = false, courses = [], payments = [], applications = [] } = {}) {
  api.get.mockImplementation(async (path) => {
    if (path === '/auth/me') return { data: profile }
    if (path === `/persons/${profile.person_id}`) {
      return {
        data: {
          roles: isAdmin ? [{ role_id: 1, name: 'admin' }] : [],
        },
      }
    }
    if (path === '/courses/') return { data: courses }
    if (path === '/payments/') return { data: payments }
    if (path === '/applications/') return { data: applications }
    throw new Error(`Unexpected API request: GET ${path}`)
  })
}

afterEach(() => {
  cleanup()
  sessionStorage.clear()
  vi.clearAllMocks()
})

describe('реестр курсов', () => {
  it('создаёт и редактирует курс', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ isAdmin: true, courses: [course] })
    const newCourse = {
      ...course,
      course_id: 13,
      name: 'Геометрия',
      description: 'Курс геометрии',
    }
    const editedCourse = { ...course, description: 'Обновлённое описание' }
    api.post.mockResolvedValue({ data: newCourse })
    api.patch.mockResolvedValue({ data: editedCourse })

    renderApp('/courses')

    expect(await screen.findByRole('heading', { name: 'Курсы' })).toBeInTheDocument()
    fireEvent.click(await screen.findByRole('button', { name: 'Новый курс' }))
    fireEvent.change(screen.getByLabelText(/Название курса/), {
      target: { value: newCourse.name },
    })
    fireEvent.change(screen.getByLabelText(/Описание/), {
      target: { value: newCourse.description },
    })
    fireEvent.change(screen.getByLabelText(/Стоимость, ₽/), {
      target: { value: '1500' },
    })
    fireEvent.change(screen.getByLabelText(/Количество занятий/), {
      target: { value: '8' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Сохранить' }))

    expect(api.post).toHaveBeenCalledWith('/courses/', {
      name: 'Геометрия',
      description: 'Курс геометрии',
      price: 1500,
      lesson_count: 8,
    })
    expect(await screen.findByText('Геометрия')).toBeInTheDocument()
    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', {
      name: 'Редактировать курс Алгебра',
    }))
    fireEvent.change(screen.getByLabelText(/Описание/), {
      target: { value: editedCourse.description },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Сохранить' }))

    expect(api.patch).toHaveBeenCalledWith('/courses/12', {
      name: 'Алгебра',
      description: 'Обновлённое описание',
      price: 1500,
      lesson_count: 8,
    })
    expect(await screen.findByText('Обновлённое описание')).toBeInTheDocument()
  })

  it('показывает отказ удаления курса и оставляет подтверждение открытым', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ isAdmin: true, courses: [course] })
    api.delete.mockRejectedValue({
      response: { data: { detail: 'Нельзя удалить курс, по которому есть заявки' } },
    })

    renderApp('/courses')

    fireEvent.click(await screen.findByRole('button', {
      name: 'Удалить курс Алгебра',
    }))
    const dialog = screen.getByRole('dialog', { name: 'Удалить курс?' })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Удалить' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'Нельзя удалить курс, по которому есть заявки',
    )
    expect(dialog).toBeInTheDocument()
    expect(screen.getByText('Алгебра')).toBeInTheDocument()
  })

  it('не показывает управление курсами пользователю без роли администратора', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ courses: [course] })

    renderApp('/courses')

    expect(await screen.findByText('Алгебра')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Новый курс' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', {
      name: 'Редактировать курс Алгебра',
    })).not.toBeInTheDocument()
  })
})

describe('страница оплат', () => {
  it('создаёт платёж по согласованной сумме своей заявки', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ applications: [application] })
    api.post.mockResolvedValue({ data: payment })

    renderApp('/payments')

    fireEvent.click(await screen.findByRole('button', { name: 'Создать платёж' }))
    const dialog = screen.getByRole('dialog', { name: 'Создать платёж' })
    fireEvent.mouseDown(within(dialog).getByRole('combobox', { name: 'Заявка' }))
    fireEvent.click(await screen.findByRole('option', { name: /Заявка #51/ }))
    fireEvent.click(within(dialog).getByRole('button', { name: 'Создать платёж' }))

    expect(api.post).toHaveBeenCalledWith('/payments/', {
      application_id: 51,
      amount: 1500,
    })
    expect(await screen.findByText('Ожидает подтверждения')).toBeInTheDocument()
  })

  it('показывает ошибку создания платежа, не закрывая форму', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ applications: [application] })
    api.post.mockRejectedValue({
      response: { data: { detail: 'Нельзя оплатить неподтвержденную заявку' } },
    })

    renderApp('/payments')

    fireEvent.click(await screen.findByRole('button', { name: 'Создать платёж' }))
    const dialog = screen.getByRole('dialog', { name: 'Создать платёж' })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Создать платёж' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'Нельзя оплатить неподтвержденную заявку',
    )
    expect(dialog).toBeInTheDocument()
  })

  it('позволяет администратору подтвердить платёж', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ isAdmin: true, payments: [payment] })
    api.patch.mockResolvedValue({ data: { ...payment, status: 'confirmed' } })

    renderApp('/payments')

    fireEvent.click(await screen.findByRole('button', {
      name: 'Подтвердить оплату 25',
    }))

    expect(api.patch).toHaveBeenCalledWith('/payments/25/confirm')
    expect(await screen.findByText('Подтверждена')).toBeInTheDocument()
  })

  it('не показывает подтверждение платежа пользователю без роли администратора', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ payments: [payment] })

    renderApp('/payments')

    expect(await screen.findByText('Ожидает подтверждения')).toBeInTheDocument()
    expect(screen.queryByRole('button', {
      name: 'Подтвердить оплату 25',
    })).not.toBeInTheDocument()
  })
})
