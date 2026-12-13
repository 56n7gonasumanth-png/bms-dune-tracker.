import re


class SeatParser:

    def __init__(self, data):
        self.data = data

    def parse(self):
        rows = {}

        parts = self.data.split("||", 1)

        if len(parts) != 2:
            return rows

        seat_data = parts[1].rstrip("|")

        for part in seat_data.split("|"):
            fields = part.split(":")

            if len(fields) < 4:
                continue

            row = fields[1].strip()

            if len(row) != 1 or row not in "ABCDEFGHIJKLMN":
                continue

            seats = {}

            for token in fields[3:]:
                match = re.fullmatch(
                    r"[A-Z](10|20)\d+\+(\d+)",
                    token.strip()
                )

                if not match:
                    continue

                status = match.group(1)
                seat_number = int(match.group(2))

                seats[seat_number] = (
                    "available" if status == "10"
                    else "unavailable"
                )

            rows[row] = seats

        return rows
