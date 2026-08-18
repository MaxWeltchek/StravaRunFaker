import numpy as np
import random
import math

def randomFloorOrCeil(num: float) -> int:
    rand = random.choice([0, 1])
    if rand == 0:
        return math.floor(num)
    else:
        return math.ceil(num)

#0.1 is very consistent, 1 is pretty normal, >1 is good for noise
def generateHeartRatePoints(
        geoPointNumber: int,
        hrBaseLine: float = 150,
        noiseCoef: float = 1,
        correlationCoef: float = 0.8,
        minHr: float = 100,
        maxHr: float = 190,
        seed=None
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    hr = np.empty(geoPointNumber)

    noise = 0.0
    drift = 0.0

    for i in range(geoPointNumber):
        drift += rng.normal(0, noiseCoef)
        drift *= 0.999

        noise = (correlationCoef * noise + np.sqrt(1 - correlationCoef ** 2) * rng.normal(0, noiseCoef))
        hr[i] = randomFloorOrCeil(hrBaseLine + drift + noise)

    return np.clip(hr, minHr, maxHr)