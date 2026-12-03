import { Outlet } from 'react-router-dom'
import MainNavigation from './MainNavigation.jsx'

function AuthenticatedLayout() {
  return (
    <>
      <MainNavigation />
      <Outlet />
    </>
  )
}

export default AuthenticatedLayout
