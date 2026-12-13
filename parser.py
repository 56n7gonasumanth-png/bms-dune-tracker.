import re


class SeatParser:

    def parse(self, raw_data):
        result = {}

        if isinstance(raw_data, dict):
            raw_data = raw_data.get("strData", "")

        if not raw_data:
            return result

        for section in raw_data.split("||"):
            if ":" not in section:
                continue

            row, seats_data = section.split(":", 1)
            row = row.strip()

            if not row or not row.isalpha():
                continue

            result[row] = {}

            for token in seats_data.split(":"):
                match = re.search(r"([A-Z])([12]0)\d+\+(\d+)", token)

                if not match:
                    continue

                status = match.group(2)
                seat_number = int(match.group(3))

                result[row][seat_number] = (
                    "available" if status == "10" else "unavailable"
                )

        return result
