import { useEffect, useState } from 'react'
import api, { getApiErrorMessage } from '../api/client.js'
import { useAuth } from '../context/useAuth.js'

export function useAdminAccess() {
  const { token } = useAuth()
  const [access, setAccess] = useState({
    isAdmin: false,
    loading: true,
    error: '',
  })

  useEffect(() => {
    const controller = new AbortController()

    Promise.resolve()
      .then(async () => {
        if (!token) return null

        const { data: profile } = await api.get('/auth/me', {
          signal: controller.signal,
        })
        const { data: person } = await api.get(`/persons/${profile.person_id}`, {
          signal: controller.signal,
        })
        return person
      })
      .then((person) => {
        if (controller.signal.aborted) return
        setAccess({
          isAdmin: person?.roles?.some((role) => role.name === 'admin') ?? false,
          loading: false,
          error: '',
        })
      })
      .catch((error) => {
        if (controller.signal.aborted) return
        setAccess({
          isAdmin: false,
          loading: false,
          error: getApiErrorMessage(error),
        })
      })

    return () => controller.abort()
  }, [token])

  return access
}
