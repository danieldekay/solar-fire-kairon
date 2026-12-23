# Solar Fire → Kairon

An offline converter for migrating Solar Fire chart collections to the Astrological Exchange Format (AAF) supported by Kairon on macOS.

## Initial scope

- Inspect modern `.SFcht` chart database files and validate their structure.
- Extract chart identities, dates, times, geographic coordinates, time zones, and available notes.
- Encode the extracted data in `.aaf` and report unsupported or ambiguous fields instead of guessing.
- Verify results against real sample files and a Kairon import.

Legacy `.cht` files, derived chart semantics, and application-specific settings are outside the initial scope until sample files are available.

## References

- [Kairon import documentation](https://kairon.at/Kairon4/en/data-import/index.html)
- [Solar Fire binary format parser and documentation](https://docs.rs/astrogram/latest/astrogram/sfcht/index.html)
- [AAF overview and example](https://www.astro.com/astrowiki/de/Astrologisches_Austauschformat)

## Status

The local Python converter supports version 3 `.SFcht` collections. It has been
checked against one private collection of 37 records. Kairon import acceptance
remains to be verified in the application.

## Convert locally

Python 3 is the only dependency. Use a new output filename to prevent overwriting
an existing file.

```sh
mkdir -p private
chmod 700 private
python3 solar_fire_to_aaf.py "/path/to/input.SFcht" "private/output.aaf"
python3 verify_aaf.py "/path/to/input.SFcht" "private/output.aaf" --summary
python3 -m unittest discover -s tests -v
```

In Kairon 4, use **File → Import**, select the AAF file and choose a new
category for a trial import. Compare a few charts with the original before
importing a larger collection.

## Conversion limits

- The stored UTC offset is written as the total offset with no separate DST
  component. Check historical time-zone and daylight-saving interpretation in
  Kairon against the original.
- Coordinates are rounded to the nearest arcsecond and offsets to the nearest
  second. Local mean time is marked as LMT.
- House systems, zodiac settings and subcharts are not transferred. The supplied
  sample uses Whole Sign houses and the tropical zodiac according to its stored
  codes. Configure these in Kairon as needed.
- Notes are written as comment lines. Dates before 1583 and unsupported binary
  versions are rejected for review.
- Output is personal data. Keep it in the ignored `private/` directory or another
  protected location. Never commit original charts or AAF exports.

The binary layout follows the [Astrogram SFcht documentation](https://docs.rs/astrogram/latest/astrogram/sfcht/index.html).
AAF fields follow the [Astrodienst AAF description](https://www.astro.com/astrowiki/en/AAF).
