import TrendChart from './TrendChart'
import MetricSummary from './MetricSummary'
import { useState } from 'react'
import { formatDate } from '../utils/formatDate'

function BodyMetrics({ bodyMetrics, onLogNewBodyMetric, onDeleteBodyMetric, onEditBodyMetric, onLogout }) {

    const [selectedMetric, setSelectedMetric] = useState("weight")

    return (
        <section className="body-metrics">
            <h1>Body Metrics</h1>

            <button onClick={onLogout} className='logout-button' type='button'>
                Logout
            </button>

            <div className='chart-selector'>
                <button onClick={() => setSelectedMetric('weight')} className={selectedMetric === 'weight' ? 'chart-button is-active': 'chart-button'} type='button'>
                    Weight
                </button>

                <button onClick={() => setSelectedMetric('waist')} className={selectedMetric === 'waist' ? 'chart-button is-active': 'chart-button'} type='button'>
                    Waist Size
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
                                <div className="body-metric-value">
                                    <span>Waist Size</span>
                                    <p>{bodyMetric.waist == null ? "Not Logged" : `${bodyMetric.waist} in`}</p>
                                    {/* We use loose equality because waist size wasn't a value before, so it is set to undefined rather than null. This causes strict equality to have it display 'Undefined in'*/}
                                </div>
                            </div>
                        </div>
                    </article>

                ))}
            </div>
        </section>)
}

export default BodyMetrics