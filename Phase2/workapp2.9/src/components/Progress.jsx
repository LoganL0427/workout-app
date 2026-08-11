import { useState, useMemo, useRef } from "react"
import ProgressChart from "./ProgressChart"

function Progress({ workouts }) {

    const [selectedExercise, setSelectedExercise] = useState("")
    const [searchQuery, setSearchQuery] = useState("")
    const [searchErrorMessage, setSearchErrorMessage] = useState("")
    const [searchFocus, setSearchFocus] = useState(false)
    const searchInputRef = useRef(null)

    const exerciseNames = [
        ...new Set( // We use the spread operator because Set is not an array, and we want to convert it back to an array, but we have to use a set because we want to remove duplicates first.
            workouts.flatMap((workout) => workout.exercises).map((exercise) => exercise.exercise_name)
        )
    ]

    const matchingExercises = exerciseNames.filter((exerciseName) =>
        exerciseName.toLowerCase().includes(searchQuery.toLowerCase())
    )


    const progressData = useMemo(() => { // useMemo allows us to determine when to recalculate/re-render the progressData variable, 
        // so it isn't automatically re-rendered every time a key is entered.
        const workoutsWithSelectedExercise = workouts.filter((workout) => // Filters to find workouts with the selected exercise.
            workout.exercises.some((exercise) => exercise.exercise_name === selectedExercise) // .some just checks if at least one of something exists in an array
        )
        return workoutsWithSelectedExercise.map((workout) => { // We return here because we want to return an array of objects, which will be the data for the progress chart.
            // outer return here is the final result of progress data. 
            const selectedExerciseEntry = workout.exercises.find((exercise) =>
                exercise.exercise_name === selectedExercise
            )

            const weightedSets = selectedExerciseEntry.sets.filter((exerciseSet) => exerciseSet.weight != null)

            if (weightedSets.length === 0) {
                return null
            }

            const heaviestSet = weightedSets.reduce((heaviestSet, currentSet) =>
                currentSet.weight > heaviestSet.weight ? currentSet : heaviestSet
            )

            return { // Inner return is the point on the graph
                date: workout.date,
                weight: heaviestSet.weight,
                reps: heaviestSet.reps
            }
        }
        ).filter((point) => point != null).reverse()
    }, [workouts, selectedExercise]) // These are the variables which we set that determine when to recalculate/re-render the progressData variable. 
    // If these variables change, then the progressData variable will be recalculated/re-rendered.

    function handleExerciseSearch(event) {
        event.preventDefault()

        const matchedExercise = exerciseNames.find((exerciseName) =>
            exerciseName.toLowerCase() === searchQuery.toLowerCase().trim()
        )

        if (matchedExercise) {
            setSearchErrorMessage("")
            setSelectedExercise(matchedExercise)
            setSearchFocus(false)
            searchInputRef.current.blur()
        } else {
            setSearchErrorMessage("No Results Found.")
            setSelectedExercise("")
        }
    }

    return (
        <section className="progress">
            <h1>Progress</h1>

            <form className="progress-search" onSubmit={handleExerciseSearch}>


                <label htmlFor="exercise-search">Search exercises</label>
                <div className="search-container">
                    <input
                        id="exercise-search"
                        type="text"
                        placeholder="Search your logged exercises..."
                        value={searchQuery}
                        onChange={(event) => setSearchQuery(event.target.value)}
                        onFocus={() => setSearchFocus(true)}
                        onBlur={() => setSearchFocus(false)}
                        autoComplete="off"
                        autoCorrect="off"
                        spellCheck={false}
                        ref={searchInputRef}
                    />
                    <button type="submit">
                        Search
                    </button>
                </div>

                {searchFocus === true && (
                    <div className="exercise-suggestions">
                        {matchingExercises.map((exerciseName) => (
                            <button type="button" key={exerciseName} onMouseDown={(event) => event.preventDefault()} onClick={() => {
                                // We need onMouseDown because onClick will fire after the input loses focus, which will cause the suggestions to disappear before the click event can be registered.
                                setSelectedExercise(exerciseName)
                                setSearchQuery(exerciseName)
                                setSearchErrorMessage("")
                                setSearchFocus(false)
                                searchInputRef.current.blur()
                                // This map function is used to display the matching exercises as buttons, and when a button is clicked, 
                                // it sets the selected exercise and updates the search query to match the selected exercise.
                            }}>
                                {exerciseName}
                            </button>
                        ))}
                    </div>
                )}
                </form>

                {searchErrorMessage !== "" && (<p className="notice-message">{searchErrorMessage}</p>)}

                {searchErrorMessage === "" && (
                    <>
                        {selectedExercise === "" && (<p className="notice-message">Search for and select an exercise, and a progress chart will appear here</p>)}

                        {selectedExercise !== "" && progressData.length === 0 && (
                            <p>Functionality for exercises with no logged weights has yet to be implemented.</p>
                        )}

                        {selectedExercise !== "" && progressData.length !== 0 && <ProgressChart progressData={progressData} selectedExerciseName={selectedExercise} />}
                    </>
                )}
        </section>
    )
}

export default Progress