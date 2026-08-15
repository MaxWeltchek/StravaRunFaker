from test import jsonDump

import json
import requests
import time #for performance testing

#does not follow OSM standard, returns in form of (lat, lon)
def findNearestPoint(latitude: float, longitude: float) -> tuple:
    response = requests.get(f'https://router.project-osrm.org/nearest/v1/driving/{longitude},{latitude}?number=1')
    data = response.json()

    nearestLatitude = data['waypoints'][0]['location'][1]
    nearestLongitude = data['waypoints'][0]['location'][0]
    return nearestLatitude, nearestLongitude

#required parameter is a list of (lat, lon) tuples
def snapPoints(points: list) -> list:
    snappedPoints = []
    for point in points:
        latitude, longitude = point[0], point[1]
        snappedPoints.append(findNearestPoint(latitude, longitude))
    return snappedPoints

def generateRoute(points: list) -> list:
    points = snapPoints(points)

    url = "https://router.project-osrm.org/route/v1/driving/"
    for i in range(len(points)):
        latitude, longitude = points[i][0], points[i][1]
        if not i == len(points) - 1:
            url += f'{longitude},{latitude};'
        else:
            url += f'{longitude},{latitude}'
    response = requests.get(url)
    data = response.json()
    waypoints = []
    for waypoint in data:
        #backwards since it returns [lon,lat]
        waypoints.append((waypoint['location'][1], waypoint['location'][0]))
    return waypoints
