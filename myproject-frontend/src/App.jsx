import { useEffect } from 'react'
import { Link, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { Private, useAuth } from './auth.jsx'
import About from './pages/About.jsx'
import Admin from './pages/Admin.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Landing from './pages/Landing.jsx'
import MentorChat from './pages/MentorChat.jsx'
import Mentors from './pages/Mentors.jsx'
import Profile from './pages/Profile.jsx'
import SignIn from './pages/SignIn.jsx'

function Header() {
  const { user, leave } = useAuth()
  const navigate = useNavigate()
  return (
    <header className="top">
      <Link to="/" className="brand">
        <img src={`${import.meta.env.BASE_URL}mark.svg`} alt="" width="30" height="30" />
        PathFinders
      </Link>
      <nav aria-label="Main">
        <NavLink to="/assessment">AI mentor</NavLink>
        <NavLink to="/mentors">People</NavLink>
        {user ? (
          <>
            <NavLink to="/dashboard">My trails</NavLink>
            {user.is_staff && <NavLink to="/manage">Manage</NavLink>}
            <NavLink to="/profile">{user.first_name || 'Profile'}</NavLink>
            <button type="button" className="plain" onClick={() => leave().then(() => navigate('/'))}>
              Sign out
            </button>
          </>
        ) : (
          <>
            <NavLink to="/about">About</NavLink>
            <NavLink to="/login">Sign in</NavLink>
          </>
        )}
      </nav>
    </header>
  )
}

export default function App() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])
  return (
    <>
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/about" element={<About />} />
          <Route path="/mentors" element={<Mentors />} />
          <Route path="/login" element={<SignIn key="in" />} />
          <Route path="/register" element={<SignIn key="up" registering />} />
          <Route path="/assessment" element={<Private><MentorChat /></Private>} />
          <Route path="/dashboard" element={<Private><Dashboard /></Private>} />
          <Route path="/profile" element={<Private><Profile /></Private>} />
          <Route path="/manage" element={<Private staff><Admin /></Private>} />
          <Route
            path="*"
            element={
              <section className="page narrow">
                <h1>This trail doesn’t go anywhere</h1>
                <p>The page may have moved. <Link to="/">Go back to the start</Link>.</p>
              </section>
            }
          />
        </Routes>
      </main>
      <footer>
        <p>PathFinders is a student project from Kathmandu. <Link to="/about">Meet the team</Link></p>
      </footer>
    </>
  )
}
