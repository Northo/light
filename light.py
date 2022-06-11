#!/usr/bin/python3

import sys
import os
import datetime
import time
import measure
import logging
import mail
import settings
import json

def initialize_log():
    name = os.uname().nodename
    pid = os.getpid()
    filename = "log"
    minlevel = logging.DEBUG
    format = "%%(asctime)s @ %s-%05d: (%%(levelname)s) %%(message)s" % (name, pid)
    handler = logging.FileHandler(filename, "a", "utf-8")
    logging.basicConfig(level=minlevel, format=format, handlers=[handler])

def get_full_status():
    """Get full server status as dict"""
    times = measure.get_prediction_all_times()  # Measured and predicted
    nextEstiamte = measure.get_prediction_today()
    interval = getattr(settings, "ACCEPTABLE_INTERVAL", 30)
    return {
        "measurements": times,
        "nextEstimate": str(nextEstiamte),
        "acceptableInterval": interval,
        "serverTime": str(datetime.datetime.now()),
    }


if __name__ == "__main__":
    initialize_log()

    args = ["", "", ""]
    for i in range(0, min(len(args), len(sys.argv[1:]))):
        args[i] = sys.argv[1+i]

    logging.info("executing \"%s\"", " ".join(sys.argv))
    if args[0] == "status":
        print(json.dumps(get_full_status()))
    elif args[0] == "register":
        # add new time
        now = datetime.datetime.now()
        success = False
        if not measure.time_is_available(now):
            msg = "Slukking allerede registrert."
            logging.info("denied registration due to earlier registration today")
        elif not measure.time_is_reasonable(now):
            msg = "Ufysikalsk tid. For stort avvik."
            logging.info("denied registration due to large deviation from prediction")
        else:
            measure.add_time(now)
            success = True
            msg = "Slukking registrert."
            logging.info("successfully registered")
        print(json.dumps({"success": success, "msg": msg}))
    else:
        print("Ugyldig kommando")
    exit()


    if args[0] == "predict":
        ms = int(measure.get_prediction_today().timestamp() * 1000)
        correction = getattr(
            settings, "CORRECTION_SECONDS", 0
        )  # Correction to the regression
        interval = getattr(settings, "ACCEPTABLE_INTERVAL", 30)
        print(
            json.dumps({"ms": ms, "correction": correction, "interval": interval})
        )
    elif args[0] == "add":
        # add new time
        now = datetime.datetime.now()
        if not measure.time_is_available(now):
            print("Slukking allerede registrert.")
            logging.info("denied registration due to earlier registration today")
        elif not measure.time_is_reasonable(now):
            print("Ufysikalsk tid. For stort avvik.")
            logging.info("denied registration due to large deviation from prediction")
        else:
            measure.add_time(now)
            print("Slukking registrert.")
            logging.info("successfully registered")
    elif args[0] == "open":
        now = datetime.datetime.now()
        if measure.time_is_available(now):
            print("yes")
        else:
            print("no")
    elif args[0] == "list":
        # epoch = datetime.datetime.utcfromtimestamp(0)
        # times = measure.read_times()
        # for time in times:
        #     millis = int((time - epoch).total_seconds() * 1000)
        #     print(millis)
        # print(measure.get_prediction_today())
        print(json.dumps(measure.get_prediction_all_times()))
    elif args[0] == "full-status":
        print_full_status()
    elif args[0] == "time":
        ms = int(time.time() * 1000)
        print(ms)
    elif args[0] == "notify":
        mail.notify()
    elif args[0] == "subscribe":
        email = args[1]

        if not mail.is_valid_email(email):
            print("Ugyldig formatert epostadresse.")
            logging.info("denied subscription from %s due to format error", email)
            exit()

        if mail.is_subscribed(email):
            print("Epostadressen er allerede registrert.")
            logging.info("denied second subscription request from %s", email)
            exit()

        mail.add_subscriber(email)
    elif args[0] == "confirm":
        email = args[1]
        code = args[2]
        mail.confirm_subscription(code, email)
    elif args[0] == "unsubscribe":
        email = args[1]
        code = args[2]
        mail.confirm_unsubscription(code, email)
    else:
        print("Ukjent kommando.")
