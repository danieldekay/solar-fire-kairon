import struct
import unittest

from solar_fire_to_aaf import angle, encode_chart, parse_collection, zone_text


def fixture(subchart=False):
    header = bytearray(86)
    struct.pack_into("<H", header, 0, 3)
    struct.pack_into("<H", header, 82, 1)
    record = bytearray(296)
    struct.pack_into("<H", record, 0, 0x0101)
    record[2:6] = b"Demo"
    record[52:56] = b"City"
    struct.pack_into("<ffhBBBBBf", record, 92, -15.5, 48.25,
                     2000, 2, 29, 13, 30, 45, -5.75)
    struct.pack_into("<I", record, 292, int(subchart))
    child = bytearray()
    if subchart:
        child = bytearray(115)
        struct.pack_into("<ffhBBBBBf", child, 90, 20.0, -30.0,
                         2001, 1, 1, 0, 0, 0, 4.0)
        child.extend(struct.pack("<I", 3) + b"sub")
    return bytes(header + record + child + struct.pack("<I", 4) + b"note")


class ConverterTests(unittest.TestCase):
    def test_parse_and_encode(self):
        charts, remaining = parse_collection(fixture())
        self.assertEqual(remaining, 0)
        chart = charts[0]
        self.assertEqual(chart.date, (2000, 2, 29, 13, 30, 45))
        self.assertEqual(chart.longitude, 15.5)
        self.assertEqual(chart.offset, 5.75)
        aaf = encode_chart(chart)
        self.assertIn("29.02.2000G,13:30:45", aaf)
        self.assertIn("#B93:*,48n15:00,015e30:00,05he45:00,0", aaf)
        self.assertIn("#COM:note", aaf)

    def test_subchart_consumption(self):
        charts, remaining = parse_collection(fixture(True))
        self.assertEqual(remaining, 0)
        self.assertEqual(charts[0].subcharts[0].notes, "sub")
        self.assertEqual(charts[0].notes, "note")

    def test_truncation_and_marker(self):
        data = fixture()
        for length in (0, 85, 100, len(data) - 1):
            with self.assertRaises(ValueError):
                parse_collection(data[:length])
        broken = bytearray(data)
        broken[86] = 0
        with self.assertRaises(ValueError):
            parse_collection(broken)

    def test_hemispheres_and_offset(self):
        self.assertEqual(angle(-0.5, "n", "s", 2), "00s30:00")
        self.assertEqual(zone_text(-3.5), "03hw30:00")
        self.assertEqual(angle(179.999999, "e", "w", 3), "180e00:00")

    def test_invalid_date_rejected(self):
        charts, _ = parse_collection(fixture())
        charts[0].date = (2001, 2, 29, 0, 0, 0)
        with self.assertRaises(ValueError):
            encode_chart(charts[0])


if __name__ == "__main__":
    unittest.main()
