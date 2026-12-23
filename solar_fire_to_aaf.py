"""Convert version 3 Solar Fire chart collections to AAF locally.

Format reference: https://docs.rs/astrogram/latest/astrogram/sfcht/index.html
AAF reference: https://www.astro.com/astrowiki/en/AAF
"""

import argparse
import calendar
from dataclasses import dataclass
import math
from pathlib import Path
import struct
import sys


@dataclass
class Chart:
    name: str
    city: str
    region: str
    longitude: float
    latitude: float
    date: tuple
    offset: float
    abbreviation: str
    lmt: bool
    notes: str
    secondary_name: str
    rating: str
    event_type: int
    house: int
    zodiac: int
    subcharts: list


def decode_text(data):
    return data.replace(b"\0", b"").decode("cp1252", errors="replace").rstrip(" ")


def parse_collection(data):
    """Read the documented v3 layout, checking every variable-length block."""
    def require(pos, size):
        if size < 0 or pos + size > len(data):
            raise ValueError(f"Truncated input at byte {pos}")

    def unpack(fmt, pos):
        require(pos, struct.calcsize(fmt))
        return struct.unpack_from(fmt, data, pos)[0]

    def notes_at(pos):
        size = unpack("<I", pos)
        require(pos + 4, size)
        return decode_text(data[pos + 4:pos + 4 + size]), pos + 4 + size

    def chart_at(pos, sub=False):
        size = 115 if sub else 296
        require(pos, size)
        if not sub and unpack("<H", pos) != 0x0101:
            raise ValueError(f"Invalid chart marker at byte {pos}")
        base = pos if sub else pos + 2
        name = decode_text(data[base:base + 50])
        city = decode_text(data[base + 50:base + 70])
        region = decode_text(data[base + 70:base + 90])
        coord = pos + (90 if sub else 92)
        lon = -unpack("<f", coord)
        lat = unpack("<f", coord + 4)
        year = unpack("<h", coord + 8)
        date = (year, *data[coord + 10:coord + 15])
        offset = -unpack("<f", coord + 15)
        abbreviation = decode_text(data[coord + 19:coord + 24])
        lmt = data[coord + 24] == 1
        if not all(math.isfinite(x) for x in (lon, lat, offset)):
            raise ValueError(f"Non-finite coordinate or offset at byte {pos}")
        if abs(lon) > 180 or abs(lat) > 90 or abs(offset) > 24:
            raise ValueError(f"Invalid coordinate or offset at byte {pos}")
        cursor = pos + size
        children = []
        if not sub:
            count = unpack("<I", pos + 292)
            if count > (len(data) - cursor) // 119:
                raise ValueError(f"Invalid subchart count at byte {pos}")
            for _ in range(count):
                child, cursor = chart_at(cursor, True)
                children.append(child)
        notes, cursor = notes_at(cursor)
        return Chart(
            name, city, region, lon, lat, date, offset, abbreviation, lmt, notes,
            "" if sub else decode_text(data[pos + 162:pos + 212]),
            "" if sub else decode_text(data[pos + 118:pos + 150]),
            0 if sub else data[pos + 117],
            0 if sub else data[pos + 151],
            0 if sub else data[pos + 152],
            children,
        ), cursor

    require(0, 86)
    version = unpack("<H", 0)
    if version != 3:
        raise ValueError(f"Unsupported SFcht version {version}; expected 3")
    count = unpack("<H", 82)
    charts = []
    pos = 86
    for _ in range(count):
        chart, pos = chart_at(pos)
        charts.append(chart)
    return charts, len(data) - pos


def angle(value, positive, negative, width):
    # AAF accepts degrees, hemisphere, minutes and optional seconds.
    seconds = round(abs(value) * 3600)
    degrees, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{degrees:0{width}d}{positive if value >= 0 else negative}{minutes:02d}:{seconds:02d}"


def zone_text(offset):
    seconds = round(abs(offset) * 3600)
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02d}h{'e' if offset >= 0 else 'w'}{minutes:02d}:{seconds:02d}"


def aaf_field(value):
    # AAF uses commas as delimiters. Semicolons represent embedded commas.
    return " ".join(value.replace(",", ";").splitlines()).strip()


def encode_chart(chart):
    year, month, day, hour, minute, second = chart.date
    if year < 1583 or year > 9999:
        raise ValueError("Dates outside the supported Gregorian range need review")
    if not (1 <= month <= 12 and 1 <= day <= calendar.monthrange(year, month)[1]
            and 0 <= hour < 24 and 0 <= minute < 60 and 0 <= second < 60):
        raise ValueError("Invalid civil date or time")
    gender = {1: "m", 2: "f", 3: "e", 4: "e"}.get(chart.event_type, "*")
    fields = [aaf_field(chart.name) or "*", "*", gender,
              f"{day:02d}.{month:02d}.{year:04d}G",
              f"{hour:02d}:{minute:02d}:{second:02d}",
              aaf_field(chart.city) or "*", aaf_field(chart.region) or "*"]
    zone = "*" if chart.lmt else zone_text(chart.offset)
    dst = "L" if chart.lmt else "0"
    rows = ["#A93:" + ",".join(fields),
            "#B93:" + ",".join(["*", angle(chart.latitude, "n", "s", 2),
                                  angle(chart.longitude, "e", "w", 3), zone, dst])]
    if chart.abbreviation:
        rows.append("#ZNAM:" + aaf_field(chart.abbreviation))
    if chart.rating:
        rows.append("#COM:Solar Fire source rating: " + aaf_field(chart.rating))
    if chart.secondary_name:
        rows.append("#COM:Secondary name: " + aaf_field(chart.secondary_name))
    for line in chart.notes.splitlines():
        if line.strip():
            rows.append("#COM:" + line.strip())
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        charts, trailing = parse_collection(args.input.read_bytes())
        if not charts:
            raise ValueError("Collection contains no charts")
        output = "\n\n".join(encode_chart(c) for c in charts) + "\n"
        # Exclusive creation prevents accidental replacement of existing data.
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(output)
        print(f"Converted {len(charts)} charts to {args.output}")
        print(f"Notes on {sum(bool(c.notes) for c in charts)} charts; "
              f"{sum(len(c.subcharts) for c in charts)} subcharts omitted.")
        print("House systems and zodiac settings are not encoded. "
              "Stored UTC offsets are encoded as total offsets with no separate DST.")
        if trailing:
            print(f"Warning: {trailing} trailing bytes were not interpreted.")
    except (OSError, ValueError, struct.error) as error:
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
