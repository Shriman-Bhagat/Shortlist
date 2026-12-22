# Shortlist

**A personal opportunity tracker for students who hear about openings too late.**

Shortlist collects hiring challenges, ideathons, hackathons, internships and entry-level jobs in one private dashboard. You decide which opportunities qualify. It remembers what you saved, applied to or dismissed. The weekly email includes new qualifying links only.

![React](https://img.shields.io/badge/Frontend-React-149ECA?logo=react&logoColor=white)
![Python](https://img.shields.io/badge/Server-Python%203.11%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Docker](https://img.shields.io/badge/Deployment-Docker%20Compose-2496ED?logo=docker&logoColor=white)

![Discover view with filters, scan status, and application cards](docs/screenshots/discover.png)

| Every six hours | Monday after 8 am IST | One private account | No ChatGPT dependency |
|---|---|---|---|
| Automatic scans while the app runs | One optional digest when new matches exist | Saved state lives in SQLite | No subscription, API key or ChatGPT login needed for core features |

## Contents

- [Choose where to run it](#choose-where-to-run-it)
- [Windows quick start](#windows-quick-start)
- [Phone access](#phone-access)
- [When to trust the feed](#when-to-trust-the-feed)
- [Problem and approach](#problem-and-approach)
- [Application walkthrough](#application-walkthrough)
- [Opportunity lifecycle](#opportunity-lifecycle)
- [System architecture](#system-architecture)
- [Source coverage and recovery](#source-coverage-and-recovery)
- [Weekly email](#weekly-email)
- [Manual GitHub push](#manual-github-push)
- [Database and backups](#database-and-backups)
- [Authentication and security](#authentication-and-security)
- [REST API](#rest-api)
- [Testing and verification](#testing-and-verification)
- [Troubleshooting](#troubleshooting)
- [Repository structure](#repository-structure)

## Choose where to run it

Your laptop is the server. Open the same dashboard on your phone through a private connection. Both devices share one set of preferences and saved applications. You need no VPS, AWS account, Docker installation or ChatGPT subscription.

| Where | How | What must stay on |
|---|---|---|
| Laptop | Double-click start.bat | Python launcher and laptop |
| Phone | Open the private HTTPS address in your browser | Laptop awake, Shortlist running, both devices connected to Tailscale |
| Weekly email | Optional SMTP settings on the same laptop | Laptop running on Monday after 08:00 IST with internet |

The separately hosted ChatGPT site has its own login, settings and database. It does not synchronize with this copy. Turn off its digest if you enable local mail and want only one sender. GitHub is optional for backing up the source code.

## Windows quick start

1. Extract **Shortlist-local-v3.zip** into a folder you can keep. Find **start.bat** next to **app.py**. Avoid running inside the archive.
2. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) if necessary. Verify with `py -3 --version`.
3. Double-click **start.bat**. Leave the window open. It starts the server and a separate monitor, then opens your browser. On first use the console prints a local login. Use **owner** and the password shown. If the browser does not open, visit [the local dashboard](http://127.0.0.1:8787).
4. Save **Requirements**. Allow a few minutes for a live scan. Review the status above your results. Use **Scan now** to request a fresh scan. Refreshing the page alone reloads stored data.
5. Keep the laptop awake when you need remote access. Ctrl+C stops the launcher. Double-click **start.bat** again to resume. If the laptop was asleep, the scheduler checks for an overdue scan on waking.

To choose a password or configure mail, stop the app and run `py -3 configure.py` in the app folder. Restart using **start.bat**. The setup wizard preserves an existing .env. On macOS or Linux use `python3 monitor.py`. The window alert is Windows-specific. The prebuilt interface runs without npm.

**Upgrading from v2.** Stop the old process. Back up its database with `py -3 backup.py`. Extract v3 into a new folder, then copy the old data directory and .env if present into the new Shortlist directory before starting. Never overwrite your only copy of the database. If you used a custom DATA_DIR, retain its path. Avoid running two copies against the same database.

## Phone access

1. Install [Tailscale](https://tailscale.com/download) on the laptop and your phone. Sign in to your own private network on both. Ensure both show as connected. The Personal plan is sufficient.
2. Run **start.bat** on the laptop. Confirm [local access](http://127.0.0.1:8787) works. Leave the default local port at 8787.
3. Double-click **phone.bat** on the laptop. Check the displayed Tailscale Serve configuration first. If an existing app already uses its default HTTPS address, decline the change. Otherwise confirm the prompt. Follow the Tailscale setup link if prompted to enable HTTPS certificates.
4. Open the exact HTTPS address printed by Tailscale on your phone. Sign in as **owner** with your Shortlist password. Bookmark it. The phone can use mobile data or another Wi-Fi network when both devices are connected. The laptop address 127.0.0.1 points to the phone itself when typed on your phone.
5. The proxy runs in the background. Run `tailscale serve status` to see the address again. If this is your only service on that HTTPS port, use `tailscale serve --https=443 off` to remove the mapping.

The helper runs `tailscale serve --bg http://127.0.0.1:8787`. It keeps Shortlist listening only on the laptop. Access is governed by your tailnet permissions plus Shortlist login. Use a private network without shared devices. Do not enable public Funnel, port forwarding or a public firewall exception. See [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve) and [command reference](https://tailscale.com/docs/reference/tailscale-cli/serve).

## When to trust the feed

| Status | Meaning | Your next step |
|---|---|---|
| Waiting for a live scan | Only startup data may be available | Wait for a completed check |
| Checks up to date | Configured checks have no reported errors | Review eligibility on the organizer page |
| Partial coverage | One or more source checks or individual links are incomplete | Expand Source coverage to see exactly what was missed or deferred |
| Unreliable | The latest scan failed, returned zero candidates, ran longer than 15 minutes, went more than 8 hours without a successful scan, or the scheduler or email reported trouble | Read the cause. Check internet and run Scan now. Restart start.bat if stuck |
| Connection lost | Your browser cannot confirm current server data | Treat visible records as cached. Check laptop power, the app window and the private connection |

<img src="docs/screenshots/offline.png" width="320" alt="Disconnected dashboard at phone width">

The open dashboard normally checks every 30 seconds, every 10 seconds during a scan and on returning to the tab. A connection request times out after 8 seconds. The monitor checks the local service separately. On Windows it requests a popup for a serious incident, a missing heartbeat for roughly 100 seconds, or an unexpected server exit. Partial coverage remains visible in the dashboard and is mentioned in a qualifying weekly email. You do not get a separate email for each blocked link.

If a scan fails the app retries in about 15 minutes. Incomplete results never establish that there are no openings. A successful HTTP response can still contain incomplete data. The app cannot detect every silent omission. It cannot send an alert while the laptop is asleep, switched off or the monitor itself is closed. A closed browser receives no phone push notifications. An open tab reconnects when it can. Directly running app.py skips the separate desktop monitor.

## Problem and approach

EY Techathon 7.0 is a useful example. Unstop classified it as a competition. Its registration deadline was 15 January 2027, while the initial idea submission was due on 17 January. A tracker that searches only hackathons or records only the last date could miss registration altogether.

Shortlist checks competition and hackathon feeds separately, reads structured registration fields and uses the earliest relevant registration cutoff when consolidating similar events. The EY listing is also in the explicit watch list. The project includes a regression test for the ₹3 lakh winning award, possible interviews and registration date. A PPI means an interview opportunity. It is not a job guarantee.

## Application walkthrough

### 1. Set the requirements

![Editable requirements with cash threshold, event types and keywords](docs/screenshots/requirements.png)

Select **Requirements**. The controls stay fixed while their values can change. Press **Save requirements** to apply changes. **Reset defaults** edits the form. Save again to persist the reset.

| Control | Starting value | Effect |
|---|---|---|
| Cash prize above | ₹60,000 | A qualifying cash award must strictly exceed the threshold for one entry. A team may split that amount |
| Hiring exception | On | Explicit PPI, PPO or supported hiring language can qualify below the cash threshold |
| Events, internships, jobs | On | Choose the categories you want. Direct jobs have no cash-award requirement |
| Include any keyword | Empty | Comma-separated terms. At least one substring must match when supplied |
| Exclude keywords | Empty | Any matching substring removes the listing |
| Weekly digest | On | Allows the Monday digest if mail is configured |

For example, enter `backend, machine learning, analyst` to narrow the feed. Short search terms can accidentally match unrelated words. Leave the include box blank for broad discovery. Employer names are not a mandatory filter. Eligibility is India-oriented and the connector catalogue is finite.

| Opportunity | Default result |
|---|---|
| ₹60,000 first prize without hiring | Excluded |
| ₹60,001 cash for the winning team | Included |
| ₹4 lakh total pool with no confirmed winning share | Insufficient evidence |
| ₹20,000 prize with explicit finalist interviews | Included when hiring is enabled |
| Eligible development internship | Assessed as an internship |
| Event that has already closed | Removed from Discover |

### 2. Review evidence and apply

![Details view of EY Techathon in the test database](docs/screenshots/listing.png)

Search by employer, skill, title or location. Sort by deadline when you have limited time. The bell shows approaching known deadlines. Open **Details** and follow **Open listing** to confirm degree, batch, team size, location, cash split and current application status. Apply on the organizer’s site. **Mark applied** updates your personal record only.

### 3. Track your decisions

<img src="docs/screenshots/mobile.png" width="310" alt="Applied view at mobile width">

A bookmark keeps a listing in Saved. Applied and Hidden remove it from Discover and the local digest. Restore or undo a status from the details panel. Each record has one status at a time. A saved entry can outlive its deadline, so check the original page before acting.

## Opportunity lifecycle

```mermaid
flowchart TD
    A[Scheduled or manual scan] --> B[Read source directories]
    B --> C{Enough evidence?}
    C -->|No access| D[Coverage review]
    C -->|Yes| E[Normalize and merge]
    E --> F[(SQLite)]
    F --> G{Active and matches rules?}
    G -->|Yes| H[Discover]
    G -->|No| I[Keep history]
    H --> J[Save, hide or mark applied]
    H --> K{New and freshly checked?}
    K -->|Monday and enabled| L[One digest]
```

The historical snapshot gives the app a starting collection. It is dated 22 December 2026. Records disappear from Discover when expired or eight days after the last successful check. The snapshot cannot start an email by itself. A previously seen match can remain visible during a temporary outage. Only the last successful scan supplies email candidates.

## System architecture

```mermaid
flowchart TD
    U[Your browser] --> R[React interface]
    R --> A[Authenticated Python API]
    A --> DB[(SQLite)]
    A --> S[Scanner]
    T[Background scheduler] --> S
    S --> P[Event directories]
    S --> J[Employer boards]
    S --> O[Optional local Ollama]
    S --> DB
    T --> M[Digest filter]
    DB --> M
    M --> E[SMTP mail provider]
```

| Component | Responsibility | Reason for the choice |
|---|---|---|
| React and TypeScript | Search, preferences, statuses and coverage | One browser interface for local and remote use |
| Python standard library | HTTP, scheduling, collection and mail | Minimal runtime setup |
| SQLite | Preferences, delivery history and listings | Portable database for one person |
| Docker Compose | Restart policy and durable volume | Keeps the service independent of a laptop |
| Optional Ollama | Extract a short eligibility quote from supported listings | A local model can assist without controlling admission rules |

A bookmark sends a status update to the API. The server validates the status, updates the row identified by its URL and returns the refreshed feed. Later scans update the listing data and last-seen time while preserving your status. A process lock prevents overlapping scans within one instance.

## Source coverage and recovery

| Source | What gets checked | Limit |
|---|---|---|
| Unstop | Two pages each for hackathons, competitions, internships and jobs, plus watched competition IDs | Later pages can be missed |
| Devfolio | Open event slugs, registration timestamps and individual prize records | Some eligibility and prize descriptions lack usable fields |
| Devpost | Public directory and available event pages | A directory total cannot establish a winner’s prize. Blocked pages appear in review |
| Amazon | Separate software and internship queries | Bounded results and title heuristics |
| Greenhouse, Lever, Ashby | Employer handles in sources.json | Only configured boards are polled |
| Optional Brave Search | Additional event discovery including HackerEarth | Requires a supplied key. Search snippets alone cannot qualify |

The collector retries timeouts, connection errors and selected server errors up to three attempts in total. It stops retrying access denials. After two consecutive Devpost responses with 401, 403 or 429, it pauses remaining Devpost detail checks for 24 hours in the persistent app. The directory remains available. **Scan now** respects the cooldown. Each fresh Actions runner has separate state.

Expand **Source coverage** for source errors, unreadable URLs and deferred links. They are separate from verified matches. Browse those links directly if a deadline is close. A missing result may also reflect a source limit, unsupported markup, ambiguous currency or an eligibility filter. A completed check means a response was processed. It does not certify every listing.

**Changing coverage.** Edit sources.json to add an employer such as `greenhouse:companyhandle` using its actual board name. Add HTTPS event URLs to the events list for supported domains. Validate JSON before restarting. The scanner restricts outbound domains and follows supported redirects. A new domain needs a reviewed connector. Do not put passwords or access tokens inside source URLs.

**Optional AI.** Set OLLAMA_MODEL to a model already installed on your computer. OLLAMA_URL defaults to http://127.0.0.1:11434. Use a reachable private endpoint for a container. The extraction step accepts verbatim text only. If no model is available, deterministic rules keep working. USD_INR defaults to an estimated 85 and can be changed in .env.

## Weekly email

Choose one sender. If you switch to the independent app, turn off the digest in the ChatGPT-hosted copy before enabling independent mail. Separate installations do not share delivery history.

### Send from the running app

Run configure.py before starting the service. For manual setup copy .env.example to .env and fill in the following values locally. Do not send anyone your password.

| Variable | Meaning |
|---|---|
| APP_PASSWORD | Dashboard password, at least 12 characters. Required for Docker |
| SMTP_HOST | Your provider’s SMTP hostname with STARTTLS support |
| SMTP_PORT | Usually 587. Implicit TLS on port 465 is unsupported |
| SMTP_USER | Authenticated sender email address |
| SMTP_PASSWORD | Provider-issued app password or SMTP credential |
| MAIL_TO | Your own destination email |
| BRAVE_SEARCH_KEY | Optional search access |
| DATA_DIR | Optional local database directory. For containers keep the default mounted directory |

The scheduler checks every minute. On Monday after 8 am IST it sends one consolidated email if the most recent successful scan is less than 24 hours old and contains new matches. No new links means no email. The service must be running. A successful SMTP handoff is recorded by ISO week. Previously reported URLs stay suppressed. A provider timeout or database loss can affect duplicate protection.

### Email when the computer is off

GitHub Actions is an optional alternative to keeping a server online for email. It scans weekly and cannot host the interactive dashboard. Complete the next section first.

1. Open the private repository. Under **Settings → Secrets and variables → Actions**, add repository secrets named SMTP_HOST, SMTP_USER, SMTP_PASSWORD and MAIL_TO. Optionally add BRAVE_SEARCH_KEY.
2. Under **Variables**, set ENABLE_WEEKLY to `yes`. Enable Actions in the repository.
3. Open **Actions → Shortlist weekly email**. The schedule targets Monday 08:11 IST. GitHub may delay a scheduled run. Manual runs outside Monday after 08:00 IST perform collection without delivering mail.
4. For custom rules run `python export_rules.py` in the desktop copy. Review weekly-rules.json before committing it. Push that file each time you want to change the workflow’s rules.

The workflow runs from the default branch and uses a cache for the delivery ledger. Cache eviction can lead to repeats. The runner cannot see your local Saved, Applied or Hidden status. Keep local SMTP disabled if using this option.

## Manual GitHub push

Your GitHub credentials stay on your device. Create an empty **private** repository named Shortlist. Leave GitHub’s README, licence and .gitignore creation options unchecked. Install [Git](https://git-scm.com/downloads), open Git Bash in the extracted folder, then run the following.

```bash
git init -b main
git add .
git status --short
```

Review the list. It should include .github/workflows/weekly.yml, .env.example and the documentation images. Stop if it includes a real .env, a database, a personal backup or a token. Replace YOUR-USERNAME with the exact owner shown on GitHub.

```bash
git commit -m "Build Shortlist opportunity tracker"
git remote add origin https://github.com/YOUR-USERNAME/Shortlist.git
git push -u origin main
```

Sign in through Git on your own computer. If Git reports an unknown author, set your name and email using `git config user.name "Your Name"` and `git config user.email "your-address"` in this repository. Then retry the commit. A private repository stores your code. It does not operate the Python server.

## Database and backups

SQLite keeps two tables. The feed table stores the canonical URL, listing JSON, status, first discovery time and last successful read. The settings table stores preferences, scan reports, email history and the generated local password when used. Scope the deployment to one user and one service instance.

Run `python backup.py` locally. In Docker run the following. Replace BACKUP-FILENAME with the exact name printed by the first command.

```bash
docker compose exec shortlist python backup.py
docker compose cp shortlist:/app/data/BACKUP-FILENAME.sqlite ./BACKUP-FILENAME.sqlite
```

The backup uses SQLite’s backup API and checks database integrity. Keep the resulting file private and outside Git. For restoration stop the application, retain a separate copy of the current database, restore the chosen backup to data/radar.sqlite and start the app. In Docker, restore into the existing volume while the service is stopped and retain ownership for the radar user. A separate .env backup is needed for SMTP and a configured password.

## Authentication and security

The single owner account uses HTTP Basic authentication. Keep HTTP on loopback and tunnel remote access through SSH. Do not publish port 8787 to the public internet. The server sends a restrictive content policy, accepts JSON for changes and rejects cross-site browser POST requests. Public listing text is untrusted. Check organizer domains before submitting personal details.

The environment file and SQLite database are sensitive. The generated local password is stored in the database. Backups contain personal state. Keep .env, data, ledger.json and credentials out of Git and Docker build inputs. Do not share the server with multiple users who need isolated accounts.

## REST API

All routes require the owner login. Requests with a JSON body need Content-Type application/json.

| Method | Path | Purpose |
|---|---|---|
| GET | /api/feed | Return stored listings and tracking state |
| POST | /api/feed | Set a known URL to Inbox, Saved, Applied or Hidden |
| GET | /api/rules | Fetch active requirements |
| POST | /api/rules | Validate and replace the complete rules object |
| GET | /api/health | Return scan status, coverage and mail configuration state |
| POST | /api/scan | Request a background scan with an empty JSON object |

A local health check prompts for the password without putting it in the command history.

```bash
curl -u owner http://127.0.0.1:8787/api/health
```

Example request body for saving preferences.

```json
{
  "minimum": 60000,
  "hiring": true,
  "events": true,
  "jobs": true,
  "interns": true,
  "include": "",
  "exclude": "",
  "alerts": true
}
```

## Testing and verification

Run the following from the project directory. The automated tests use isolated data and simulated network and mail responses.

```bash
python -m unittest -v
```

For a live check, start the app, click **Scan now**, and inspect the detailed source report when it finishes. For a development rebuild install Node.js and run `npm ci` followed by `npm run build`. Restart Python after modifying server code.

| 22 December 2026 check | Observation |
|---|---|
| Automated tests | 18 passed |
| Source checks | 18 completed |
| Event links | 61 discovered, 21 read without exception, 2 denied, 38 deferred |
| Candidate processing | 54 unique URLs, 53 after replaying duplicate consolidation |
| Browser verification | Search by requirement, save, open details, mark applied, view on mobile width |

See the [verification record](docs/verification.md) for measurement boundaries. These counts describe a sample run. They are not a forecast of future availability.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Windows cannot find Python | Install Python 3.11+ and reopen PowerShell. Try python instead of py -3 |
| Login repeats | Use owner and the password for this installation. Use the same password on both devices |
| Local port is busy | Stop the old instance or set `$env:PORT="8790"` in PowerShell before starting Python |
| No listings | Check the scan timestamp, reset and save requirements, clear search, then inspect sources |
| HTTP 403 or deferred links | Open Source coverage for direct links. The scanner respects the provider’s access decision |
| No email | Check Monday IST, new links, last successful scan, SMTP configuration and spam folder |
| Duplicate email | Disable extra senders. Check whether the runner cache or SQLite database was reset |
| Phone cannot connect | Check Tailscale on both devices and run tailscale serve status |
| Missing data after an upgrade | Check the working directory, DATA_DIR and Compose volume before creating a new database |

## Repository structure

| File or directory | Responsibility |
|---|---|
| app.py | Authenticated HTTP API, SQLite, scheduler and mail |
| scanner.py | Discovery, source parsing, bounded retries and event merging |
| sources.json | Employer handles and explicitly watched URLs |
| snapshot.json | Dated historical launch data |
| web/ and static/ | Editable frontend source and prebuilt assets |
| configure.py and .env.example | Local setup and optional integrations |
| start.bat and monitor.py | Local launch and failure detection |
| phone.bat | Private phone access through Tailscale Serve |
| push.ps1 | Optional Git push helper |
| Dockerfile and compose.yaml | Persistent container deployment |
| weekly.py and .github/workflows/weekly.yml | Optional hosted weekly email job |
| export_rules.py and weekly-rules.json | Transfer preferences to the workflow |
| test_app.py, test_recovery.py and test_health.py | Local regression suite |
| backup.py | Private SQLite backup tool |
| docs/ | Application screenshots and test evidence |
