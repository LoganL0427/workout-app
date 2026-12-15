import { useState } from 'react'

function WorkoutForm({ onWorkoutCreated, onCancel, onWorkoutEdited, workoutToEdit }) {

    const [workoutType, setWorkoutType] = useState(workoutToEdit?.workout_type ?? '')
    const [notes, setNotes] = useState(workoutToEdit?.notes ?? '')
    const [date, setDate] = useState(workoutToEdit?.date ?? "")
    const [errorMessage, setErrorMessage] = useState("")
    const [deletedExerciseIds, setDeletedExerciseIds] = useState([])
    const [deletedSetIds, setDeletedSetIds] = useState([])
    const [exercises, setExercises] = useState(workoutToEdit ? workoutToEdit.exercises.map((exercise) => ({
        id: exercise.id,
        exerciseName: exercise.exercise_name,
        sets: exercise.sets.map((exerciseSet) => ({
            id: exerciseSet.id,
            setNumber: exerciseSet.set_number,
            reps: exerciseSet.reps,
            weight: exerciseSet.weight,
            rpe: exerciseSet.rpe
        }))
    }))

        : [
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

    async function updateExistingExercise(exercise, token) {

        const updatedExerciseData = {
            exercise_name: exercise.exerciseName
        }

        const exerciseResponse = await fetch(`http://127.0.0.1:8000/workout-exercises/${exercise.id}`, {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updatedExerciseData)
        })

        if (!exerciseResponse.ok) {
            throw new Error(`Attempt to edit ${exercise.exerciseName} failed. Please try again.`)
        }
    }

    async function createNewExercise(exercise, exerciseIndex, workoutId, token) {
        const newExerciseData = {
            position: exerciseIndex + 1,
            exercise_name: exercise.exerciseName,
            sets: exercise.sets.map((exerciseSet, setIndex) => ({
                set_number: setIndex + 1,
                reps: Number(exerciseSet.reps),
                weight: exerciseSet.weight === "" ? null : Number(exerciseSet.weight),
                rpe: exerciseSet.rpe === "" ? null : Number(exerciseSet.rpe)
            })
            )
        }

        const exerciseResponse = await fetch(`http://127.0.0.1:8000/workouts/${workoutId}/exercises`, {
            method: 'POST',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(newExerciseData)
        })

        if (!exerciseResponse.ok) {
            throw new Error(`Attempt to insert ${exercise.exerciseName} failed. Please try again.`)
        }
    }

    async function deleteExistingExercise(exerciseId, token) {
        const exerciseResponse = await fetch(`http://127.0.0.1:8000/workout-exercises/${exerciseId}`, {
            method: 'DELETE',
            headers: {
                Authorization: `Bearer ${token}`,
            }
        })

        if (!exerciseResponse.ok) {
            throw new Error(`Attempt to delete exercise failed. Please try again.`)
        }
    }

    async function updateExistingSet(exerciseSet, token) {

        const updatedSetData = {
            reps: exerciseSet.reps,
            weight: exerciseSet.weight,
            rpe: exerciseSet.rpe
        }

        const setResponse = await fetch(`http://127.0.0.1:8000/exercise-sets/${exerciseSet.id}`, {
            method: 'PATCH',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updatedSetData)
        })

        if (!setResponse.ok) {
            throw new Error("Failed to edit set. Please try again.")
        }

    }

    async function createNewSet(exerciseSet, setIndex, exerciseId, token) {

        const newSetData = {
            set_number: setIndex + 1,
            reps: Number(exerciseSet.reps),
            weight: exerciseSet.weight === "" ? null : Number(exerciseSet.weight),
            rpe: exerciseSet.rpe === "" ? null : Number(exerciseSet.rpe)
        }

        const setResponse = await fetch(`http://127.0.0.1:8000/workout-exercises/${exerciseId}/sets`, {
            method: 'POST',
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(newSetData)
        })

        if (!setResponse.ok) {
            throw new Error("Attempt to insert set failed. Please try again.")
        }

    }

    async function deleteExistingSet(setId, token) {
        const setResponse = await fetch(`http://127.0.0.1:8000/exercise-sets/${setId}`, {
            method: 'DELETE',
            headers: {
                Authorization: `Bearer ${token}`,
            }
        })

        if (!setResponse.ok) {
            throw new Error(`Attempt to delete set failed. Please try again.`)
        }
    }

    async function handleSubmit(event) {
        event.preventDefault()
        setErrorMessage("")

        const workoutData = {
            workout_type: workoutType,
            notes: notes.trim() === "" ? null : notes,
            date: date === "" ? null : date,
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

        const existingExercises = exercises.filter((exercise) => exercise.id)
        // Filter out exercises that have an id, meaning they already exist in the database and need to be updated rather than created.

        const addedExercises = exercises.map((exercise, exerciseIndex) => ({ exercise, exerciseIndex })).filter(({ exercise }) => !exercise.id)
        // Remember, exerciseIndex is found inherently in the map function. It starts at 0 and increments by 1 for each exercise. 
        // We need this so we can assign the correct relative position to the new exercises when we send them to the backend.

        const existingSets = existingExercises.flatMap( // flatmap means for each exercise, get its set and put it into a single array of sets. 
            // This is necessary because we need to update all existing sets for all existing exercises.
            (exercise) => exercise.sets
        ).filter((exerciseSet) => exerciseSet.id) // We can now filter because flatmap has created a single array of sets.

        const addedSets = existingExercises.flatMap(
            (exercise) => exercise.sets.map((exerciseSet, setIndex) => ({ exercise, exerciseSet, setIndex }))
            // We need to map the sets to include the exercise they belong to, so we can send the correct exercise id to the backend when creating new sets.
        ).filter(({ exerciseSet }) => !exerciseSet.id)

        const updatedWorkoutData = {
            date: date === "" ? null : date,
            workout_type: workoutType,
            notes: notes.trim() === "" ? null : notes,
        }

        const payload = isEditing ? updatedWorkoutData : workoutData

        const token = localStorage.getItem('access_token')

        const workoutResponse = await fetch(url, {
            method: currentMethod,
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        })

        const workoutBody = await workoutResponse.json()

        if (!workoutResponse.ok) {
            setErrorMessage(
                Array.isArray(workoutBody.detail)
                    ? workoutBody.detail.map((error) => error.msg).join(", ")
                    : workoutBody.detail
            )
            return
        }

        if (isEditing) {
            try {
                await Promise.all(
                    deletedSetIds.map((setId) =>
                        deleteExistingSet(setId, token)
                    )
                )
                await Promise.all(
                    deletedExerciseIds.map((exerciseId) =>
                        deleteExistingExercise(exerciseId, token)
                    )
                )
                await Promise.all( // Promise.all waits for every existing-exercise update request to finish before continuing.
                    existingExercises.map((exercise) => // In simple terms, this is saying "for each exercise in the existingExercises array, 
                        // call the updateExistingExercise function with the exercise and token as arguments"
                        updateExistingExercise(exercise, token)
                    )
                )
                await Promise.all(
                    existingSets.map((exerciseSet) =>
                        updateExistingSet(exerciseSet, token)
                    )
                )
                await Promise.all(
                    addedExercises.map(({ exercise, exerciseIndex }) => // You must destructure because addedExercises is an array of objects with two 
                        // properties rather than just the exercise itself like we did with existingExercises.
                        createNewExercise(exercise, exerciseIndex, workoutToEdit.id, token)
                    )
                )
                await Promise.all(
                    addedSets.map(({ exercise, exerciseSet, setIndex }) =>
                        createNewSet(exerciseSet, setIndex, exercise.id, token)
                    )
                )
                // The order of these promises actually matters. We need to delete sets before deleting exercises, and we need to update existing exercises before 
                // creating new sets for them. Otherwise, we will get errors from the backend.
            } catch (error) {
                setErrorMessage(error.message)
                return
            }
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

        const exerciseToRemove = exercises[exerciseIndex]
        const exerciseId = exerciseToRemove.id

        if (exerciseId) {
            setDeletedExerciseIds((currentDeletedIds) => [...currentDeletedIds, exerciseId])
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

        const setToRemove = exercises[exerciseIndex].sets[setIndex]
        const setId = setToRemove.id

        if (setId) {
            setDeletedSetIds((currentDeletedSetIds) => [...currentDeletedSetIds, setId])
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

            <label htmlFor="date">Date</label>
            <input
                id="date"
                type="date"
                value={date}
                onChange={(event) => setDate(event.target.value)}
            />

            <label htmlFor='workout-type'>Workout Type</label> {/* htmlFor means this label is for the input with id='workout-type' */}
            <input id='workout-type' type='text' value={workoutType} onChange={(event) => setWorkoutType(event.target.value)} required />

            <label htmlFor='notes'>Notes</label>
            <input id='notes' type='text' value={notes} onChange={(event) => setNotes(event.target.value)} />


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



            <button type="submit" className='primary-button'>
                Save Workout
            </button>

        </form>
    )
}

export default WorkoutForm
