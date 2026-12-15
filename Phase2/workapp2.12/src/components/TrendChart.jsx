import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip
} from 'recharts'
import { metricConfig } from '../utils/metricConfig'


function TrendChart({ bodyMetrics, selectedMetric }) {

    const metricData = [...bodyMetrics.filter((metric) => metric[selectedMetric] != null)].reverse() 
    // We include the brackets and ellipses to make a copy of the array so we don't mutate the original.
    // Gets rid of all measurements which do not log weight, and reverses it so we can graph it oldest to newest from left to right
    if (metricData.length === 0) {
        return <p>No measurements logged yet...</p>
    }

    const selectedMetricConfig = metricConfig[selectedMetric]

    return (
        <section className='trend-chart'>
            <h2>{selectedMetricConfig.label} History</h2>
            <ResponsiveContainer width="100%" height={300}>
                <LineChart data={metricData}>
                    <XAxis dataKey='date' />
                    <YAxis dataKey={selectedMetric} unit={selectedMetricConfig.unit}/>
                    <Tooltip formatter={(value) => [`${value} ${selectedMetricConfig.unit}`, `${selectedMetricConfig.label}`]}/>
                    <CartesianGrid strokeDasharray="3 3" />
                    <Line type='linear' dataKey={selectedMetric} stroke='var(--accent)' strokeWidth={2} />
                </LineChart>
            </ResponsiveContainer>
        </section>
    )
}

export default TrendChart