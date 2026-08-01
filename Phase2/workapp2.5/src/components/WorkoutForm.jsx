import { useState } from 'react'

function WorkoutForm({ onWorkoutCreated, onCancel, onWorkoutEdited, workoutToEdit }) {

    const [workoutType, setWorkoutType] = useState(workoutToEdit?.workout_type ?? '')
    const [notes, setNotes] = useState(workoutToEdit?.notes ?? '')
    const [date, setDate] = useState(workoutToEdit?.date ?? "")
    const [errorMessage, setErrorMessage] = useState("")
    const [exercises, setExercises] = useState([
        {
            exerciseName: "",
            sets: [
                {
                    reps: "",
                    weight: "",
                    rpe: "",
                },
            ],
        },
    ])
    const isEditing = workoutToEdit !== null
    const url = isEditing
        ? `http://127.0.0.1:8000/workouts/${workoutToEdit.id}`
        : "http://127.0.0.1:8000/workouts"
    const currentMethod = isEditing ? 'PATCH' : 'POST'

    async function handleSubmit(event) {
        event.preventDefault()
        setErrorMessage("")

        const workoutData = {
            workout_type: workoutType,
            notes: notes.trim() === "" ? null : notes,
            exercises: exercises.map((exercise, exerciseIndex) => ({ // Have to use map to create the list of exercises 
                position: exerciseIndex + 1,
                exercise_name: exercise.exerciseName,
                sets: exercise.sets.map((exerciseSet, setIndex) => ({ // Have to use map to create the list of sets
                    set_number: setIndex + 1,
                    reps: Number(exerciseSet.reps),
                    weight: exerciseSet.weight === "" ? null : Number(exerciseSet.weight),
                    rpe: exerciseSet.rpe === "" ? null : Number(exerciseSet.rpe)
                }))
            }))
        }

        const tempUpdatedData = {
            date: date === "" ? null : date,
            workout_type: workoutType,
            notes: notes.trim() === "" ? null : notes
        }

        const payload = isEditing ? tempUpdatedData : workoutData

        const token = localStorage.getItem('access_token')

        const response = await fetch(url, {
            method: currentMethod,
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        })

        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(
                Array.isArray(body.detail)
                    ? body.detail.map((error) => error.msg).join(", ")
                    : body.detail
            )
            return
        }

        if (isEditing) {
            await onWorkoutEdited()
        } else {
            await onWorkoutCreated()
        }

    }

    // Updating exercise name
    function updateExerciseName(exerciseIndex, value) {
        setExercises((currentExercises) => // update setter function which replaces one value (current exercises array) with an updated one
            currentExercises.map((exercise, index) =>  // creates new array
                index === exerciseIndex ? { ...exercise, exerciseName: value } : exercise // If index is the same as the index that was initially passed, 
                // update the name of exercise. Otherwise, do nothing to exercise.
            )
        )
    }

    function addExercise() {
        setExercises((currentExercises) =>
            [
                ...currentExercises,
                {
                    exerciseName: "",
                    sets: [
                        {
                            reps: "",
                            weight: "",
                            rpe: ""
                        }
                    ]
                }
            ]
        )
    }

    function removeExercise(exerciseIndex) {
        if (exercises.length === 1) {
            setErrorMessage("A Workout Must Have At Least One Exercise.")
            return
        }

        setExercises((currentExercises) =>
            currentExercises.filter((exercise, index) =>
                index !== exerciseIndex
            )
        )
    }

    function removeSet(exerciseIndex, setIndex) {
        if (exercises[exerciseIndex].sets.length === 1) {
            setErrorMessage("An Exercise Must Have At Least One Set")
            return
        }
        setExercises((currentExercises) =>
            currentExercises.map((exercise, index) =>
                index === exerciseIndex ?
                    {
                        ...exercise,
                        sets: exercise.sets.filter((exerciseSet, currentSetIndex) =>
                            currentSetIndex !== setIndex
                        )
                    } : exercise
            )
        )
    }

    // Updating set reps, weight, and rpe
    function updateSet(exerciseIndex, setIndex, field, value) {
        setExercises((currentExercises) =>
            currentExercises.map((exercise, index) =>
                index === exerciseIndex ? {
                    ...exercise, sets: exercise.sets.map((exerciseSet, index) =>
                        index === setIndex ? { ...exerciseSet, [field]: value } : exerciseSet
                        // field means that it updates the property which was passed to the updateSet function as field. if reps was passed, it updates the specific set reps.
                    )
                } : exercise
            )
        )
    }

    function addSet(exerciseIndex) {
        setExercises((currentExercises) =>
            currentExercises.map((exercise, index) =>
                index === exerciseIndex ? {
                    ...exercise, // All the rest of the exercise information
                    sets: [
                        ...exercise.sets, // All previous sets
                        {
                            reps: "",
                            weight: "",
                            rpe: ""
                        },
                    ]
                } : exercise
            )
        )
    }

    return (
        <form onSubmit={handleSubmit} className='workout-form'>
            <h1 className='workout-header'>Log Workout</h1>

            {errorMessage &&
                (<p className='error-message' role='alert'>
                    {errorMessage}
                </p>)}

            <button type='button' onClick={onCancel} className='back-button'>Back</button>

            {isEditing && (
                <>
                    <label htmlFor="date">Date</label>
                    <input
                        id="date"
                        type="date"
                        value={date}
                        onChange={(event) => setDate(event.target.value)}
                    />
                </>
            )}

            <label htmlFor='workout-type'>Workout Type</label> {/* htmlFor means this label is for the input with id='workout-type' */}
            <input id='workout-type' type='text' value={workoutType} onChange={(event) => setWorkoutType(event.target.value)} required />

            <label htmlFor='notes'>Notes</label>
            <input id='notes' type='text' value={notes} onChange={(event) => setNotes(event.target.value)} />

            {!isEditing && (
                <>
                    {exercises.map((exercise, exerciseIndex) /* exerciseIndex is how we will automatically in/decrement positions */ => (
                        <section key={exerciseIndex} className='exercise-section'>
                            <label>Exercise</label>
                            <input
                                type="text"
                                value={exercise.exerciseName}
                                onChange={(event) => updateExerciseName(exerciseIndex, event.target.value)}
                                required
                            />

                            {exercise.sets.map((exerciseSet, setIndex) => (
                                <section key={setIndex} className='set-section'>
                                    <label>Reps</label>
                                    <input
                                        type="number"
                                        value={exerciseSet.reps}
                                        onChange={(event) => updateSet(exerciseIndex, setIndex, "reps", event.target.value)}
                                        min={1}
                                        required
                                    />
                                    <label>Weight</label>
                                    <input
                                        type="number"
                                        value={exerciseSet.weight}
                                        onChange={(event) => updateSet(exerciseIndex, setIndex, "weight", event.target.value)}
                                        min={0}
                                        step={0.1}
                                    />
                                    <label>R.P.E.</label>
                                    <input
                                        type="number"
                                        value={exerciseSet.rpe}
                                        onChange={(event) => updateSet(exerciseIndex, setIndex, "rpe", event.target.value)}
                                        min={1}
                                        max={10}
                                        step={0.1}
                                    />

                                    <button type="button" onClick={() => removeSet(exerciseIndex, setIndex)} className='remove-button'>
                                        Remove Set
                                    </button>

                                </section>
                            ))}

                            <div className='exercise-actions'>
                                <button type="button" onClick={() => addSet(exerciseIndex)} className='add-button'>
                                    Add Another Set
                                </button>

                                <button type="button" onClick={() => removeExercise(exerciseIndex)} className='remove-button'>
                                    Remove Exercise
                                </button>
                            </div>
                        </section>
                    ))}

                    <button type="button" onClick={addExercise} className='add-button'> {/* If there is nothing passed to a function, we dont need the arrow function format. */}
                        Add Another Exercise
                    </button>
                </>
            )}

            <button type="submit" className='primary-button'>
                Save Workout
            </button>

        </form>
    )
}

export default WorkoutForm
