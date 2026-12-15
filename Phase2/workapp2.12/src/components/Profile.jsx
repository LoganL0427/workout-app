import { useState, useEffect } from "react"
import ProfileEmailForm from "./ProfileEmailForm"
import ProfilePasswordForm from "./ProfilePasswordForm"

function Profile({ profile, setProfile }) {

    const [isEditingEmail, setIsEditingEmail] = useState(false)
    const [isEditingPassword, setIsEditingPassword] = useState(false)
    const [successMessage, setSuccessMessage] = useState("")
    const [errorMessage, setErrorMessage] = useState("")


    if (!profile) {
        return null
    }

    function handleEmailUpdated(updatedProfile) {
        setProfile(updatedProfile)
        setIsEditingEmail(false)
        setSuccessMessage("Email Successfully Updated.")
    }

    function handlePasswordUpdated(updatedProfile) {
        setProfile(updatedProfile)
        setIsEditingPassword(false)
        setSuccessMessage("Password Successfully Updated.")
    }

    function handleEmailFormCancel() {
        setIsEditingEmail(false)
    }

    function handlePasswordFormCancel() {
        setIsEditingPassword(false)
    }

    async function handleUnitSystemChange(newUnitSystem) {
        setErrorMessage("")
        const token = localStorage.getItem('access_token')

        const response = await fetch('http://127.0.0.1:8000/profile/unit-system', {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ unit_system: newUnitSystem })
        })

        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(body.detail)
            return
        }

        setProfile(body)
    }

    useEffect(() => {
        if (!successMessage) {
            return
        }

        const timeoutId = setTimeout(() => { // This function will run after 3 seconds, and it will clear the success message.
            setSuccessMessage("")
        }, 3000)

        return () => clearTimeout(timeoutId)
    }, [successMessage]) // adding successMessage here means "whenever successMessage changes, run this effect".
    // if you leave it empty, it will only run once when the component is first rendered.

    return (
        <>

            {successMessage && ( // You dont have to do '!= ""' because an empty string is falsy, and a non-empty string is truthy.
                <p className="success-message">{successMessage}</p>
            )}

            {errorMessage && <p className="error-message">{errorMessage}</p>}

            {!isEditingEmail && !isEditingPassword && (
                <section className="profile-settings">
                    <h1>Profile Settings</h1>
                    <div className="unit-system-buttons">
                        <button type='button' className={profile.unit_system === 'imperial' ? 'unit-system-button is-active' : 'unit-system-button'} onClick={() => handleUnitSystemChange('imperial')}>
                            Imperial
                        </button>
                        <button type='button' className={profile.unit_system === 'metric' ? 'unit-system-button is-active' : 'unit-system-button'} onClick={() => handleUnitSystemChange('metric')}>
                            Metric
                        </button>
                    </div>
                    <h2>Username</h2>
                    <p>{profile.username}</p>
                    <h2>Email</h2>
                    <p>{profile.email}</p>
                    <button type="button" onClick={() => setIsEditingEmail(true)} className="profile-nav-button">
                        Change Email
                    </button>
                    <button type="button" onClick={() => setIsEditingPassword(true)} className="profile-nav-button">
                        Change Password
                    </button>
                </section>)
            }
            {isEditingEmail && !isEditingPassword && <ProfileEmailForm currentEmail={profile.email} onCancel={handleEmailFormCancel} onEmailUpdated={handleEmailUpdated} />}
            {isEditingPassword && !isEditingEmail && <ProfilePasswordForm onCancel={handlePasswordFormCancel} onPasswordUpdated={handlePasswordUpdated} />}
        </>
    )
}

export default Profile