const map = L.map('map').setView([#lat, #lng], 13)
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map)

map.on("click", handleMapClick)

const polyLinePoints = []

function handleMapClick(event) {
    const lat = event.latlng.lat
    const lng = event.latlng.lng
    console.log(lat, lng)
    polyLinePoints.push([lat, lng])
    const routeLine = L.polyline(polyLinePoints,
        {color: "red", weight: 4}
    )
    routeLine.addTo(map)

    let marker = L.marker([lat, lng]).addTo(map)
}

async function sendPoints() {
    const payload = {points: polyLinePoints}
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
        const payload = {points: polyLinePoints}
        const response = await fetch("/api/v1/snap", {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        const results = await response.json();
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