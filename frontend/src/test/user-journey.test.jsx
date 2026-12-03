import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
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
  },
  getApiErrorMessage: vi.fn((error) => (
    error?.response?.data?.detail
      || error?.message
      || 'Ошибка API'
  )),
}))

const profile = {
  person_id: 7,
  full_name: 'Тестовый пользователь',
  email: 'test@example.com',
  phone: '+79990000000',
  specialization: 'Математика',
}

const createdProcess = {
  process_id: 92,
  type_process_id: 4,
  type_process_name: 'Обучение',
  application_id: 31,
  created_at: '2026-12-03T10:00:00Z',
  current_state: {
    process_state_id: 10,
    state_id: 1,
    name: 'Начальное',
    short_name: 'START',
    beginning_flag: true,
    ending_flag: false,
  },
}

function renderApp(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  )
}

function mockAuthenticatedGet({ roles = [], processRows = [] } = {}) {
  api.get.mockImplementation(async (path) => {
    if (path === '/auth/me') return { data: profile }
    if (path === `/persons/${profile.person_id}`) return { data: { roles } }
    if (path === '/process-instances/') return { data: processRows }
    if (path === '/applications/') {
      return {
        data: [{
          application_id: 31,
          student_id: profile.person_id,
          course_id: 8,
          verified: true,
        }],
      }
    }
    if (path === '/templates/') {
      return {
        data: [{
          type_process_id: 4,
          name: 'Обучение',
          short_name: 'LEARN',
          version: 1,
          is_published: true,
        }],
      }
    }
    if (path === `/process-instances/${createdProcess.process_id}`) {
      return { data: createdProcess }
    }
    if (path === `/process-instances/${createdProcess.process_id}/trajectory`) {
      return { data: [] }
    }
    if (path === `/process-instances/${createdProcess.process_id}/available-actions`) {
      return { data: [] }
    }
    throw new Error(`Unexpected API request: GET ${path}`)
  })
}

