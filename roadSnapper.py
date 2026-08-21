import json
import requests


def generateRoute(points: list) -> list:
    coordinates = ";".join(f"{lng},{lat}" for lat, lng in points)
    url = f"https://router.project-osrm.org/route/v1/driving/{coordinates}"
    response = requests.get(
        url,
        params={"overview": "full", "geometries": "geojson"},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    routeCoordinates = data["routes"][0]["geometry"]["coordinates"]

    # GeoJSON coordinates are [longitude, latitude]; the rest of the app uses
    # (latitude, longitude).
    return [(lat, lng) for lng, lat in routeCoordinates]

def generateJSONRoute(points: list) -> list:
    route = generateRoute(points)
    data = [
        {"lat": lat, "lng": lng}
        for lat, lng in route
    ]
    return data