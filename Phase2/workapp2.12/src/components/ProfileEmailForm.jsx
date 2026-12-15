import { useState } from "react";

function ProfileEmailForm({ currentEmail, onCancel, onEmailUpdated }) {
    const [updatedEmail, setUpdatedEmail] = useState("")
    const [errorMessage, setErrorMessage] = useState("")

    async function handleSubmit(event) {
        event.preventDefault()
        setErrorMessage("")

        const token = localStorage.getItem('access_token')

        const response = await fetch('http://127.0.0.1:8000/profile/email', {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({email: updatedEmail})
        })

        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(body.detail)
            return
        }

        await onEmailUpdated(body)
    }

    return (
        <form onSubmit={handleSubmit} className="profile-email-form">
            <h1>Change Email</h1>

            {errorMessage && (
                <p className="error-message">{errorMessage}</p>
            )}

            <button type='button' onClick={onCancel} className="back-button">Back</button>
            <span>Current Email: {currentEmail}</span>
            <label htmlFor="updated-email">New Email:</label>
            <input
                id="updated-email"
                type="email"
                value={updatedEmail}
                onChange={(event) => setUpdatedEmail(event.target.value)}
            />
            <button className="primary-button" type="submit">Save Email</button>
        </form>
    )
}

export default ProfileEmailForm