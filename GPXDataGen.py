from datetime import datetime
from datetime import timedelta
from heartRateGenerator import generateHeartRatePoints

import xml.etree.ElementTree as ET
import os
import gpxpy
import gpxpy.gpx
import numpy as np
import random
import math

rng = np.random.default_rng(1)

def haversine(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dLat = lat2 - lat1
    dLon = lon2 - lon1
    a = (math.sin(dLat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dLon / 2) ** 2)
    r = 6371000.0 #meters
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return r * c #distance in meters

#t is the percent of the way from 1 to 2, t=0.25 means 25% of the way from 1 to 2
def interpolatePoint(point1: tuple, point2: tuple, t: float) -> tuple:
    lat1, lon1 = point1[0], point1[1]
    lat2, lon2 = point2[0], point2[1]
    lat = lat1 + t * (lat2 - lat1)
    lon = lon1 + t * (lon2 - lon1)
    return lat, lon


def generateNextSpeed(
        baseSpeed: float,
        lastNoise: float,
        lastDrift: float,
        noiseCoef: float,
        correlationCoef: float,
        minSpeed: float,
        maxSpeed: float,
) -> tuple:
    global rng
    noise, drift = lastNoise, lastDrift
    drift += rng.normal(0, noiseCoef)
    drift *= 0.9

    noise = (correlationCoef * noise + np.sqrt(1 - correlationCoef ** 2) * rng.normal(0, noiseCoef))
    speed = max(min(baseSpeed + drift + noise, maxSpeed), minSpeed)
    return speed, noise, drift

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


def generatePointTimes(
        points: list,
        firstPointTime: datetime,
        activityTime: float, #seconds
        minSpeed: float,
        maxSpeed: float,
        correlationCoef: float = 0.3,
        noiseCoef: float = 0.005,
        timingFreq: float = 1,
        timingNoise: float = 0.1
) -> list:
    currentTime = firstPointTime
    timedPoints = [(points[0][0], points[0][1], firstPointTime)]
    totalRouteDistance = 0
    segmentLengths = []
    for i in range(0, len(points)-1):
        dist = haversine(points[i][0], points[i][1], points[i+1][0], points[i+1][1])
        totalRouteDistance += dist
        segmentLengths.append(dist)
    baseSpeed = totalRouteDistance/activityTime

    distanceAlongRoute = 0
    noise, drift = 0, 0
    while distanceAlongRoute < totalRouteDistance:
        dt = 1/(timingFreq + random.uniform(-timingNoise, timingNoise))
        speed, noise, drift = generateNextSpeed(baseSpeed, noise, drift, noiseCoef, correlationCoef, minSpeed, maxSpeed)
        distanceAlongRoute += dt * speed
        distanceAlongRoute = min(distanceAlongRoute, totalRouteDistance)
        latitude, longitude = findPointAlongPolyline(points, segmentLengths, distanceAlongRoute)
        currentTime += timedelta(seconds=dt)
        timedPoints.append((latitude, longitude, currentTime))
    return timedPoints

def writeOut(
        points: list,
        firstPointTime: datetime,
        activityTime: float, #seconds
        noiseCoef: float,
        correlationCoef: float,
        minSpeed: float,
        maxSpeed: float,
) -> None:
    timedPoints = generatePointTimes(
        points=points,
        firstPointTime=firstPointTime,
        activityTime = activityTime,
        noiseCoef = noiseCoef,
        correlationCoef = correlationCoef,
        minSpeed = minSpeed,
        maxSpeed =maxSpeed
    )

    heartRate = generateHeartRatePoints(
        len(timedPoints),
    )

    garminXMLSchema = "https://www.garmin.com/xmlschemas/TrackPointExtension/v2"

    gpx = gpxpy.gpx.GPX()
    gpx.nsmap["gpxtpx"] = garminXMLSchema
    gpxTrack = gpxpy.gpx.GPXTrack()
    gpxTrack.name = "Afternoon run"
    gpx.tracks.append(gpxTrack)

    gpxSegment = gpxpy.gpx.GPXTrackSegment()
    gpxTrack.segments.append(gpxSegment)

    for i in range(len(timedPoints)):
        lat, lon, time = timedPoints[i]
        trackPoint = gpxpy.gpx.GPXTrackPoint(
            latitude=lat,
            longitude=lon,
            time=time)

        extension = ET.Element(
            f"{{{garminXMLSchema}}}extension",
        )
        hrElement = ET.SubElement(
            extension,
            f"{{{garminXMLSchema}}}hr"
        )
        hrElement.text = str(heartRate[i])
        trackPoint.extensions.append(extension)

        gpxSegment.points.append(trackPoint)
    gpxXML = gpx.to_xml()

    outputDir = f"output/"
    os.makedirs(outputDir, exist_ok=True)
    with open (outputDir + f'Afternoon Run {datetime.now().isoformat()}.gpx', 'w') as f:
        f.write(gpxXML)
    print("Wrote GPX file")
