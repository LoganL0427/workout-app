import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip
} from 'recharts'

function WeightChart({ bodyMetrics }) {

    const weightData = bodyMetrics.filter((metric) => metric.weight !== null).reverse()
    // Gets rid of all measurements which do not log weight, and reverses it so we can graph it oldest to newest from left to right
    if (weightData.length === 0) {
        return <p>No weight measurements logged yet... Log your weight over time to see a chart here!</p>
    }

    return (
        <section className='weight-chart'>
            <h2>Weight History</h2>
            <ResponsiveContainer width="100%" height={300}>
                <LineChart data={weightData}>
                    <XAxis dataKey='date' />
                    <YAxis dataKey='weight' unit='lbs'/>
                    <Tooltip formatter={(value) => [`${value} lbs`, "Weight"]}/>
                    <CartesianGrid strokeDasharray="3 3" />
                    <Line type='linear' dataKey='weight' stroke='var(--accent)' strokeWidth={2} />
                </LineChart>
            </ResponsiveContainer>
        </section>
    )
}

export default WeightChart