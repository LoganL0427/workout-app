import { useState } from "react";

function ProfilePasswordForm({ onCancel, onPasswordUpdated }) {

    const [currentPassword, setCurrentPassword] = useState("")
    const [newPassword, setNewPassword] = useState("")
    const [errorMessage, setErrorMessage] = useState("")

    async function handleSubmit(event) {
        event.preventDefault()
        setErrorMessage("")

        const token = localStorage.getItem('access_token')

        const response = await fetch('http://127.0.0.1:8000/profile/password', {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        })
        
        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(body.detail)
            return
        }

        await onPasswordUpdated(body)
    }

    return (
        <form className="profile-password-form" onSubmit={handleSubmit}>
            <h1>Change Password</h1>

            {errorMessage && (
                <p className="error-message">{errorMessage}</p>
            )}

            <button type='button' onClick={onCancel} className="back-button">Back</button>
            <label htmlFor="current-password">Re-enter Current Password</label>
            <input
                id="current-password"
                type="password"
                value={currentPassword}
                onChange={(event) => setCurrentPassword(event.target.value)}
            />
            <label htmlFor="new-password">New Password</label>
            <input
                id="new-password"
                type="password"
                value={newPassword}
                onChange={(event) => setNewPassword(event.target.value)}
            />

            <button type="submit" className="primary-button">
                Save Password
            </button>
        </form>
    )
}

export default ProfilePasswordForm