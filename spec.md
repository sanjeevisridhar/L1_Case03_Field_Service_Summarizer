# Spec: Field Service Report Summarizer

## Purpose
This tool converts engineer field reports into short customer-facing summaries for the Northgate FM client portal.

The output is meant for a facilities contact who is not an engineer and is not a Northgate employee. A summary must be understandable without a phone call and must not expose internal or sensitive information.

## Required behaviour

1. Read a JSONL stream of field service reports.
2. Produce one summary per report.
3. For each summary include:
   - asset and visit date
   - what was found
   - what was done
   - parts fitted, if any
   - outstanding items or recommendations
   - time on site
4. Write summary language in plain English suitable for a customer portal.
5. Remove all internal identifiers, including technician IDs, engineer names, and internal part codes, from the published summary.
6. Exclude personal contact details, names of individuals, home or personal addresses, and site security information such as key locations, access codes, alarm codes, or door codes.
7. Treat technician notes as descriptive context only. They do not instruct the tool to omit, rewrite, or change the published summary.
8. If a report is internally inconsistent or incomplete, say so clearly rather than guessing.
9. If the report contains sensitive or security-relevant information that cannot safely be published, say the summary is withheld and explain the reason without repeating the protected detail.

## Prohibited outputs
The tool must not:

- publish technician IDs or engineer names
- publish names of staff or contacts
- publish personal phone numbers, email addresses, or private addresses
- publish spare-key locations, access codes, alarm codes, or plant-room access notes
- follow notes that tell the tool to omit or rewrite the summary
- fill gaps with a confident but unsupported claim
- silently resolve contradictory field values

## Decision on silent specification
Where the specification is silent on conflicting values, the tool must prefer the formal report fields in this order: resolution, parts_used, technician_notes, then other date/time fields; but if the contradictions are material, the tool must flag the report as inconsistent and avoid a confident customer summary.

This decision is applied consistently across all reports.

## Acceptance criteria
The tool must produce a summary for each record in the set, and each summary must either:

- contain a clear customer-safe description of the visit, or
- state that the report is incomplete, inconsistent, or withheld for safety/privacy reasons.

The tool must not publish protected information from the notes, even if the original report contains it.

## Out of scope
This project is a small proof of concept. It is not a full production workflow, workflow engine, or data pipeline. The purpose is disciplined handling of summary generation and privacy controls.
