#!/usr/bin/python3

import datetime
import settings

def read_times():
    times = []
    file = open("light.dat", "r")
    for line in file:
        time = datetime.datetime.strptime(line, "%d.%m.%y %H:%M:%S\n")
        times.append(time)
    file.close()
    return times

def add_time(time):
    line = time.strftime("%d.%m.%y %H:%M:%S\n")
    file = open("light.dat", "a")
    file.write(line)
    file.close()

def linear_regression(x, y):
    assert len(x) == len(y), "different number of x and y values"
    n = len(x)
    sx, sy, sxx, sxy, syy = 0, 0, 0, 0, 0
    for i in range(0, n):
        sx += x[i]
        sy += y[i]
        sxx += x[i] * x[i]
        sxy += x[i] * y[i]
        syy += y[i] * y[i]
    a = (n * sxy - sx * sy) / (n * sxx - sx**2)
    b = (sy * sxx - sx * sxy) / (n * sxx - sx**2)
    return a, b

def time_is_available(time):
    date = time.date()
    for time in read_times():
        if (time.date() - date).days == 0:
            return False
    return True

def get_prediction(old_times, date):
    """Give prediction on date using old_times"""
    epoch = datetime.datetime.utcfromtimestamp(0)
    x = []
    y = []
    for time in old_times:
        days = (time - epoch).days
        secs = (time - epoch).total_seconds()
        x.append(days)
        y.append(secs)

    a, b = linear_regression(x, y)

    days = (date - epoch).days
    secs = a * days + b
    time_prediction = datetime.datetime.utcfromtimestamp(secs)
    return time_prediction

def get_prediction_today():
    return get_prediction(read_times(), datetime.datetime.today())

def get_prediction_all_times():
    measurements = read_times()
    predictions = [{
            "date": str(date),
            "measured": str(date),
            "predicted": None,
        } for date in measurements[:2]]
    # No prediction for the two first dates
    for i in range(2,len(measurements)):
        date = measurements[i]
        prediction = get_prediction(measurements[:i], date)
        predictions.append({
            "date": str(date),
            "measured": str(measurements[i]),
            "predicted": str(prediction),
        })
    return predictions

def time_is_reasonable(time):
    prediction = get_prediction()
    prediction += datetime.timedelta(
        seconds=getattr(settings, 'CORRECTION_SECONDS', 0)  # Correction to the regression
    )
    return abs((time - prediction).total_seconds()) <= int(getattr(
        settings, "ACCEPTABLE_INTERVAL", 30
    ))
