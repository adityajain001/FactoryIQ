import random


def is_abnormal(value, limit, direction):
    if direction == "max":
        return value > limit

    return value < limit


def simulate_history(mid, key, value, limit, direction):

    rng = random.Random(f"{mid}-{key}")

    abnormal = is_abnormal(value, limit, direction)

    if abnormal:
        start = (
            limit * 0.8
            if direction == "max"
            else limit * 1.1
        )
    else:
        start = value * 0.96

    readings = []

    for i in range(24):

        progress = i / 23

        reading = (
            start
            + (value - start) * progress
            + rng.uniform(-0.025, 0.025) * value
        )

        readings.append(round(reading, 2))

    readings[-1] = value

    return readings