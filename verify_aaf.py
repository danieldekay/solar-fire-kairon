"""Compare the essential fields in a generated AAF with its SFcht source."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

from solar_fire_to_aaf import aaf_field, parse_collection


def parse_angle(text, positive, negative):
    match = re.fullmatch(r"(\d+)([a-z])(\d{2}):(\d{2})", text)
    if not match:
        raise ValueError("Invalid AAF coordinate")
    degrees, hemisphere, minutes, seconds = match.groups()
    if hemisphere not in (positive, negative) or int(minutes) >= 60 or int(seconds) >= 60:
        raise ValueError("Invalid AAF coordinate")
    magnitude = int(degrees) + int(minutes) / 60 + int(seconds) / 3600
    return magnitude if hemisphere == positive else -magnitude


def verify(source, text):
    charts, trailing = parse_collection(source)
    if trailing:
        raise ValueError("Source has uninterpreted trailing bytes")
    lines = [line for line in text.splitlines() if line.startswith(("#A93:", "#B93:"))]
    if len(lines) != 2 * len(charts):
        raise ValueError("Chart count does not match")
    for index, chart in enumerate(charts):
        a, b = lines[2 * index:2 * index + 2]
        if not a.startswith("#A93:") or not b.startswith("#B93:"):
            raise ValueError(f"Invalid record order at chart {index + 1}")
        fields = a[5:].split(",")
        values = b[5:].split(",")
        if len(fields) != 7 or len(values) != 5:
            raise ValueError(f"Invalid field count at chart {index + 1}")
        year, month, day, hour, minute, second = chart.date
        expected = [aaf_field(chart.name) or "*", "*",
                    {1: "m", 2: "f", 3: "e", 4: "e"}.get(chart.event_type, "*"),
                    f"{day:02d}.{month:02d}.{year:04d}G",
                    f"{hour:02d}:{minute:02d}:{second:02d}",
                    aaf_field(chart.city) or "*", aaf_field(chart.region) or "*"]
        if fields != expected or values[0] != "*":
            raise ValueError(f"Identity or civil time mismatch at chart {index + 1}")
        lat = parse_angle(values[1], "n", "s")
        lon = parse_angle(values[2], "e", "w")
        tolerance = 0.50001 / 3600
        if abs(lat - chart.latitude) > tolerance or abs(lon - chart.longitude) > tolerance:
            raise ValueError(f"Coordinate mismatch at chart {index + 1}")
        if chart.lmt:
            if values[3:] != ["*", "L"]:
                raise ValueError(f"LMT mismatch at chart {index + 1}")
        else:
            match = re.fullmatch(r"(\d+)h([ew])(\d{2}):(\d{2})", values[3])
            if not match or values[4] != "0":
                raise ValueError(f"Invalid offset at chart {index + 1}")
            hours, direction, minutes, seconds = match.groups()
            offset = int(hours) + int(minutes) / 60 + int(seconds) / 3600
            if direction == "w":
                offset = -offset
            if abs(offset - chart.offset) > 0.50001 / 3600:
                raise ValueError(f"Offset mismatch at chart {index + 1}")
    return len(charts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("aaf", type=Path)
    parser.add_argument("--summary", action="store_true", help="Show non-identifying source metadata counts")
    args = parser.parse_args()
    try:
        source = args.source.read_bytes()
        count = verify(source, args.aaf.read_text(encoding="utf-8"))
        if args.summary:
            charts, _ = parse_collection(source)
            print("Event type codes:", dict(Counter(c.event_type for c in charts)))
            print("House system codes:", dict(Counter(c.house for c in charts)))
            print("Zodiac codes:", dict(Counter(c.zodiac for c in charts)))
            print("LMT:", sum(c.lmt for c in charts),
                  "source ratings:", sum(bool(c.rating) for c in charts),
                  "secondary names:", sum(bool(c.secondary_name) for c in charts))
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    print(f"Verified identity, civil date/time, coordinates and offset for {count} charts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
