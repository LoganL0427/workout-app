import { formatDate } from "../utils/formatDate"
import { metricConfig } from "../utils/metricConfig"

function MetricSummary({ bodyMetrics, selectedMetric }) {

    const metricsWithValue = bodyMetrics.filter((metric) => metric[selectedMetric] != null)
    const selectedMetricConfig = metricConfig[selectedMetric]

    if (metricsWithValue.length === 0) {
        return null
    }

    const latestMetric = metricsWithValue[0]
    const previousMetric = metricsWithValue[1]



    const difference = previousMetric ? latestMetric[selectedMetric] - previousMetric[selectedMetric] : null

    return (
        <section className="metric-summary">
            <h2>Recent {selectedMetricConfig.label} Summary</h2>
            <>
                <p className="metric-summary-value">{`${latestMetric[selectedMetric]} ${selectedMetricConfig.unit} As Of ${formatDate(latestMetric.date)}`}</p>
                    {previousMetric &&
                        (
                            <p className="metric-summary-change">
                                {difference === 0
                                    ? "No Change Since Previous Measurement."
                                    : `${difference > 0 ? "Up" : "Down"} ${Math.abs(difference).toFixed(1)} ${selectedMetricConfig.unit} Since Previous Measurement On ${formatDate(previousMetric.date)}`
                                }   {/* toFixed trunactes at a specified decimal. */}
                            </p>
                        )}
            </>
        </section>
    )
}

export default MetricSummary