async function openProcessCreateDialog() {
  fireEvent.click(await screen.findByRole('button', { name: 'Создать процесс' }))
  await screen.findByRole('dialog', { name: 'Создать экземпляр процесса' })

  fireEvent.mouseDown(screen.getByRole('combobox', { name: 'Заявка' }))
  fireEvent.click(await screen.findByRole('option', { name: /Заявка #31/ }))

  fireEvent.mouseDown(screen.getByRole('combobox', { name: 'Шаблон процесса' }))
  fireEvent.click(await screen.findByRole('option', { name: /Обучение · версия 1/ }))
}

afterEach(() => {
  cleanup()
  sessionStorage.clear()
})

describe('пользовательский путь', () => {
  it('выполняет вход и открывает главную страницу', async () => {
    api.post.mockResolvedValue({ data: { access_token: 'test-access-token' } })
    mockAuthenticatedGet()

    renderApp('/login')
    fireEvent.change(screen.getByLabelText(/Электронная почта/), {
      target: { value: profile.email },
    })
    fireEvent.change(screen.getByLabelText(/Пароль/), {
      target: { value: 'password123' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Войти в аккаунт' }))

    expect(await screen.findByRole('heading', {
      name: 'Добро пожаловать в «Учебный процесс»!',
    })).toBeInTheDocument()
    expect(screen.queryByText(profile.email)).not.toBeInTheDocument()
    expect(sessionStorage.getItem('access_token')).toBe('test-access-token')
    expect(api.post).toHaveBeenCalledWith(
      '/auth/login',
      expect.any(URLSearchParams),
      expect.objectContaining({
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      }),
    )
  })

  it('показывает ошибку входа при отказе API', async () => {
    api.post.mockRejectedValue({
      response: { data: { detail: 'Неверная почта или пароль' } },
    })

    renderApp('/login')
    fireEvent.change(screen.getByLabelText(/Электронная почта/), {
      target: { value: profile.email },
    })
    fireEvent.change(screen.getByLabelText(/Пароль/), {
      target: { value: 'wrong-password' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Войти в аккаунт' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Неверная почта или пароль',
    )
    expect(screen.getByRole('heading', { name: 'С возвращением' })).toBeInTheDocument()
    expect(sessionStorage.getItem('access_token')).toBeNull()
  })

  it('создаёт процесс по выбранным заявке и шаблону и открывает карточку', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet()
    api.post.mockImplementation(async (path) => {
      if (path === '/process-instances/') return { data: createdProcess }
      throw new Error(`Unexpected API request: POST ${path}`)
    })

    renderApp('/processes')
    await openProcessCreateDialog()
    fireEvent.click(screen.getByRole('button', { name: 'Создать', exact: true }))

    expect(await screen.findByRole('heading', { name: 'Процесс #92' }))
      .toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'История переходов' }))
      .toBeInTheDocument()
    expect(api.post).toHaveBeenCalledWith('/process-instances/', {
      application_id: 31,
      type_process_id: 4,
    })

    fireEvent.click(screen.getByRole('link', {
      name: 'На главную страницу приложения',
    }))
    expect(await screen.findByRole('heading', {
      name: 'Добро пожаловать в «Учебный процесс»!',
    })).toBeInTheDocument()
  })

  it('оставляет форму открытой и показывает отказ API при создании процесса', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet()
    api.post.mockRejectedValue({
      response: { data: { detail: 'У шаблона не настроено начальное состояние' } },
    })

    renderApp('/processes')
    await openProcessCreateDialog()
    fireEvent.click(screen.getByRole('button', { name: 'Создать', exact: true }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'У шаблона не настроено начальное состояние',
    )
    expect(screen.getByRole('dialog', {
      name: 'Создать экземпляр процесса',
    })).toBeInTheDocument()
  })

  it('не загружает административные страницы для пользователя без роли admin', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet()

    renderApp('/templates')

    expect(await screen.findByText(
      'Редактор шаблонов доступен только администраторам.',
    )).toBeInTheDocument()
    await waitFor(() => {
      expect(api.get).not.toHaveBeenCalledWith('/templates/', expect.anything())
    })
    expect(screen.queryByRole('link', { name: 'Шаблоны процессов' })).not.toBeInTheDocument()
  })

  it('не предлагает решения, недоступные роли пользователя', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ roles: [] })

    renderApp(`/processes/${createdProcess.process_id}`)

    expect(await screen.findByRole('heading', { name: 'Процесс #92' }))
      .toBeInTheDocument()
    expect(screen.getByText(
      'Сейчас нет решений, доступных вашей роли в этом состоянии.',
    )).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Продолжить' })).not.toBeInTheDocument()
  })

  it('показывает личные данные и сохраняет изменения в отдельном профиле', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet()
    const updatedProfile = {
      ...profile,
      full_name: 'Обновлённый пользователь',
    }
    api.patch.mockResolvedValue({ data: updatedProfile })

    renderApp('/profile')

    expect(await screen.findByRole('heading', {
      name: 'Профиль пользователя',
    })).toBeInTheDocument()
    expect(await screen.findByText(profile.full_name)).toBeInTheDocument()
    expect(screen.getByText(profile.phone)).toBeInTheDocument()
    expect(screen.queryByText('Добро пожаловать в «Учебный процесс»!'))
      .not.toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Редактировать профиль' }))
    fireEvent.change(screen.getByLabelText(/ФИО/), {
      target: { value: updatedProfile.full_name },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Сохранить изменения' }))

    expect(api.patch).toHaveBeenCalledWith(`/persons/${profile.person_id}`, {
      full_name: updatedProfile.full_name,
      email: profile.email,
      phone: profile.phone,
      specialization: profile.specialization,
    })
    expect(await screen.findByText(updatedProfile.full_name)).toBeInTheDocument()
  })

  it('сохраняет навигацию при переходах между защищёнными страницами', async () => {
    sessionStorage.setItem('access_token', 'test-access-token')
    mockAuthenticatedGet({ roles: [{ role_id: 1, name: 'admin' }] })

    renderApp('/dashboard')

    expect(await screen.findByRole('link', { name: 'Шаблоны процессов' }))
      .toBeInTheDocument()
    fireEvent.click(screen.getByRole('link', { name: 'Профиль' }))

    expect(await screen.findByRole('heading', {
      name: 'Профиль пользователя',
    })).toBeInTheDocument()
    await waitFor(() => {
      expect(api.get.mock.calls.filter(
        ([path]) => path === `/persons/${profile.person_id}`,
      )).toHaveLength(1)
    })
    expect(screen.getByRole('link', { name: 'Шаблоны процессов' }))
      .toBeInTheDocument()
  })
})
