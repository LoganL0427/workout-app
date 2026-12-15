
function ExerciseSummary({ workouts, selectedExercise }) {

    const allSets = workouts.flatMap((workout) => // Getting all relevant sets from all workouts into a single, simple variable
        workout.exercises
    ).filter((exercise) =>
        exercise.exercise_name === selectedExercise
    ).flatMap((exercise) =>
        exercise.sets
    )
    const totalSets = allSets.length
    const weightedSets = allSets.filter((set) => set.weight != null)

    const allTimeHeaviestSet = weightedSets.length === 0 ? null : weightedSets.reduce((heaviestSet, currentSet) =>
        heaviestSet.weight > currentSet.weight || (heaviestSet.weight === currentSet.weight && heaviestSet.reps > currentSet.reps) ? heaviestSet : currentSet
    )
    const latestWorkout = workouts.find((workout) =>
        workout.exercises.some((exercise) =>
            exercise.exercise_name === selectedExercise
        )
    )

    const latestExercise = latestWorkout.exercises.find((exercise) =>
        exercise.exercise_name === selectedExercise
    )

    const latestWeightedSets = latestExercise.sets.filter((set) => set.weight != null)

    const mostRecentHeaviestSet = latestWeightedSets.length === 0 ? null : latestWeightedSets.reduce((heaviestSet, currentSet) =>
        heaviestSet.weight > currentSet.weight || (heaviestSet.weight === currentSet.weight && heaviestSet.reps > currentSet.reps) ? heaviestSet : currentSet
    )

    const numberOfWorkoutsWithSelectedExercise = workouts.filter((workout) =>
        workout.exercises.some((exercise) =>
            exercise.exercise_name === selectedExercise
        )
    ).length

    const totalWorkouts = workouts.length

    const percentageOfWorkouts = Math.round((numberOfWorkoutsWithSelectedExercise / totalWorkouts) * 100) // Math.round rounds to nearest whole number

    const allExercises = workouts.flatMap((workout) => workout.exercises)

    const setCountsByExercise = allExercises.reduce((counts, exercise) => {
        const exerciseName = exercise.exercise_name

        counts[exerciseName] = (counts[exerciseName] ?? 0) + exercise.sets.length
        // If a key in the counts object exists for the current exercise name, then we add the number of sets for that exercise to the existing count.
        // If it doesn't exist, it is initialized to 0 and then we add the number of sets for that exercise to it.

        return counts
    }, {}) // This empty set is the initial empty object that will be filled with the counts of sets for each exercise.

    const rankedExercises = Object.entries( // Object.entries converts the object into an array of key-value pairs like [['exercise1', 10] that we can then sort and map over.
        setCountsByExercise).sort(
            ([, countA], [, countB]) => countB - countA // Remember that each entry looks like ['exercise', reps], so this is just comparing the reps, ignoring the exercise name
        ) // If countB < countA, the result will be negative, so sort will keep their positions. Otherwise they swap.

    const selectedExerciseRank = rankedExercises.findIndex((rankedExercise) => rankedExercise[0] === selectedExercise)
    const humanRank = selectedExerciseRank + 1


    const selectedExerciseSetCount = rankedExercises[selectedExerciseRank][1] // We are going to see if multiple exercises have the same number of sets.
    const tiedExercises = rankedExercises.filter((rankedExercise) => rankedExercise[1] === selectedExerciseSetCount) // Total number of exercises with a certain length
    const otherTiedExerciseCount = tiedExercises.length - 1 // Number of tied exercises excluding the one we are looking at
    const tiedRank = rankedExercises.findIndex((rankedExercise) => rankedExercise[1] === selectedExerciseSetCount) + 1
    // Finds an exercise with the same number of sets as the selected exercise and uses that rank rather than having all tied exercises occupy different ranks

    function formatOrdinal(rank) {
        const lastTwoDigits = rank % 100
        if (lastTwoDigits >= 11 && lastTwoDigits <= 13) {
            return `${rank}th`
        }
        const lastDigit = rank % 10
        switch (lastDigit) {
            case 1:
                return `${rank}st`
                break;
            case 2:
                return `${rank}nd`
                break;
            case 3:
                return `${rank}rd`
                break;
            default:
                return `${rank}th`
                break;
        }
    }

    const performanceMessage = tiedRank === 1 ? (
        `${selectedExercise} is your most performed movement${otherTiedExerciseCount > 0 ? (
            otherTiedExerciseCount > 1 ? (
                `, tied with ${otherTiedExerciseCount} other movements`
            ) : (`, tied with ${otherTiedExerciseCount} other movement`)
        ) : "."}`
    ) : (
        otherTiedExerciseCount > 0 ? (
            `${selectedExercise} is your ${formatOrdinal(tiedRank)} most performed movement, tied with ${otherTiedExerciseCount} other movements.`
        ) : (
            `${selectedExercise} is your ${formatOrdinal(humanRank)} most performed movement.`
        )
    )

    return (
        <section className="exercise-summary">
            <article className="exercise-summary-card">
                <h2>Workout Frequency</h2>
                <p className="exercise-summary-value">{`${percentageOfWorkouts}%`}</p>
                <p className="exercise-summary-detail">{`You Have Completed This Movement In ${numberOfWorkoutsWithSelectedExercise}/${totalWorkouts} Workouts`}</p>
            </article>
            <article className="exercise-summary-card">
                <h2>Total Sets</h2>
                <p className="exercise-summary-value">{`${totalSets}`}</p>
                <p className="exercise-summary-detail">{performanceMessage}</p>
            </article>
            <article className="exercise-summary-card">
                <h2>Personal Record</h2>
                {allTimeHeaviestSet
                    ?
                    <>
                        <p className="exercise-summary-value">{`${allTimeHeaviestSet.weight} lbs x ${allTimeHeaviestSet.reps} reps`}</p>
                        <p className="exercise-summary-detail">{`Your All-Time Personal Record For This Movement Is ${allTimeHeaviestSet.weight} lbs For ${allTimeHeaviestSet.reps} Reps`}</p>
                    </>
                    :
                    <>
                        <p className="exercise-summary-value">N/A</p>
                        <p className="exercise-summary-detail">No weighted sets logged yet.</p>
                    </>
                }
            </article>
            <article className="exercise-summary-card">
                <h2>Recent Record</h2>

                {mostRecentHeaviestSet
                    ?
                    <>
                        <p className="exercise-summary-value">{`${mostRecentHeaviestSet.weight} lbs x ${mostRecentHeaviestSet.reps} reps`}</p>
                        <p className="exercise-summary-detail">{`Your Most Recent Heaviest Set Of This Movement Is ${mostRecentHeaviestSet.weight} lbs For ${mostRecentHeaviestSet.reps} Reps`}</p>
                    </>
                    :
                    <>
                        <p className="exercise-summary-value">N/A</p>
                        <p className="exercise-summary-detail">No weighted sets logged yet.</p>
                    </>
                }
            </article>
        </section>
    )
}

export default ExerciseSummary