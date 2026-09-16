from flask import Flask
from flask import render_template
from flask import request, jsonify, Response

from datetime import datetime, timezone

from GPXDataGen import generateGPX
from roadSnapper import generateRoute

import math

app = Flask(__name__)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/v1/points")
def post():
    payload = request.get_json()
    points = payload["points"]
    falseFile = createFalseFile(points=points, activityTime=int(payload["duration"]), firstPointTime=payload["start"], hrNoiseCoef=int(payload["heartRateNoise"]))

    print("sending response")
    return Response(
        falseFile,
        content_type="application/xml; charset=utf-8",
    )

@app.post("/api/v1/snap")
def snap():
    payload = request.get_json()
    points = payload["points"]
    if len(points) > 6:
        chunkedPoints = []
        for i in range (math.ceil(len(points)/6)):
            pointChunk = []
            for j in range(6):
                if i*6 + j < len(points):
                    if i != 1:
                        pointChunk.append(points[i*6 + j - 1])
                    pointChunk.append(points[i*6+j])
                else:
                    break
            chunkedPoints.append(pointChunk)
        route = []
        for pointChunk in chunkedPoints:
            route += generateRoute(pointChunk)
    else:
        route = generateRoute(points)
    print("generated route")
    return jsonify(route)


def createFalseFile(
        points: list,
        activityTime: int,
        firstPointTime: int,
        noiseCoef: float = 0.05,
        correlationCoef: float = 0.1,
        minSpeed: float = 1.0,
        maxSpeed: float = 3.0,
        hrNoiseCoef: int = 20
) -> str:
    route = generateRoute(points)
    fakeData = generateGPX(
        points = route,
        firstPointTime = datetime.fromtimestamp(firstPointTime, timezone.utc),
        activityTime = activityTime,
        noiseCoef = noiseCoef,
        correlationCoef = correlationCoef,
        minSpeed = minSpeed,
        maxSpeed = maxSpeed,
        hrNoiseCoef = hrNoiseCoef
    )
    return fakeData