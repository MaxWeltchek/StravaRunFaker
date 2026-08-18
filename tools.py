import math
import numpy as np
import random

def haversine(lat1, lng1, lat2, lng2) -> float:
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
    dLat = lat2 - lat1
    dLng = lng2 - lng1
    a = (math.sin(dLat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dLng / 2) ** 2)
    r = 6371000.0 #meters
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return r * c #distance in meters

def interpolatePoint(point1: tuple, point2: tuple, t: float) -> tuple:
    lat1, lng1 = point1[0], point1[1]
    lat2, lng2 = point2[0], point2[1]
    lat = lat1 + t * (lat2 - lat1)
    lng = lng1 + t * (lng2 - lng1)
    return lat, lng

#t is the percent of the way from 1 to 2, t=0.25 means 25% of the way from 1 to 2
def findPointAlongPolyline(points: list, segmentLengths: list, distance: float) -> tuple:
    walkingTotal = 0
    endNode = -1
    for i in range (len(segmentLengths)):
        walkingTotal += segmentLengths[i]
        if walkingTotal == distance:
            return points[i+1]
        elif walkingTotal > distance:
            walkingTotal -= segmentLengths[i]
            endNode = i
            break
    distanceBetweenEndNodeAndNext = haversine(points[endNode][0], points[endNode][1], points[endNode+1][0], points[endNode+1][1])
    t = (distance-walkingTotal)/distanceBetweenEndNodeAndNext
    return interpolatePoint(points[endNode], points[endNode+1], t)

def totalDistance(points: list) -> float:
    total = 0
    for i in range (1, len(points)):
        distance = haversine(lat1=points[i - 1][0], lng1=points[i - 1][1], lat2=points[i][0], lng2=points[i][1])
        total += distance
    return total

def generateNoiseArray(length: int, noiseCoef: float, smoothness: int) -> list:
    minVal, maxVal = -noiseCoef, noiseCoef
    numPoints = max(2, int(length / smoothness))

    xPoints = np.linspace(0, length - 1, numPoints)
    yPoints = np.random.uniform(minVal, maxVal, numPoints)

    x = np.arange(length)
    return np.interp(x, xPoints, yPoints).tolist()

def cherryPick(dataSet: list) -> list:
    cherryPickedData = []
    nextPick = 0
    for i in range (len(dataSet)):
        if i == nextPick:
            cherryPickedData.append(round(dataSet[i]))
            nextPick += round(random.uniform(3,9))
        else:
            cherryPickedData.append(cherryPickedData[i-1])
    return cherryPickedData
