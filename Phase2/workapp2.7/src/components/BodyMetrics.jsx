import WeightChart from './WeightChart'

function BodyMetrics({ bodyMetrics, onLogNewBodyMetric, onDeleteBodyMetric, onEditBodyMetric, onLogout }) {

    // Function from WorkoutCard.jsx file
    function formatDate(dateString) {
        const [year, month, day] = dateString.split("-").map(Number)
        return new Date(year, month - 1, day).toLocaleDateString("en-US", {
            month: 'long',
            day: 'numeric',
            year: 'numeric',
        })
    }

    return (
        <section className="body-metrics">
            <h1>Body Metrics</h1>

            <button onClick={onLogout} className='logout-button' type='button'>
                Logout
            </button>

            <button type="button" onClick={onLogNewBodyMetric} className="log-body-metric-button">
                Log New Measurement
            </button>

            <WeightChart bodyMetrics={bodyMetrics}/>

            <div className="body-metric-list">
                {bodyMetrics.length === 0 && (
                    <p>
                        No Measurements Logged Yet
                    </p>
                )}
                {bodyMetrics.map((bodyMetric) => (
                    <article key={bodyMetric.id} className="body-metric-card">
                        <div className="body-metric-summary">
                            <div className="body-metric-buttons">
                                <button onClick={() => onDeleteBodyMetric(bodyMetric.id)} type="button" className="delete-body-metric">
                                    ❌
                                </button>
                                <button onClick={() => onEditBodyMetric(bodyMetric)} type='button' className="edit-body-metric">
                                    ✏️
                                </button>
                            </div>
                            <div className="body-metric-content">
                                <h2>{formatDate(bodyMetric.date)}</h2>
                                <div className="body-metric-value">
                                    <span>Weight</span>
                                    <p>{bodyMetric.weight === null ? "Not Logged" : `${bodyMetric.weight} lbs`}</p>
                                </div>
                                <div className="body-metric-value"> {/* We separate the two divs so we can display them side by side. */}
                                    <span>Height</span>
                                    <p>{bodyMetric.height === null ? "Not Logged" : `${bodyMetric.height} in`}</p>
                                </div>
                            </div>
                        </div>
                    </article>

                ))}
            </div>
        </section>)
}

export default BodyMetrics