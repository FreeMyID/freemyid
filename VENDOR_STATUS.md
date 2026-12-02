# Vendor status

## Done

- Wrote `docs/dev/CONTRIBUTING_BROKERS.md` using only the public registry schema and the public sample entry.
- Cited factual claims to source paths and line numbers. The guide covers entry structure, public source and browser checks, verification and search health fields, submission methods, and the schema's custom submitter extension point.
- Kept examples fictional and omitted private registry/research details.
- Accidental read: a broad command opened `brokers/SOURCES.md` during source review. No information from that file was used or copied into the guide, and it was not edited.

## Next

- Owner review and any requested revisions.

## Questions for the owner

- The public schema identifies the custom submitter field as `module:Class` but does not document its implementation or registration steps. Please add public guidance if those steps should be included.

## How to test

- Documentation-only change; no automated tests run.
- Manual check: checked all 40 cited line ranges across 28 references; all exist. Reviewed the guide to confirm it uses only the public schema and sample and that no material from the accidental read was copied. Only the two WO-135 allowed paths were edited.
