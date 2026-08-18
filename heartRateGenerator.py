from tools import haversine, totalDistance, generateNoiseArray, cherryPick

import numpy as np
import random
import math

def randomFloorOrCeil(num: float = None, data: list = None) -> int | list:
    if not num == None:
        rand = random.choice([0, 1])
        if rand == 0:
            return math.floor(num)
        else:
            return math.ceil(num)
    else:
        for i in range (len(data)):
            data[i] = randomFloorOrCeil(data[i])
        return data

def generateIntervalSpeeds(points: list) -> list:
    intervalSpeeds = []
    for i in range (1, len(points)):
        distance = haversine(lat1 = points[i-1][0], lon1 = points[i-1][1], lat2 = points[i][0], lon2 = points[i][1])
        dt = (points[i][2]-points[i-1][2]).total_seconds()
        intervalSpeeds.append(distance/dt)
    return intervalSpeeds

def smooth(data: list, smoothingFactor: int) -> list:
    smoothedData = []
    for i in range (len(data)):
        total = 0
        for j in range (min(smoothingFactor, i+1)):
            total += data[i-j]
        smoothedData.append(total/min(smoothingFactor, i+1))
    return smoothedData

def pushToCenter(data: list, center: int) -> list:
    for i in range (len(data)):
        distanceFromCenter = center - data[i]
        data[i] += distanceFromCenter * 0.42
    return data

def calculateAverageSpeed(points: list) -> float:
    dt = points[-1][2] - points[0][2]
    return totalDistance(points)/dt

def findPeriod(points: list) -> float:
    totalTime = points[-1][2] - points[0][2]
    return (totalTime/len(points)).total_seconds()

def effortToHeartRate(
        speed: float,
        averageSpeed: float,
        baseHeartRate: int
):
    k = speed/averageSpeed
    return baseHeartRate * k

def generateHeartrateData(
        GPSPoints: list,
        averageSpeed: float,
        baseHeartrate: int,
        noiseCoefficient: float,
        smoothingFactor: int = 1,
        finalPassSmoothingFactor: int = 15
) -> list:
    intervalSpeeds = generateIntervalSpeeds(GPSPoints)
    smoothedSpeeds = smooth(intervalSpeeds, math.ceil(smoothingFactor/findPeriod(GPSPoints))) #smooths over roughly {smoothingFactor} seconds

    heartRate = []
    for speedInterval in smoothedSpeeds:
        heartRate.append(effortToHeartRate(speedInterval, averageSpeed, baseHeartrate))
    heartRate.append(heartRate[-1])

    noise = generateNoiseArray(len(heartRate), noiseCoefficient/100, len(GPSPoints)//10)
    for i in range(len(heartRate)):
        heartRate[i] = heartRate[i] + noise[i]
    heartRate = smooth(heartRate, finalPassSmoothingFactor)
    heartRate = pushToCenter(heartRate, baseHeartrate)
    for i in range(len(heartRate)):
        heartRate[i] = round(heartRate[i])
    return cherryPick(heartRate)

