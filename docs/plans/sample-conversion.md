# Convert the supplied Solar Fire collection

## Objective

Produce a local AAF import candidate from the supplied SFcht file while keeping personal data outside Git.

## Scope and acceptance

1. Parse version 3 records with bounds, marker and coordinate checks.
2. Encode chart identity, civil date/time, coordinates and stored offset in AAF. Preserve notes where possible and report unsupported fields.
3. Test with synthetic records, then validate the supplied file's record count and encoded values locally.
4. Keep output under ignored `private/`. Kairon import requires a separate application check.

## Ownership and verification

The converter owns parsing and encoding. The user owns the final Kairon import check. Run the Python unit tests and compare parsed source fields with the generated AAF. Do not include source or output chart data in Git.
