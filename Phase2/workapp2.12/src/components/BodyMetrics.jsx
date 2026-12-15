import TrendChart from './TrendChart'
import MetricSummary from './MetricSummary'
import { useState } from 'react'
import { formatDate } from '../utils/formatDate'
import { poundsToKilograms, inchesToCentimeters } from '../utils/systemConversions'

function BodyMetrics({ bodyMetrics, onLogNewBodyMetric, onDeleteBodyMetric, onEditBodyMetric, onLogout, unitSystem }) {

    const [selectedMetric, setSelectedMetric] = useState("weight")
    const [expandedBodyMetricId, setExpandedBodyMetricId] = useState(null)

    function toggleBodyMetric(bodyMetricId) {
        setExpandedBodyMetricId((currentId) => currentId === bodyMetricId ? null : bodyMetricId)
    }

    return (
        <section className="body-metrics">
            <h1>Body Metrics</h1>

            <button onClick={onLogout} className='logout-button' type='button'>
                Logout
            </button>

            <div className='chart-selector'>
                <button onClick={() => setSelectedMetric('weight')} className={selectedMetric === 'weight' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Weight
                </button>
                <button onClick={() => setSelectedMetric('waist')} className={selectedMetric === 'waist' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Waist
                </button>
                <button onClick={() => setSelectedMetric('chest')} className={selectedMetric === 'chest' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Chest
                </button>
                <button onClick={() => setSelectedMetric('shoulders')} className={selectedMetric === 'shoulders' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Shoulders
                </button>
                <button onClick={() => setSelectedMetric('left_arm')} className={selectedMetric === 'left_arm' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Left Arm
                </button>
                <button onClick={() => setSelectedMetric('right_arm')} className={selectedMetric === 'right_arm' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Right Arm
                </button>
                <button onClick={() => setSelectedMetric('hips')} className={selectedMetric === 'hips' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Hips
                </button>
                <button onClick={() => setSelectedMetric('left_thigh')} className={selectedMetric === 'left_thigh' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Left Thigh
                </button>
                <button onClick={() => setSelectedMetric('right_thigh')} className={selectedMetric === 'right_thigh' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Right Thigh
                </button>
                <button onClick={() => setSelectedMetric('left_calf')} className={selectedMetric === 'left_calf' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Left Calf
                </button>
                <button onClick={() => setSelectedMetric('right_calf')} className={selectedMetric === 'right_calf' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Right Calf
                </button>
                <button onClick={() => setSelectedMetric('neck')} className={selectedMetric === 'neck' ? 'chart-button is-active' : 'chart-button'} type='button'>
                    Neck
                </button>
            </div>

            <button type="button" onClick={onLogNewBodyMetric} className="log-body-metric-button">
                Log New Measurement
            </button>

            <TrendChart bodyMetrics={bodyMetrics} selectedMetric={selectedMetric} />

            <MetricSummary bodyMetrics={bodyMetrics} selectedMetric={selectedMetric} />

            <div className="body-metric-list">
                {bodyMetrics.length === 0 && (
                    <p>
                        No Measurements Logged Yet
                    </p>
                )}
                {bodyMetrics.map((bodyMetric) => {
                    const isExpanded = bodyMetric.id === expandedBodyMetricId

                    const measurementOptions = [ // Having this in a list allows us to easily filter out measurements that are not logged.
                        { label: "Weight", value: bodyMetric.weight, unit: "lbs" },
                        { label: "Height", value: bodyMetric.height, unit: "in" },
                        { label: "Waist", value: bodyMetric.waist, unit: "in" },
                        { label: "Chest", value: bodyMetric.chest, unit: "in" },
                        { label: "Shoulders", value: bodyMetric.shoulders, unit: "in" },
                        { label: "Hips", value: bodyMetric.hips, unit: "in" },
                        { label: "Left Arm", value: bodyMetric.left_arm, unit: "in" },
                        { label: "Right Arm", value: bodyMetric.right_arm, unit: "in" },
                        { label: "Left Thigh", value: bodyMetric.left_thigh, unit: "in" },
                        { label: "Right Thigh", value: bodyMetric.right_thigh, unit: "in" },
                        { label: "Left Calf", value: bodyMetric.left_calf, unit: "in" },
                        { label: "Right Calf", value: bodyMetric.right_calf, unit: "in" },
                        { label: "Neck", value: bodyMetric.neck, unit: "in" },
                    ]

                    const loggedMeasurements = measurementOptions.filter((measurement) =>
                        measurement.value != null
                    )

                    const firstThreeMeasurements = loggedMeasurements.slice(0, 3) // Makes a new array starting at index 0 and ending at index 2 without modifying the original array.
                    const measurementsToDisplay = isExpanded ? loggedMeasurements : firstThreeMeasurements

                    return (
                        <article key={bodyMetric.id} className="body-metric-card">
                            <div className="body-metric-summary">
                                <div className="body-metric-buttons">
                                    {loggedMeasurements.length > 3 && (
                                        <button
                                            type="button"
                                            className={isExpanded ? "body-metric-toggle is-expanded" : "body-metric-toggle"}
                                            onClick={() => toggleBodyMetric(bodyMetric.id)}
                                            aria-expanded={isExpanded} // Tells screen readers if the details are opened
                                            aria-label="Toggle Body Metric Details" // Screen reader telling what the button does
                                        >
                                            ▶
                                        </button>
                                    )
                                    }
                                    <button onClick={() => onDeleteBodyMetric(bodyMetric.id)} type="button" className="delete-body-metric">
                                        ❌
                                    </button>
                                    <button onClick={() => onEditBodyMetric(bodyMetric)} type='button' className="edit-body-metric">
                                        ✏️
                                    </button>
                                </div>
                                <div className="body-metric-content">
                                    <h2>{formatDate(bodyMetric.date)}</h2>
                                    {measurementsToDisplay.map((measurement) => {
                                        const displayValue = unitSystem === "imperial" ? measurement.value : measurement.unit === 'lbs' ? poundsToKilograms(measurement.value) : inchesToCentimeters(measurement.value)
                                        const displayUnit = unitSystem === 'imperial' ? measurement.unit : measurement.unit === 'lbs' ? 'kg' : 'cm'
                                        return (
                                            <div className='body-metric-value' key={measurement.label}>
                                                <p>{measurement.label}</p>
                                                <p>{displayValue.toFixed(1)} {displayUnit}</p>
                                            </div>
                                        )
                                    })}
                                </div>
                            </div>
                        </article>
                    )
                })}
            </div>
        </section>)
}

export default BodyMetrics