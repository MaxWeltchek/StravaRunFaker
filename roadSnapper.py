import json
import requests

pointCache = {}

def generateRoute(points: list) -> list:
    coordinates = ";".join(f"{lng},{lat}" for lat, lng in points)
    if coordinates in pointCache:
        print("using cached points")
        routeCoordinates = pointCache[coordinates]["routes"][0]["geometry"]["coordinates"]
    else:
        url = f"https://router.project-osrm.org/route/v1/driving/{coordinates}"
        response = requests.get(
            url,
            params={"overview": "full", "geometries": "geojson"},
            timeout=30,
        )
        if response.status_code == 200:
            data = response.json()
            pointCache[coordinates] = data
            routeCoordinates = data["routes"][0]["geometry"]["coordinates"]
        else:
            routeCoordinates = f"OSRM Error: {response.status_code}"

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