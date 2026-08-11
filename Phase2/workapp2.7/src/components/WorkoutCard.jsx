

function WorkoutCard({ workout, isExpanded, onToggle, onDelete, onEditWorkout }) {

    function formatDate(dateString) {
        const [year, month, day] = dateString.split("-").map(Number)
        // Splits date whereever it sees '-' changing "2026-07-26" into ['2026', '07', '26'], and .map(Number) runs Number on each string converting them to numbers

        return new Date(year, month - 1, day).toLocaleDateString("en-US", {
            // Creating new date object, and js counts months from 0 to 11, so we have to subtract one from the month to get the actual month.
            // "en-Us" formats the date to the United States typical structure (Month Date, Year).
            month: 'long',
            day: 'numeric',
            year: 'numeric',
        })
    }

    return (
        <article className="workout-card">
            <div className="workout-summary">
                <div className="workout-summary-buttons">
                    <button
                        type="button"
                        className={isExpanded ? "workout-toggle is-expanded" : "workout-toggle"}
                        onClick={onToggle}
                        aria-expanded={isExpanded} // Tells screen readers if the details are opened
                        aria-label="Toggle Workout Details" // Screen reader telling what the button does
                    >
                        ▶
                    </button>

                    <button
                        type="button"
                        className="delete-workout"
                        onClick={onDelete}
                        aria-label="Delete Workout"
                    >
                        ❌
                    </button>

                    <button 
                    onClick={() => onEditWorkout(workout)} 
                    type='button'
                    className="edit-workout"
                    aria-label="Edit Workout">
                        ✏️
                    </button>
                </div>

                <div className="workout-summary-content">
                    <h2>{workout.workout_type}</h2>
                    <p>{workout.notes}</p>
                    <p>{formatDate(workout.date)}</p>
                </div>
            </div>


            {isExpanded && (
                <section className="workout-details">
                    {workout.exercises.map((exercise) => (
                        <section key={exercise.id} className="exercise-details">
                            <h3>
                                {exercise.position}. {exercise.exercise_name}
                            </h3>
                            {exercise.sets.map((exerciseSet) => (
                                <section key={exerciseSet.id} className="set-details">
                                    <p>
                                        <strong>Set {exerciseSet.set_number}</strong>
                                    </p>
                                    <p>
                                        {exerciseSet.reps} reps · {exerciseSet.weight ?? "N/A"} lbs · RPE of {exerciseSet.rpe ?? "N/A"}
                                    </p>
                                </section>
                            ))}
                        </section>
                    ))}
                </section>
            )}
        </article>
    )
}

export default WorkoutCard