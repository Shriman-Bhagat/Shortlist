# Verification record

## Live source check on 22 December 2026

The original scanner logged 28 failed reads among 52 discovered links in this rerun. It issued 26 requests that returned HTTP 403 from Devpost, followed a Devfolio asset URL and received one HTTP 502. The first release had reported 25 failed reads on a separate run.

The new run used fresh network requests. The 18 source checks comprise 6 employer boards, 2 Amazon queries, 8 Unstop pages and 2 event directories. All 18 returned data or a parseable response. The new scanner discovered 61 distinct event links. Of those, 21 returned without a read exception, 2 were denied and 38 were deferred after repeated denial. A successful read can still lack enough evidence for inclusion. The two denied links were Codegeist 2026 and the Open Agentic Web Challenge.

The source lists and request counts differ between runs. The reduced number of failed requests is partly due to stopping after a denial. It does not imply 26 additional verified events. The directory returned metadata for the deferred Devpost pages. Their eligibility and per-winner amounts remain unverified by that scan.

The live collection yielded 54 unique URL candidates before personal filters. Replaying that result through the final duplicate check combined the two Innerve entries into one and left 53 candidates. Innerve used the earlier registration cutoff from Devfolio. The screenshots use this replay with the initial snapshot in an isolated database. The preferences and application changes are test actions.

## Functional checks

The standard library test suite covers admission criteria, the EY registration date, authenticated API requests, persistence, a simulated weekly email, retries, blocked access, malformed Unstop records, Devfolio host selection and duplicate handling. Run it with python -m unittest -v.

The desktop browser test opened Discover, selected Requirements, filtered for Techathon, saved the EY listing, opened Details, marked it applied and checked the Applied tab. The last view was captured at 390 pixels. This used Chromium against a local Python server. No real job application or email was submitted.

Docker, the remote SSH connection, an external SMTP account, the optional local model and a scheduled GitHub Actions run require separate deployment verification. The measurements above describe a single test environment.

## Local v3 verification

Seven additional checks cover the initial snapshot, partial and recovered states, stale results, failed scans and retry scheduling, empty results, mail failure and supervised process exit. The full 18-test suite passed. A separate test terminated a real Python server while a 390-pixel Chromium tab was open. The monitor detected the exit and the dashboard showed Connection lost after refresh. The alert function was intercepted in that test. No Windows desktop popup, physical phone connection or real SMTP delivery was tested. The screenshots use a replay of the recorded live scan.
