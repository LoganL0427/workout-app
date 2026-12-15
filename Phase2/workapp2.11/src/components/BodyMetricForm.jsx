import { useState } from 'react'

function BodyMetricForm({ onCancel, onBodyMetricCreated, onBodyMetricEdited, bodyMetricToEdit }) {

    const [weight, setWeight] = useState(bodyMetricToEdit?.weight ?? "")
    const [height, setHeight] = useState(bodyMetricToEdit?.height ?? "")
    const [waist, setWaist] = useState(bodyMetricToEdit?.waist ?? "")
    const [chest, setChest] = useState(bodyMetricToEdit?.chest ?? "")
    const [shoulders, setShoulders] = useState(bodyMetricToEdit?.shoulders ?? "")
    const [hips, setHips] = useState(bodyMetricToEdit?.hips ?? "")
    const [leftArm, setLeftArm] = useState(bodyMetricToEdit?.left_arm ?? "")
    const [rightArm, setRightArm] = useState(bodyMetricToEdit?.right_arm ?? "")
    const [leftThigh, setLeftThigh] = useState(bodyMetricToEdit?.left_thigh ?? "")
    const [rightThigh, setRightThigh] = useState(bodyMetricToEdit?.right_thigh ?? "")
    const [leftCalf, setLeftCalf] = useState(bodyMetricToEdit?.left_calf ?? "")
    const [rightCalf, setRightCalf] = useState(bodyMetricToEdit?.right_calf ?? "")
    const [neck, setNeck] = useState(bodyMetricToEdit?.neck ?? "")
    const [date, setDate] = useState(bodyMetricToEdit?.date ?? "")
    // The ? before the attribute means "if this exists, access this attribute." Without this, it would crash if the value was null because 
    // you cannot attempt to access an attribute of a null value.
    const [errorMessage, setErrorMessage] = useState("")
    const isEditing = bodyMetricToEdit !== null // Just useful for quickly checking if were in editing mode or not.
    const url = isEditing
        ? `http://127.0.0.1:8000/body-metrics/${bodyMetricToEdit.id}`
        : "http://127.0.0.1:8000/body-metrics"
    const currentMethod = isEditing ? 'PATCH' : 'POST'

    async function handleSubmit(event) {
        event.preventDefault()
        setErrorMessage("")

        const bodyMetricData = {
            weight: weight === "" ? null : Number(weight),
            height: height === "" ? null : Number(height),
            waist: waist === "" ? null : Number(waist),
            chest: chest === "" ? null : Number(chest),
            shoulders: shoulders === "" ? null : Number(shoulders),
            hips: hips === "" ? null : Number(hips),
            left_arm: leftArm === "" ? null : Number(leftArm),
            right_arm: rightArm === "" ? null : Number(rightArm),
            left_thigh: leftThigh === "" ? null : Number(leftThigh),
            right_thigh: rightThigh === "" ? null : Number(rightThigh),
            left_calf: leftCalf === "" ? null : Number(leftCalf),
            right_calf: rightCalf === "" ? null : Number(rightCalf),
            neck: neck === "" ? null : Number(neck),
            date: date === "" ? null : date
        }

        const token = localStorage.getItem('access_token')

        const response = await fetch(url, {
            method: currentMethod,
            headers: {
                Authorization: `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(bodyMetricData)
        })

        const body = await response.json()

        if (!response.ok) {
            setErrorMessage(
                Array.isArray(body.detail)
                    ? body.detail.map((error) => error.msg.replace(/^Value error,\s*/, '')).join(", ")
                    // "/.../" part creates a text pattern. "^" means only at the beginning of the message. "\s*" means zero or more whitespace characters.
                    // '' means to replace what is specified with just an empty string. This replacement just makes it so 'Value error' isnt displayed on the 
                    // frontend error message.
                    : body.detail
            )
            return
        }

        if (isEditing) {
            await onBodyMetricEdited()
        } else {
            await onBodyMetricCreated()
        }

    }

    return (
        <>
            <form className='body-metric-form' onSubmit={handleSubmit}>

                <h1 className='body-metric-header'>
                    {bodyMetricToEdit ? 'Edit Measurement' : 'Log New Measurement'}
                </h1>

                {errorMessage &&
                    (<p className='error-message' role='alert'>
                        {errorMessage}
                    </p>)}

                <button type='button' onClick={onCancel} className='back-button'>Back</button>

                <label>Date</label>
                <input
                    type='date'
                    value={date}
                    onChange={(event) => setDate(event.target.value)} // Without this, you cannot send a custom date. It will always send null
                />

                <label>Height</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={height}
                    onChange={(event) => setHeight(event.target.value)}
                />

                <label>Weight</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={weight}
                    onChange={(event) => setWeight(event.target.value)}
                />

                <label>Waist</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={waist}
                    onChange={(event) => setWaist(event.target.value)}
                />

                <label>Chest</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={chest}
                    onChange={(event) => setChest(event.target.value)}
                />

                <label>Shoulders</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={shoulders}
                    onChange={(event) => setShoulders(event.target.value)}
                />

                <label>Left Arm</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={leftArm}
                    onChange={(event) => setLeftArm(event.target.value)}
                />

                <label>Right Arm</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={rightArm}
                    onChange={(event) => setRightArm(event.target.value)}
                />

                <label>Hips</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={hips}
                    onChange={(event) => setHips(event.target.value)}
                />

                <label>Left Thigh</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={leftThigh}
                    onChange={(event) => setLeftThigh(event.target.value)}
                />

                <label>Right Thigh</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={rightThigh}
                    onChange={(event) => setRightThigh(event.target.value)}
                />

                <label>Left Calf</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={leftCalf}
                    onChange={(event) => setLeftCalf(event.target.value)}
                />

                <label>Right Calf</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={rightCalf}
                    onChange={(event) => setRightCalf(event.target.value)}
                />

                <label>Neck</label>
                <input
                    type='number'
                    min={0.1}
                    step={0.1}
                    value={neck}
                    onChange={(event) => setNeck(event.target.value)}
                />

                <button type="submit" className='primary-button'>
                    Save Body Measurements
                </button>
            </form>
        </>
    )
}

export default BodyMetricForm