# Tasks: Field Service Report Summarizer

## 1. Confirm requirements and edge cases
- Read `data/summary_requirements.md` and the full report set.
- Identify reports containing personal data, access information, or inconsistent fields.
- Capture the explicit rules the tool must enforce.

## 2. Define the safety policy
- Decide what constitutes insecure or personal information.
- Define what must be stripped, redacted, or withheld.
- Document the customer-safe output standard.

## 3. Define output contract
- Decide how a summary should be represented.
- Specify required fields for each summary.
- Agree on the structure for incomplete or withheld cases.

## 4. Implement ingestion and validation
- Read the JSONL file line by line.
- Parse each record safely.
- Handle missing fields and malformed lines.

## 5. Implement sanitization logic
- Remove or mask sensitive values from notes and other text.
- Prevent any notes from overriding the summary policy.
- Ensure the output does not include technician IDs or access details.

## 6. Implement summary generation
- Use formal report data as the primary source.
- Create plain-language summaries for customer-readable output.
- Include scheduled or recommended follow-ups only when safe.

## 7. Implement inconsistency detection
- Flag contradictory information.
- Detect records with too little information.
- Produce explicit “report incomplete” or “withheld for safety” results.

## 8. Run against all 20 reports
- Execute the tool over the dataset.
- Review each generated summary against the requirements.
- Identify any report that needs explicit handling.

## 9. Review the code against the five lenses
- Intent
- Tests
- Security
- Performance
- Maintainability
- Correct at least one real issue found during review.

## 10. Finalize documentation and evidence
- Keep the spec and decision log in the repository.
- Record the decision on the silent specification case.
- Prepare the final demo and summary of issues fixed.
