import json
import os
import re
from config import Config
from bms_api import BMSAPI
from parser import SeatParser
from notifier import Notifier

cfg = Config()
api = BMSAPI(cfg)
bot = Notifier(cfg)

STATE_FILE = "all_monitor_state.json"

URL_16 = "https://in.bookmyshow.com/movies/hyd/seat-layout/ET00526390/PRHN/259228/20261216"
URL_18_225 = "https://in.bookmyshow.com/movies/hyd/seat-layout/ET00526390/PRHN/259264/20261218"
URL_DUNE = "https://in.bookmyshow.com/movies/hyd/seat-layout/ET00526402/ACEV/26255/20261218"


def initial_state():
    return {
        "16_status": "0",
        "16_seats": None,
        "18_seats": {
            row: {
                str(n): "unavailable"
                for n in range(1, 29)
            }
            for row in "ABCDEF"
        },
        "18_6pm_notified": False,
        "dune_seats": {
            row: {
                str(n): "unavailable"
                for n in range(7, 21)
            }
            for row in ["H", "J", "K", "L", "M"]
        }
    }


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return initial_state()


state = load_state()


def save_state():
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def set_url(url):
    cfg.url = url
    cfg.extract()


def send(message):
    try:
        if bot.send(message):
            print("Telegram alert sent!")
            return True
    except Exception as e:
        print("Telegram error:", e)

    print("Telegram alert failed.")
    return False


def get_sessions(url):
    set_url(url)
    data = api.fetch_sessions()
    return data.get("data", {}).get("showTimes", [])


def get_seats(url, rows):
    set_url(url)
    data = api.fetch_seat_layout()
    bms = data.get("BookMyShow", {})

    if str(bms.get("blnSuccess", "")).lower() != "true":
        print("Seat layout unavailable:", bms.get("strException"))
        return None

    parsed = SeatParser(bms.get("strData", "")).parse()
    result = {}

    for row in rows:
        seats = parsed.get(row, {})
        selected = {
            str(n): status
            for n, status in seats.items()
            if 1 <= n <= 28
        }

        if not selected:
            print("Incomplete row:", row)
            return None

        result[row] = selected

    return result


def released_seats(old, new):
    released = {}

    if not old:
        return released

    for row, seats in new.items():
        previous = old.get(row, {})

        for number, status in seats.items():
            if (
                previous.get(str(number)) == "unavailable"
                and status == "available"
            ):
                released.setdefault(row, []).append(int(number))

    return released


def check_16():
    print("\n--- 16 DECEMBER, 6 PM ---")

    try:
        sessions = get_sessions(URL_16)
        session = next(
            (s for s in sessions
             if str(s.get("sessionId")) == "259228"),
            None
        )

        if session:
            current = str(session.get("availStatus", ""))
            previous = state.get("16_status")

            print("Session status:", current)

            if previous == "0" and current != "0":
                if send(
                    "BMS ALERT - 16 DECEMBER, 6 PM\n\n"
                    "Session availability changed!\n"
                    f"Previous: {previous}\nCurrent: {current}\n\n"
                    f"{URL_16}"
                ):
                    state["16_status"] = current
            else:
                state["16_status"] = current
        else:
            print("Session not found.")

    except Exception as e:
        print("16 Dec session error:", e)

    try:
        current = get_seats(
            URL_16, ["A", "B", "C", "D", "E", "F"]
        )

        if current is None:
            return

        old = state.get("16_seats")

        if old is None:
            state["16_seats"] = current
            print("16 Dec baseline saved.")
            return

        released = released_seats(old, current)

        if released:
            message = (
                "BMS ALERT - 16 DECEMBER, 6 PM\n\n"
                "Previously unavailable seats released!\n\n"
            )

            for row, seats in released.items():
                message += f"Row {row}: {sorted(seats)}\n"

            message += "\n" + URL_16

            if send(message):
                state["16_seats"] = current
        else:
            state["16_seats"] = current
            print("No released seats.")

    except Exception as e:
        print("16 Dec seat error:", e)


