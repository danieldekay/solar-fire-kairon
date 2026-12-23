# Sample conversion handoff

## State

- Date 2026-12-23
- Repository solar-fire-kairon, branch main, starting revision afb37ef
- Plan [sample conversion](../plans/sample-conversion.md)
- Local AAF candidate `private/2027-electional-report.aaf`, ignored by Git
- Converter, verifier and synthetic tests are in the repository

## Decisions and evidence

The supplied version 3 collection contains 37 records. All records parsed
without trailing bytes. The local verifier matched identity, civil date/time,
coordinates and stored offset within output rounding precision. Five synthetic
tests passed. The sample contained no notes or subcharts. House code 26 and
zodiac code 1 were present for all records.

The converter writes the stored offset as total offset with DST set to zero.
House settings and derived charts are outside the AAF transfer. The source is
unchanged and chart files remain outside Git.

## Remaining verification

Import the candidate into a new Kairon category. Compare several dates, times,
locations and offsets with the source, including a daylight-saving example if
available. Confirm Whole Sign and tropical settings. Kairon application import
has not been verified.
