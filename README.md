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

Project scaffold only. No converter has been implemented or verified yet. Keep original chart files and personal chart data outside Git.
