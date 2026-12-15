import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip
} from 'recharts'
import { memo } from 'react' // memo is different from useMemo insomuch that memo just compares the most recent props to the ones it received before them, and 
// re-renders if there is a difference between the versions. 

function ProgressChart({ progressData, selectedExerciseName, chartType }) {

    function ProgressTooltip({ active, payload }) {

        if (!active || !payload.length) {
            return null
        }

        const point = payload[0].payload // payload is an array of data points, and we want the first one, which is the one being hovered over. 
        // The payload of that point contains the data for that point, which we can access with payload[0].payload.


        return (
            <div className='point-data'>
                <p>{point.date}</p>
                <p>{point.weight}</p>
                <p>{point.reps}</p>
            </div>
        )

    }

    return (
        <section className="progress-chart">
            <h2>{`${selectedExerciseName} ${chartType === 'weight' ? 'Weight' : 'Reps'} History`}</h2>
            <ResponsiveContainer width="100%" height={420}>
                <LineChart data={progressData}>
                    <XAxis dataKey='date' />
                    <YAxis dataKey={chartType} />
                    <Tooltip formatter={(value) => [`${value} ${chartType === 'weight' ? 'lbs' : 'Reps'}`, chartType === 'weight' ? 'Weight' : 'Reps']} />
                    <CartesianGrid strokeDasharray="3 3" />
                    <Line type='linear' dataKey={chartType} stroke='var(--accent)' strokeWidth={2} />
                </LineChart>
            </ResponsiveContainer>
        </section>
    )
}

export default memo(ProgressChart)