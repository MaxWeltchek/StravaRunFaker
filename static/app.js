const map = L.map('map').setView([40.74900500842057, -73.98562387627122], 13)
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map)

map.on("click", handleMapClick)

const polyLinePoints = []
const markedPoints = []
const markedPointsCoordinates = []
let routeLine = L.polyline(polyLinePoints, {color: "red", weight: 4}).addTo(map)

function handleMapClick(event) {
    const { lat, lng } = event.latlng
    polyLinePoints.push([lat, lng])
    routeLine.setLatLngs(polyLinePoints)
    markedPoints.push(L.marker([lat, lng]).addTo(map))
    markedPointsCoordinates.push([lat, lng])
}


function clearMarkedPoints() {
    for (const point of markedPoints) {
        point.remove()
    }
    markedPoints.length = 0
    markedPointsCoordinates.length = 0
    polyLinePoints.length = 0
    routeLine.setLatLngs(polyLinePoints)
}

function clearLastPoint() {
    polyLinePoints.pop()
    markedPoints.pop().remove()
    markedPointsCoordinates.pop()
    routeLine.setLatLngs(polyLinePoints)
}

async function sendPoints() {
    const durationHours = document.getElementById('hours').value
    const durationMinutes = document.getElementById('minutes').value
    const durationSeconds = document.getElementById('seconds').value

    const date = document.getElementById('start-date').value
    const utcTime = new Date(date).getTime() / 1000

    const payload = {
        heartRateNoise: document.getElementById('heart-rate-noise').value,
        duration: durationHours * 3600 + durationMinutes * 60 + durationSeconds,
        start: utcTime,
        points: polyLinePoints
    }
    const response = await fetch("/api/v1/points", {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
    const results = await response.text();
    downloadXML(results)
}

async function snapPoints() {
    try {
        const payload = {points: markedPointsCoordinates};
        const response = await fetch("/api/v1/snap", {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        const results = await response.json();
        console.log("received response")
        console.log(results)
        polyLinePoints.length = 0
        for (const point of results) {
            polyLinePoints.push(point)
        }
        routeLine.setLatLngs(polyLinePoints)
        console.log("updated polyline to snapped locations")
    } catch (error) {
        console.log(error)
    }
}

function downloadXML(xml, filename = 'route.gpx') {
    const blob = new Blob([xml], { type: 'application/xml' })
    const url = URL.createObjectURL(blob);

    const link = document.getElementById("download-button");
    link.href = url;
}

const snapButton = document.querySelector('#snap-button')
snapButton.addEventListener('click', snapPoints)
const generateButton = document.querySelector('#generate-button')
generateButton.addEventListener("click", sendPoints)
const deleteLastButton = document.querySelector('#delete-last-button')
deleteLastButton.addEventListener('click', clearLastPoint)
const resetButton = document.querySelector('#reset-button')
resetButton.addEventListener('click', clearMarkedPoints)