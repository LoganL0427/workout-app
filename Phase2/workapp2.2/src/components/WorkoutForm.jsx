import { useState } from 'react'

function WorkoutForm({ onWorkoutCreated, onCancel }) {

    const [workoutType, setWorkoutType] = useState('')
    const [notes, setNotes] = useState('')
    const [exerciseName, setExerciseName] = useState('')
    const [reps, setReps] = useState("")
    const [weight, setWeight] = useState("")
    const [rpe, setRpe] = useState("")
    const [errorMessage, setErrorMessage] = useState("")

    const workoutData = {
        workout_type: workoutType,
        notes: notes.trim() === "" ? null : notes,
        exercises: [
            {
                exercise_name: exerciseName,
                position: 1,
                sets: [
                    {
                        set_number: 1,
                        reps: Number(reps),
                        weight: weight === "" ? null : Number(weight),
                        rpe: rpe === "" ? null : Number(rpe),
                    },
                ],
            },
        ],
    }

    async function handleSubmit(event) {
        event.preventDefault()

        const token = localStorage.getItem('access_token')

        const response = await fetch('http://127.0.0.1:8000/workouts', {
            method: 'POST',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-type': 'application/json'
            },
            body: JSON.stringify(workoutData)
        })

        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(body.detail)
            return
        }

        await onWorkoutCreated()

    }

    return (
        <form onSubmit={handleSubmit}>
            <h1>Log Workout</h1>

            {errorMessage &&
                (<p className='error-message' role='alert'>
                    {errorMessage}
                </p>)}

            <button type='button' onClick={onCancel}>Back</button>

            <label htmlFor='workout-type'>Workout Type</label> {/* htmlFor means this label is for the input with id='workout-type' */}
            <input id='workout-type' type='text' value={workoutType} onChange={(event) => setWorkoutType(event.target.value)} required />

            <label htmlFor='notes'>Notes</label>
            <input id='notes' type='text' value={notes} onChange={(event) => setNotes(event.target.value)} />

            <label htmlFor='exercise-name'>Exercise</label>
            <input id='exercise-name' type='text' value={exerciseName} onChange={(event) => setExerciseName(event.target.value)} required />

            <label htmlFor='reps'>Reps</label>
            <input id='reps' type='number' value={reps} onChange={(event) => setReps(event.target.value)} required min={1} />

            <label htmlFor='weight'>Weight</label>
            <input id='weight' type='number' value={weight} onChange={(event) => setWeight(event.target.value)} min={0} step={0.1} />

            <label htmlFor='rpe'>Rate of Perceived Exertion (RPE)</label>
            <input id='rpe' type='number' value={rpe} onChange={(event) => setRpe(event.target.value)} min={1} max={10} step={0.1} />

            <button type="submit">Save Workout</button>

        </form>
    )
}

export default WorkoutForm