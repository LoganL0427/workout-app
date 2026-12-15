// Added user settings
import { useState } from 'react'
import './App.css'
import WorkoutForm from "./components/WorkoutForm"
import WorkoutCard from './components/WorkoutCard'
import BodyMetrics from './components/BodyMetrics'
import BodyMetricForm from './components/BodyMetricForm'
import Progress from './components/Progress'
import Profile from './components/Profile'

function App() {
  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")
  const [email, setEmail] = useState("")
  const [isRegistering, setIsRegistering] = useState(false)
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [workouts, setWorkouts] = useState([])
  const [bodyMetrics, setBodyMetrics] = useState([])
  const [errorMessage, setErrorMessage] = useState('')
  const [isLoggingWorkout, setIsLoggingWorkout] = useState(false)
  const [isLoggingBodyMetric, setIsLoggingBodyMetric] = useState(false)
  const [expandedWorkoutId, setExpandedWorkoutId] = useState(null)
  const [activeView, setActiveView] = useState('workouts')
  const [editingBodyMetric, setEditingBodyMetric] = useState(null)
  const [editingWorkout, setEditingWorkout] = useState(null)
  const [profile, setProfile] = useState(null)


  async function handleLogin(event) {
    event.preventDefault() // Prevent submitting a form from automatically refreshing the page
    setErrorMessage('')

    // Have to turn the username and password into form data because that is what the backend is expecting in /login definition
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)

    const response = await fetch('http://127.0.0.1:8000/login', { // Send the form data to the backend login endpoint and wait for its response
      method: 'POST',
      body: formData,
    })

    const body = await response.json() // Turns the json response into a js object which can be easily worked with

    if (!response.ok) {
      console.error(body.detail)
      setErrorMessage(body.detail)
      return
    }

    console.log(body)
    localStorage.setItem("access_token", body.access_token)

    await loadProfileSettings()
    await loadWorkouts() // Loads the workouts first
    setIsLoggedIn(true) // After the workouts are loaded, dashboard appears already populated
  }

  async function handleRegister(event) {
    event.preventDefault()
    setErrorMessage('')

    const json_body = { // user creation endpoint expects json rather than form data like the login endpoint. 
      // Remember this is not technically json till we do .stringify
      'username': username,
      'email': email,
      'password': password
    }

    const response = await fetch('http://127.0.0.1:8000/users', {
      method: 'POST',
      headers: {
        "Content-Type": "application/json" // Telling FastAPI that we are sending json
      },
      body: JSON.stringify(json_body), // Converts js object that we created into json text/bytes to be sent
    })

    const body = await response.json()

    if (!response.ok) {
      console.error(body.detail)
      setErrorMessage(body.detail)
      return
    }

    console.log(body)
    setIsRegistering(false)
  }

  async function loadWorkouts() {
    setErrorMessage('')
    const token = localStorage.getItem('access_token')

    const response = await fetch('http://127.0.0.1:8000/workouts', {
      // method: 'GET',  Dont need this because get is the default method of fetch
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const body = await response.json()

    if (!response.ok) {
      console.error(body.detail)
      setErrorMessage(body.detail)
      return
    }

    setWorkouts(body) // Set the workouts state with the retrieved data
  }

  async function loadBodyMetrics() {
    setErrorMessage('')
    const token = localStorage.getItem('access_token')

    const response = await fetch('http://127.0.0.1:8000/body-metrics', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const body = await response.json()

    if (!response.ok) {
      setErrorMessage(body.detail)
      return
    }

    setBodyMetrics(body)
  }

  async function loadProfileSettings() {
    setErrorMessage('')
    const token = localStorage.getItem('access_token')

    const response = await fetch('http://127.0.0.1:8000/profile', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    const body = await response.json()

    if (!response.ok) {
      setErrorMessage(body.detail)
      return
    }

    setProfile(body)
  }

  function handleLogout() {
    localStorage.removeItem('access_token')
    setWorkouts([])
    setIsLoggedIn(false)
    setUsername('')
    setPassword('')
    setEmail('')
    setIsRegistering(false)
    setActiveView('workouts')
  }

  async function handleWorkoutCreated() {
    await loadWorkouts()
    setIsLoggingWorkout(false)
  }

  async function handleBodyMetricsNavigation() {
    await loadBodyMetrics()
    setIsLoggingWorkout(false)
    setIsLoggingBodyMetric(false)
    setEditingBodyMetric(null)
    setActiveView('body-metrics')
  }

  async function handleProfileSettingsNavigation() {
    await loadProfileSettings()
    setIsLoggingWorkout(false)
    setIsLoggingBodyMetric(false)
    setEditingBodyMetric(null)
    setActiveView('profile-settings')
  }

  async function handleWorkoutNavigation() {
    await loadWorkouts()
    setIsLoggingWorkout(false)
    setIsLoggingBodyMetric(false)
    setEditingBodyMetric(null)
    setActiveView('workouts')
  }

  async function handleBodyMetricCreated() {
    await loadBodyMetrics()
    setIsLoggingBodyMetric(false)
  }

  async function handleWorkoutDeleted(workoutId) {
    setErrorMessage('')
    const token = localStorage.getItem("access_token")

    const confirmation = window.confirm("Are you sure you want to delete this workout? This action cannot be undone.")

    if (confirmation === false) {
      return
    }

    const response = await fetch(`http://127.0.0.1:8000/workouts/${workoutId}`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    if (!response.ok) {
      const body = await response.json()
      setErrorMessage(body.detail)
      return
    }

    await loadWorkouts()
  }

  function toggleWorkout(workoutId) {
    setExpandedWorkoutId((id) =>
      id === workoutId ? null : workoutId // If the id is the workout id, toggle it. otherwise, set the id to the workoutId
    )
  }

  async function handleWorkoutEdited() {
    await loadWorkouts()
    setEditingWorkout(null)
  }

  function handleWorkoutFormCancel() {
    setIsLoggingWorkout(false)
    setEditingWorkout(null)
  }

  async function handleBodyMetricDeleted(bodyMetricId) {
    setErrorMessage('')
    const token = localStorage.getItem('access_token')

    const confirmation = window.confirm('Are you sure you want to delete this measurement? This action cannot be undone.')

    if (confirmation === false) {
      return
    }

    const response = await fetch(`http://127.0.0.1:8000/body-metrics/${bodyMetricId}`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    if (!response.ok) {
      const body = await response.json()
      setErrorMessage(body.detail)
      return
    }

    await loadBodyMetrics()
  }

  async function handleBodyMetricEdited() {
    await loadBodyMetrics()
    setEditingBodyMetric(null)
  }

  function handleBodyMetricFormCancel() {
    setEditingBodyMetric(null)
    setIsLoggingBodyMetric(false)
  }

  return (
    <>
      {!isLoggedIn &&
        <form onSubmit={isRegistering ? handleRegister : handleLogin} className='auth-form'>
          <h1>Workout App</h1>
          {errorMessage &&
            (<p className='error-message' role='alert'>
              {errorMessage}
            </p>
            )}
          <label htmlFor="username">Username</label>
          <input placeholder='Enter your username...' id="username" value={username} onChange={(event) => setUsername(event.target.value)} required />
          {/* {value=username} makes the input controlled by React. */}
          {isRegistering && <>
            <label htmlFor="email">Email</label>
            <input placeholder='Enter your email address...' id='email' type='email' value={email} onChange={(event) => setEmail(event.target.value)} required />
          </>}
          <label htmlFor="password">Password</label>
          <input placeholder='Enter your password...' id="password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required />
          <button type="submit" className='primary-button'>{isRegistering ? "Create Account" : "Login"}</button>
          <button type="button" onClick={() => setIsRegistering(!isRegistering)} className='secondary-button'>{isRegistering ? "Return to Login" : "Create an Account"}</button>
        </form>}

      {isLoggedIn && (
        <>
          <nav className='app-navigation'>
            <button type='button' className={activeView === 'workouts' ? 'nav-button is-active' : 'nav-button'} onClick={handleWorkoutNavigation}>
              Workouts
            </button>
            <button type='button' className={activeView === 'body-metrics' ? 'nav-button is-active' : 'nav-button'} onClick={handleBodyMetricsNavigation}>
              Body Metrics
            </button>
            <button type='button' className={activeView === 'progress' ? 'nav-button is-active' : 'nav-button'} onClick={() => setActiveView('progress')}>
              Progress
            </button>
            <button type='button' className={'profile-button'} onClick={handleProfileSettingsNavigation}>
              Profile
            </button>
          </nav>

          {!isLoggingWorkout && editingWorkout === null && activeView === 'workouts' &&
            <section className='dashboard'>
              <h1>My Workouts</h1>

              <button onClick={handleLogout} className='logout-button' type='button'>
                Logout
              </button>

              {workouts.length == 0 && (
                <p>
                  Nothing To See Here... Go Log Some Workouts And They Will Display Here!
                </p>
              )}

              <button onClick={() => setIsLoggingWorkout(true)} className='log-workout-button' type='button'>Log New Workout</button>

              <div className='workout-list'>
                {workouts.map((workout) => (
                  <WorkoutCard key={workout.id} workout={workout} onToggle={() => toggleWorkout(workout.id)} isExpanded={expandedWorkoutId === workout.id}
                    onDelete={() => handleWorkoutDeleted(workout.id)} onEditWorkout={setEditingWorkout} />
                ))}
                {/* onToggle and isExpanded are custom props we created. onToggle just passes workout id to toggleWorkout.
              isExpanded checks if the expanded workout id is the current workout id to set a boolean value depending if the workout is expanded yet or not. */}
              </div>
              {/* map method goes through every workout and creates one jsx result per workout
            article is a html container for one self-contained item, which is one workout in this case
            key is how we give react a unique identifier for each article so it can efficiently update the list
        */}
            </section>}

          {(isLoggingWorkout || editingWorkout !== null) &&
            <WorkoutForm onWorkoutCreated={handleWorkoutCreated} onCancel={handleWorkoutFormCancel} workoutToEdit={editingWorkout} onWorkoutEdited={handleWorkoutEdited} />}
          {/* onWorkoutCreated is just a prop name that we created. it could technically be anything as long as we pass it to the WorkoutForm function. */}
          {/* Workout form displays -> user enters info and clicks submit -> WorkoutForm sends a post request -> handleWorkoutCreated updates and loads dashboard */}
          {/* onCancel unmounts everything and forgets any entered inputs. This is why we don't have to clear inputs when going back on WorkoutForm */}

          {!isLoggingBodyMetric && editingBodyMetric === null && activeView === 'body-metrics' && <BodyMetrics bodyMetrics={bodyMetrics} onLogNewBodyMetric={() => setIsLoggingBodyMetric(true)}
            onDeleteBodyMetric={handleBodyMetricDeleted} onEditBodyMetric={setEditingBodyMetric} onLogout={handleLogout} unitSystem={profile.unit_system} />}

          {(isLoggingBodyMetric || editingBodyMetric) && <BodyMetricForm onBodyMetricCreated={handleBodyMetricCreated}
            onCancel={handleBodyMetricFormCancel} bodyMetricToEdit={editingBodyMetric} onBodyMetricEdited={handleBodyMetricEdited} />}

          {activeView === 'progress' && <Progress workouts={workouts} onLogout={handleLogout} />}
          {activeView === 'profile-settings' && <Profile profile={profile} setProfile={setProfile}/>}
        </>
      )}
    </>
  )
}

export default App
