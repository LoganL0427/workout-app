
export function formatDate(dateString) {
    const [year, month, day] = dateString.split("-").map(Number)
    return new Date(year, month - 1, day).toLocaleDateString("en-US", {
        month: 'long',
        day: 'numeric',
        year: 'numeric',
    })
}