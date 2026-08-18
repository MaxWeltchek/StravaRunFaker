from datetime import datetime
from datetime import timedelta
from heartRateGenerator import generateHeartrateData
from tools import haversine, findPointAlongPolyline, totalDistance

import xml.etree.ElementTree as ET
import os
import gpxpy
import gpxpy.gpx
import numpy as np
import random
import math

rng = np.random.default_rng(1)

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
        lat, lng = findPointAlongPolyline(points, segmentLengths, distanceAlongRoute)
        currentTime += timedelta(seconds=dt)
        timedPoints.append((lat, lng, currentTime))
    return timedPoints

def generateGPX(
        points: list,
        firstPointTime: datetime,
        activityTime: float, #seconds
        noiseCoef: float,
        correlationCoef: float,
        minSpeed: float,
        maxSpeed: float,
        hrNoiseCoef: float
) -> str:
    timedPoints = generatePointTimes(
        points=points,
        firstPointTime=firstPointTime,
        activityTime = activityTime,
        noiseCoef = noiseCoef,
        correlationCoef = correlationCoef,
        minSpeed = minSpeed,
        maxSpeed =maxSpeed
    )

    avgSpeed = totalDistance(timedPoints) / ((timedPoints[-1][2] - timedPoints[0][2]).total_seconds())
    heartRate = generateHeartrateData(
        timedPoints,
        avgSpeed,
        140,
        hrNoiseCoef,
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
        lat, lng, time = timedPoints[i]
        trackPoint = gpxpy.gpx.GPXTrackPoint(
            latitude=lat,
            longitude=lng,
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
    return gpxXML

def writeGPX(gpxXML: str) -> None:
    outputDir = f"output/"
    os.makedirs(outputDir, exist_ok=True)
    with open (outputDir + f'Afternoon Run {datetime.now().isoformat()}.gpx', 'w') as f:
        f.write(gpxXML)
    print("Wrote GPX file")