def check_18_seats():
    print("\n--- 18 DECEMBER, 2:25 PM ---")

    try:
        current = get_seats(
            URL_18_225, ["A", "B", "C", "D", "E", "F"]
        )

        if current is None:
            return

        old = state.get("18_seats")

        if old is None:
            state["18_seats"] = current
            return

        released = released_seats(old, current)

        if released:
            message = (
                "BMS ALERT - 18 DECEMBER, 2:25 PM\n\n"
                "Previously unavailable seats released!\n\n"
            )

            for row, seats in released.items():
                message += f"Row {row}: {sorted(seats)}\n"

            message += "\n" + URL_18_225

            if send(message):
                state["18_seats"] = current
        else:
            state["18_seats"] = current
            print("No newly released seats.")

    except Exception as e:
        print("18 Dec seat error:", e)


def check_18_listing():
    print("\n--- 18 DECEMBER, 6 PM LISTING ---")

    try:
        sessions = get_sessions(URL_18_225)

        show = next(
            (
                s for s in sessions
                if str(s.get("showTimeCode", "")) == "1800"
                or str(s.get("showTime", "")).strip().upper()
                == "06:00 PM"
            ),
            None
        )

        if not show:
            print("6 PM show not listed.")
            return

        session_id = str(show.get("sessionId", ""))

        if not session_id:
            return

        print("6 PM show found:", session_id)

        if not state.get("18_6pm_notified"):
            link = (
                "https://in.bookmyshow.com/movies/hyd/seat-layout/"
                f"ET00526390/PRHN/{session_id}/20261218"
            )

            message = (
                "BMS ALERT - NEW SHOW LISTING!\n\n"
                "18 DECEMBER, 6 PM SHOW IS NOW LISTED!\n\n"
                f"Session ID: {session_id}\n"
                f"Booking link:\n{link}"
            )

            if send(message):
                state["18_6pm_notified"] = True

    except Exception as e:
        print("18 Dec listing error:", e)


def check_dune():
    print("\n--- DUNE, 18 DECEMBER, 4:35 PM ---")

    rows = ["H", "J", "K", "L", "M"]

    try:
        set_url(URL_DUNE)
        data = api.fetch_seat_layout()
        bms = data.get("BookMyShow", {})

        if str(bms.get("blnSuccess", "")).lower() != "true":
            print("Dune layout unavailable:", bms.get("strException"))
            return

        parsed = SeatParser(bms.get("strData", "")).parse()
        current = {}

        for row in rows:
            seats = parsed.get(row, {})
            current[row] = {
                str(n): status
                for n, status in seats.items()
                if 7 <= n <= 20
            }

        if any(
            len(current[row]) != 14
            for row in rows
        ):
            print("Dune target rows incomplete. Retrying next run.")
            return

        old = state.get("dune_seats")

        if old is None:
            state["dune_seats"] = current
            print("Dune baseline saved.")
            return

        released = released_seats(old, current)

        if released:
            message = (
                "DUNE PART THREE - BMS ALERT!\n\n"
                "Previously unavailable seats released!\n"
                "ART Screen 6 EPiQ\n"
                "18 December - 4:35 PM\n\n"
            )

            for row, seats in released.items():
                message += f"Row {row}: {sorted(seats)}\n"

            message += "\n" + URL_DUNE

            if send(message):
                state["dune_seats"] = current
        else:
            state["dune_seats"] = current
            print("No newly released Dune seats.")

    except Exception as e:
        print("Dune tracker error:", e)


if __name__ == "__main__":
    print("BOOKMYSHOW - COMBINED MONITOR")
    check_16()
    check_18_seats()
    check_18_listing()
    check_dune()
    save_state()
    print("\nMonitoring cycle completed.")
