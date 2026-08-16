from datetime import datetime

import numpy as np
import random
import math

def haversine(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dLat = lat2 - lat1
    dLon = lon2 - lon1
    a = math.sin(dLat/2)**2 + math.cos(lat1 * math.cos(lat2) * math.sin(dLon/2)**2)
    r = 6371.0 #kilometers
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return r * c #distance in km

#speed must be in m/s
def generatePointTimes(
        points: list,
        firstPointTime: datetime,
        baseSpeed: float,
        noiseCoef: float,
        correlationCoef: float,
        minSpeed: float,
        maxSpeed: float,
        seed=None
) -> np.ndarray:
    baseSpeed, minSpeed, maxSpeed = map(lambda x: x/1000, [baseSpeed, minSpeed, maxSpeed])

    rng = np.random.default_rng(seed)
    times = np.empty(len(points))
    times[0] = firstPointTime

    noise = 0.0
    drift = 0.0

    for i in range(1, len(points)):
        drift  += rng.normal(0, noiseCoef)
        drift *= 0.999

        noise = (correlationCoef * noise + np.sqrt(1 - correlationCoef ** 2) * rng.normal(0, noiseCoef))
        pointDistance = haversine(points[i][0], points[i][1], points[i-1][0], points[i-1][1])
        speed = max(min(baseSpeed + drift + noise, maxSpeed), minSpeed)
        newTime = times[i-1] + pointDistance/speed
        times[i] = newTime

    timedPoints = np.empty(len(times))
    for i in range (len(times)):
        timedPoints[i] = (points[i][0], points[i][1], times[i])
    return timedPoints #(lat, lon, time)

#t is the percent of the way from 1 to 2, t=0.25 means 25% of the way from 1 to 2
def interpolatePoint(point1: tuple, point2: tuple, t: float) -> tuple:
    lat1, lon1 = point1
    lat2, lon2 = point2

    lat = lat1 + t * (lat2 - lat1)
    lon = lon1 + t * (lon2 - lon1)
    return lat, lon

#these points must contain time along with location as element 3 (lat, lon, time)
def interpolatePoints(
        points: np.ndarray,
        frequency: float = 1,
        variance: float = 0.1,
) -> np.ndarray:
    interpolatedPoints = []
    for i in range (1, len(points)):
        timeDifference = points[i][2] - points[i-1][2]
        cumTime = 0
        numberOfInterpolatedPoints = math.floor(timeDifference/frequency)
        for _ in range (numberOfInterpolatedPoints):
            cumTime += 1/frequency + random.uniform(-variance, variance)
            t = timeDifference/cumTime
            lat, lon = interpolatePoint(points[i-1], points[i], t)
            interpolatedPoints.append((lat, lon, (points[i][2] - points[i-1][2]) * t))
    return np.array(interpolatedPoints)