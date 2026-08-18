from test import jsonDump

import json
import requests
import time #for performance testing

#does not follow OSM standard, returns in form of (lat, lng)
def findNearestPoint(lat: float, lng: float) -> tuple:
    response = requests.get(f'https://router.project-osrm.org/nearest/v1/driving/{lng},{lat}?number=1')
    data = response.json()

    nearestLat = data['waypoints'][0]['location'][1]
    nearestLng = data['waypoints'][0]['location'][0]
    return nearestLat, nearestLng

#required parameter is a list of (lat, lng) tuples
def snapPoints(points: list) -> list:
    snappedPoints = []
    for point in points:
        lat, lng = point[0], point[1]
        snappedPoints.append(findNearestPoint(lat, lng))
    return snappedPoints

def generateRoute(points: list) -> list:
    points = snapPoints(points)

    url = "https://router.project-osrm.org/route/v1/driving/"
    for i in range(len(points)):
        lat, lng = points[i][0], points[i][1]
        if not i == len(points) - 1:
            url += f'{lng},{lat};'
        else:
            url += f'{lng},{lat}'
    response = requests.get(url)
    data = response.json()
    waypoints = []
    for waypoint in data['waypoints']:
        #backwards since it returns [lng,lat]
        waypoints.append((waypoint['location'][1], waypoint['location'][0]))
    return waypoints
