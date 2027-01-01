# Changelog

Releases are numbered MAJOR.MINOR.PATCH. Every push to `main` is a release: a
push that fixes or maintains raises PATCH (0.11.5 → 0.11.6), a release that
brings a new feature raises MINOR (→ 0.12.0). Each release is tagged
`v<version>`, published as a GitHub Release, and its Docker images are tagged
with it. The release is `ROUTERFLEET_RELEASE` in `routerfleet/settings.py`;
`scripts/version.py bump patch|minor` raises it.

Only the newest release is published: each release deletes the older ones,
with their tags and images. Use `:latest`.

A release that changes how backup rows are written, or the database columns
the Zabbix kit reads, says so under **Monitoring**.

## [0.52.8] - 2027-01-01

Includes 0.52.6 and 0.52.7, which were not released on their own.

### Security
- **cbor2 6.4.0** closes two advisories in the decoder. A value carrying nested
  shared references could be made to expand exponentially while it was read,
  and a decimal fraction or a bigfloat with a very large mantissa or exponent
  took time that grew with the square of its size; an integer longer than
  Python's own conversion limit is now refused instead of decoded. The errors
  it raises no longer quote the whole of an oversized container. This is the
  decoder the passkey code reads an attestation object with, so those bytes
  come from whoever is registering a key or signing in.
- **The images carry Alpine's corrected C library.** In musl before 1.2.6-r9 a
  netlink answer was trusted without checking that the kernel had sent it or
  that the message was whole, so a process holding CAP_NET_ADMIN could reach
  code execution inside any process that lists the network interfaces.
  RouterFleet's containers hold no such capability - monitoring drops every
  capability and takes back only NET_RAW - so nothing here was reachable, but
  the corrected library belongs in the images.
- **SQLite in the images** (3.54.1-r2) closes two heap overflows in full-text
  search. RouterFleet keeps nothing in SQLite - an installation stores
  everything in PostgreSQL - and uses no full-text search, so this one was out
  of reach as well.

### Changed
- **AdminLTE 4.10.6** (the interface): content set to stay in place now does so
  inside the main area of a fixed layout, sidebar submenus and cards slide open
  and shut instead of jumping, and keyboard use and the display of form errors
  are better. No markup changed.
- **diff2html 3.8.34** (backup comparison): thirteen fixes to how a diff is
  read - a hunk ends at the text that follows it, blank lines match blank
  lines, a merge of more than two parents is read, the old line numbers of a
  combined diff are right, the size limits count only hunk lines, file names
  are taken from the git header line, a file against `/dev/null` is shown as
  added or deleted, and the language is taken from the file's own name, looked
  up in highlight.js, rather than from the folders above it.
- **Chart.js 4.6.4** (the graphs on the status page): it reuses the metadata of
  the datasets already visible while it updates stacks.
- **invoke 3.0.4** and **coverage 7.18.1** for the test suite.
- Each library is checked against the SHA-512 npm publishes, and all three are
  signed there; none gained network, cookie or storage access or any dynamic
  code beyond what the release in use already had.
- Already the newest, and left alone: Django 6.1.4 and every other Python
  dependency of the application and the monitoring image, the other eleven
  browser libraries, Trivy 0.77.0, cosign 3.1.7, gosu 1.20, Go 1.27.5 and every
  GitHub Action. No base image has been republished since 0.52.5 - Python
  3.15.3, Alpine 3.25.1, nginx 1.31.11 and PostgreSQL 18.7 are still the
  newest, and Python 3.16 has yet to leave pre-release. PostgreSQL stays on
  18.7; 19 moves every database and will be a release of its own, announced.

### Fixed
- **The release itself could not be built** while another program on the build
  machine held port 443: four stack checks stopped there over 0.52.5 and
  0.52.6. The checks now publish the stack on ports 8080 and 8443, the way an
  installation does where a web server is already on the usual ones, and the
  `.env` they write carries both - `migrate-database.sh` reads the ports from
  there, and it has to check the ports that are really published. Inside the
  containers nginx still listens on 80 and 443, and an HTTP request is still
  sent on to the port actually published, rendered by the same `rf_https.sh`
  as always. Nothing about an installation changes.

## [0.52.5] - 2026-12-23

### Changed
- **diff2html 3.8.22** (backup comparison): five fixes to how a unified diff is
  read - a blank context line kept without a prefix, a file kept when the diff
  carries no `a/` and `b/` prefixes, a last line that begins with `---` parsed
  as content, the second block's line numbering reset per block, and a
  configured prefix that starts with a git prefix removed once. Device
  configuration is compared as text, so these are the paths the comparison
  takes. Checked against the SHA-512 npm publishes, built and signed by the
  project's own CI, the same dependencies, and the file served gained no
  network, cookie or storage access and no dynamic code; the stylesheet is
  unchanged.
- **Images rebuilt** so every Alpine package is the newest at build time.
- Already the newest, and left alone: every Python dependency of the
  application, the monitoring image and the test suite (35 pins, checked
  against the index), the other thirteen browser libraries, Trivy 0.77.0,
  cosign 3.1.7, gosu 1.20, Go 1.27.5 and every GitHub Action. No base image has
  been republished since 0.52.4 - Python 3.15.3, Alpine 3.25.1, nginx 1.31.11
  and PostgreSQL 18.7 are still the newest - and no package these images
  install carries a new security fix, so **this release closes no
  vulnerability**: it is maintenance. PostgreSQL stays on 18.7; 19 moves every
  database and will be a release of its own, announced.

## [0.52.4] - 2026-12-20

### Security
- **urllib3 2.8.1** in the application and in the monitoring image: three high
  and one moderate severity fix - proxy headers disclosed through a tunnel on a
  low-level redirect, a multi-member gzip answer that repeats data until memory
  runs out, a chunked answer with a negative chunk size that stalls the reader,
  and chunked Brotli that can loop forever. This is the library every
  outbound call travels on - the update check, the vendor release lists, the
  notification channels - and the one the monitoring container reports with.
- **webauthn 3.1.0**: registering a passkey now checks that a *packed* or *tpm*
  attestation certificate meets the WebAuthn requirements, and that the
  certificate's AAGUID is the authenticator's own.
- **The code scanning workflow on CodeQL action 4.39.7**: it closes an advisory
  of its own - a token given to the action could be left behind in a later step,
  a debug artifact or the Actions cache - and picks up the analysis engine that
  closes another.
- **cosign 3.1.7 signs the release images** (was 3.1.4): three security
  advisories were fixed in 3.1.6.
- **Images rebuilt** on the bases republished since 0.52.3 - Python 3.15.3 of
  17 December, Alpine 3.25.1, nginx 1.31.11, PostgreSQL 18.7 - with every
  Alpine package upgraded at build; the builder of gosu follows the
  republished Go 1.27.5 image, pinned to its new digest.

### Changed
- **asgiref 3.14.0**: fixes in the machinery that carries a context between
  threads - a context variable leaked on every call out of a long-lived thread,
  a change made by a coroutine could be lost, and a cancelled call could break
  the next thread-sensitive one. It is what the device console's connection
  runs on.
- **diff2html 3.8.17** (backup comparison): it keeps `" and "` in the name of a
  binary file git reports. Checked against the SHA-512 npm publishes, built and
  signed by the project's own CI, the same dependencies, and the file served
  gained no network, cookie or storage access and no dynamic code.
- **ruff 0.17.8** and **PyYAML 6.0.5** for the test suite.
- Already the newest: Django 6.1.4, cryptography 51.0.1, paramiko 5.1.0 and
  every other Python dependency, every other browser library, Trivy 0.77.0,
  gosu 1.20, Go 1.27.5 and every GitHub Action. Python 3.16 and Go 1.28 are
  only an alpha and a release candidate so far. **PostgreSQL 19.0 was published
  on 19 December; the database image stays on PostgreSQL 18.7**, which is
  supported and has no known vulnerability - a new major version moves every
  database, and that is a release of its own, announced.

## [0.52.3] - 2026-12-15

### Changed
- **uvicorn 0.57.0** (the server of the device console's connection): a new
  shutdown option, off by default - nothing changes in how it runs.
- **Images rebuilt** on the Python 3.15.3 and nginx 1.31.11 base images Docker
  republished on 14 December (newer Alpine packages), with every Alpine
  package upgraded at build. Everything else was already the newest.

## [0.52.2] - 2026-12-13

### Changed
- **Everything in the images at its newest.** Rebuilt on Python 3.15.3,
  PostgreSQL 18.7, nginx 1.31.11 and Alpine 3.25.0, with every Alpine package
  upgraded at build; the builder of gosu (Go 1.27.5) on the image Docker
  republished on 11 December.
- **idna 3.22** in the application and the monitoring image.
- **Browser libraries:** DataTables 3.1.8 (the tables) and diff2html 3.8.16
  (backup comparison) - each checked against its published SHA-512; the
  other libraries were already the newest.

## [0.52.1] - 2026-12-10

### Changed
- **The status bar says whether all is well.** Its left side was grey at rest,
  which read like something was off. Now: **green *Ready*** when the page's
  check of the server succeeds and the installation reports no problem; **red
  *Needs attention*** while a warning shows beside it (a stopped scheduler, a
  filling disk); **amber *Server not answering*** when the check failed. Teal,
  pulsing *Live* is unchanged. It follows the check each open page makes every
  half minute, so it changes without a reload.

## [0.52.0] - 2026-12-10

### Added
- **How often device information is read is a setting**: System settings →
  Devices → *Device information*, from every hour to every week, **every 24
  hours unless changed** (an upgraded installation keeps 24). The read includes
  each device's update check, so a new release - a RouterOS 7.25.3, say - is
  shown at the latest one interval after it is published; a shorter interval
  means fresher versions and a few more SSH logins on the devices. A device
  whose check gave no version is still tried again every hour, and *Update
  information* still reads any device at once. Administrators only; changes
  are in the Audit Log. (A new migration adds where the setting is kept.)

### Changed
- **The confirmation of an action** (the small sum asked before deleting,
  updating, removing): the question, the sum and then the answer and its two
  buttons on one row, spaced and of one height - no longer pressed together -
  with the message of a wrong answer beneath. On a phone the buttons keep
  their icons only, as everywhere else.

## [0.51.1] - 2026-12-09

### Security
- **gosu in the database image built with Go 1.27.5** (was 1.27.4): six
  vulnerabilities of Go's standard library, fixed in 1.27.5, were in the gosu
  binary the image uses to drop root - the scan of 0.51.0 listed them, not yet
  rated. The build image is pinned by digest (Alpine 3.25).
- **nginx 1.31.11** (six security fixes) in the web server image. It changed
  how an empty `root` is handled, and the static files were served with
  `root /` - empty once nginx drops the trailing slash - so every static file
  would have answered 404 (CI stopped the release). They are served from
  `/var/www/static` now, a link to the same `/static` mount: no compose file
  changes. A test keeps an empty root out.

## [0.51.0] - 2026-12-09

### Security
- **No PostgreSQL 16 left in the database image.** Its programs were kept only
  for the automatic move to PostgreSQL 18 (0.28 to 0.50); they are removed, and
  the image follows the newest Alpine again (3.25). Every image has no known
  vulnerability.
- **diff2html 3.8.13** (was 3.5.0, held back in 0.50.1 after 22 releases in
  three days). Checked before taking it: every release built and signed by the
  project's own CI (npm provenance), no install hooks, the same dependencies,
  and the file served gained no network, cookie or storage access and no
  dynamic code.

### Changed
- **A database still on PostgreSQL 16 is never opened by the image now.** On
  any compose file of RouterFleet Improved, from before 0.24 on, it keeps the
  database container from starting - nothing is changed - and the log gives the
  steps: the current compose file, then `scripts/migrate-database.sh`, which
  reads the old database with the official `postgres:16` image, moves it by
  export and re-import, compares every table and role, and records the move;
  the first start on PostgreSQL 18 then removes the PostgreSQL 16 files. Take a
  backup first. Databases already moved (by 0.28 to 0.50 or by the script) are
  not concerned - including those 0.50 moved inside a compose file from before
  0.24, which keep running from `pg18/`.
- `RF_AUTO_MIGRATE` is gone: moving is always the script's job now.
- CI tests the compose file of 0.23 end to end: a new installation and a
  database moved by 0.50 run from `pg18/`; a PostgreSQL 16 database with data
  is not opened and its files stay untouched; the steps the log gives move it,
  every value intact, and empty the old volume.

## [0.50.1] - 2026-12-08

### Security
- Python dependencies to their newest releases: cryptography 51.0.1 (fixes two
  regressions of 51.0.0; RouterFleet's keys and tokens were not affected), idna
  3.21, uvicorn 0.56.0.
- Browser libraries: AdminLTE 4.10.5, Chart.js 4.6.3 (each checked against the
  SHA-512 npm publishes).
- **Alpine 3.25** for the scheduler image (was 3.24), and for the application
  and monitoring images through their Python 3.15 base.
- **The database image stays on Alpine 3.24, pinned**: Alpine 3.25 no longer
  has the PostgreSQL 16 package the automatic move to PostgreSQL 18 needs, and
  following the newest Alpine would have broken the image. 3.24 is supported
  and receives security updates; the image moves on when the PostgreSQL 16
  programs are removed. A test keeps the pin.
- Not updated on purpose: **diff2html** stays at 3.5.0 - it published 22
  releases in three days; it is updated once its releases have settled.
- Already the newest: Django 6.1.4, Python 3.15.2, nginx 1.31.10, PostgreSQL
  18.7, Go 1.27.4, gosu 1.20, every other browser library, Trivy 0.77.0 and
  every GitHub Action.

## [0.50.0] - 2026-12-03

### Security
- **The Debian PostgreSQL 16 image is gone - and with it its 1 critical and 64
  high vulnerabilities, none of which Debian has fixed.** The image a compose
  file from before 0.24 pulls, `routerfleet-postgres`, is now the PostgreSQL 18
  image (Alpine, no known vulnerability), published under both names. Every
  image is held to the same rule: no critical or high vulnerability.

### Changed
- **A compose file from before 0.24 moves to PostgreSQL 18 by the usual
  update** (`docker compose pull && docker compose up -d`), nothing to change.
  At its first start the database moves the PostgreSQL 16 database in its
  volume the way the current compose file does - copy, export, import, every
  table and role compared - into PostgreSQL 18 in `pg18/` inside the same
  volume, and **once the move is verified the PostgreSQL 16 files are
  removed**. Take a backup first. If anything differs, the database does not
  start and the PostgreSQL 16 files stay untouched; the upgrade guide has the
  commands to retry or to go back (`image: postgres:16`). It needs free space
  about three times the size of the database.
- **The current compose file mounts the old volume writable**, so its
  PostgreSQL 16 files are removed too once a move is verified - by the first
  start, or by the start after `scripts/migrate-database.sh`. Every verified
  move leaves a record, and only a move with that record has its old files
  removed: a PostgreSQL 16 volume attached later is never removed on a guess.
  A compose file from 0.24 to 0.49 mounts it read-only, where nothing may
  remove it; the database's log says what to do at each start.
- The image keeps the PostgreSQL 16 programs for this move (Alpine's package,
  no known vulnerability, never run once moved); a later release, announced,
  removes them.
- Compose files with the official `postgres:16` image (from the projects
  RouterFleet Improved continues) are not changed by an update: the current
  compose file moves them.
- The manual migration script reads the old database with the official
  `postgres:16` image.
- A new CI test runs the compose file of 0.23 with a PostgreSQL 16 database
  holding data, updates it the plain way and checks the moved database, the
  removed files and a second start; no release is published unless it passes.

## [0.49.8] - 2026-12-03

### Security
- **Every image rebuilt** with the updates Alpine and Debian have published
  since 0.49.7; the scan of each image is in these notes. Checked again: every
  piece of software was already at its newest release - Python 3.15.2, Django
  6.1.4 and every Python dependency, Alpine 3.24, nginx 1.31.10, PostgreSQL 18.7
  and 16, Go 1.27.4, gosu 1.20, every browser library, Trivy 0.77.0 and every
  GitHub Action. (Python 3.16 is only an alpha and a release candidate so far.)

## [0.49.7] - 2026-12-02

### Security
- **Django 6.1.4**: two high, one moderate and four low severity security
  fixes, published today.
- **Python 3.15** in the application and monitoring images (was 3.14):
  supported by Django since 6.1.3, every compiled dependency has a build for it,
  and the whole test suite passes on it with SQLite and PostgreSQL.
- Python dependencies to their newest releases: cryptography 51.0.0, bcrypt
  5.1.0, pyOpenSSL 26.5.1.
- Browser libraries to their newest releases, each checked against the SHA-512
  npm publishes: AdminLTE 4.10.4, DataTables 3.1.6, Chart.js 4.6.2, diff2html
  3.5.0 (backup comparison). The others were already the newest.
- Build and scan tools: Trivy 0.77.0, CodeQL action 4.39.5, cosign installer
  4.1.4 (each pinned to its exact commit). The base images (Alpine 3.24, nginx
  1.31.10, PostgreSQL 18.7 and 16, Go 1.27.4) and gosu 1.20 were already the
  newest.

### Fixed
- The check whether a custom HTTPS certificate is trusted by browsers read the
  whole Mozilla store in one go: cryptography already warns about one of its
  authorities and will refuse it in a future release, which would have made
  every certificate read as untrusted. The store is now read certificate by
  certificate, leaving out any it can not read.

## [0.49.6] - 2026-12-01

### Security
- **Every image rebuilt** on the newest base images and with every update
  their distributions have published since the last release; the scan of each
  image is in these notes. Checked: the base images (Python 3.14.10, Alpine
  3.24, nginx 1.31.10, PostgreSQL 18.7 and 16, Go 1.27.4) and gosu 1.20 were
  already the newest, and no Python dependency had a known vulnerability.
- Dependencies updated: uvicorn 0.55.0 (HTTP and WebSocket edge cases fixed,
  faster keep-alive), charset-normalizer 3.5.3 (detection fixes); coverage
  7.18.0 for the tests.
- The PostgreSQL 16 image (`routerfleet-postgres`, for compose files from
  before 0.24 and the move to PostgreSQL 18) keeps Debian's packages, whose
  remaining vulnerabilities have no published fix; it stays on Debian so
  existing databases keep their text ordering. Installations on the current
  compose file use the PostgreSQL 18 image instead - see the upgrade guide.

## [0.49.5] - 2026-11-29

### Changed
- **This week says when.** Configuration changed and Updated show when the
  latest change or update of the week happened - "today 14:05", "yesterday
  09:12", "Tue 18:30" - and the full date when pointed at. A name cut short
  for room shows in full when pointed at.

## [0.49.4] - 2026-11-28

### Fixed
- **The search boxes of the Devices and Backup lists were hidden** (since
  0.49.0): the search for everything was styled with the same class name as
  the lists' search boxes, and its rule hiding a closed dialog hid them too.
  The dialog has names of its own now, and a test keeps a dialog's classes off
  every other element.

### Changed
- **The device list's keyboard**: Enter opens the highlighted device (in the
  search, the highlighted one or the first match), Esc leaves the search, and
  / jumps to the list's own search again - it opened the search for
  everything since 0.49.0; Ctrl+K still does. Moving with ↑ and ↓ loads the
  inspector when the keys rest, and a slower answer never replaces a newer
  one. A line under the list names the keys.

## [0.49.3] - 2026-11-28

Includes 0.49.2, which was not released on its own.

### Security
- **A stored mail server password or ntfy token is only sent to the server it
  was typed for.** Changing the mail server's address, port, security or
  login - or the ntfy server - now asks for it again; before, the stored one
  was used to log in to the new server. Only administrators could do this, but
  the interface treats these secrets as never shown again.
- **No email address in Message Center errors.** A mail server refusing a
  recipient names it, and Message Center is read from level 20: a user's
  personal address could be read there by other operators. Addresses are now
  replaced with `[address]`.
- The example phone number of the user form, and test data, no longer use a
  real country's local format.
- `app_secrets/`, `service_keys/` and `certificates/` are ignored by git and by
  image builds, should someone keep them as folders instead of Docker volumes.

### Changed
- **This week is three cards** - Configuration changed, Updated, Outages - side
  by side, stacked on a phone. Each row is the device's name with what
  happened under it, so a long name no longer collides with the details.
- **Updated says what was updated, not the versions**: Firmware (green, the
  OS) and Bootloader (purple), each on its own line with its mark; the versions
  are on the device's page.

### Fixed
- **Discovered devices keep their order.** Devices heard in the same discovery
  share their last-seen time, and PostgreSQL returned those ties in any order:
  the list could reshuffle between loads, and the device shown on the right
  changed with it. They are now ordered by name, then address.
- The red of a stopped scheduler in the status bar, and of a device down now in
  This week, showed as dark text: the colour was only defined on object pages.

## [0.49.1] - 2026-11-27

### Changed
- **This week: what kind of update.** An update is marked as in the device
  list - green for the system (OS), purple for the bootloader firmware, both
  when a rollout did both - with a legend, and says what changed ("System
  7.24.5 → 7.25.2", "Bootloader → 7.25.2"). Each column now shows its first 10
  devices (was 6); a long line wraps instead of cutting the device's name.

## [0.49.0] - 2026-11-27

### Added
- **One search for everything.** The magnifying glass in the top bar, or
  Ctrl+K (Cmd+K), or / anywhere outside a text field: devices by name or
  address, device groups, backup profiles, Fleet Commander commands, SSH keys,
  users and the pages of the menu ("certificate" finds HTTPS), each opening
  where it is shown. Arrows move, Enter opens, Esc closes. It shows only what
  the user may open.
- **This week**, on the status page: per device, the configuration changes,
  firmware updates and outages of the last 7 days - a device down right now
  first, in red. Each name opens the device, an outage its availability page.
- **The installation's own problems on every page.** The status bar shows when
  the scheduler or the monitoring has stopped (backups, checks and messages
  then just cease), and when the backup disk is 80% full or would be full
  within 30 days; red from 90% or 7 days. Before, the scheduler's state was
  only on the status page.

### Changed
- **Backup disk** (was Backup storage) on the status page shows how full the
  disk is, not the backups' share of it: a disk filled by something else
  stopped backups while the card said a few percent. It also says how much is
  free, how much the backups take and how fast the disk fills - from one
  sample a day, taken by the housekeeping run (a new migration adds where they
  are kept).

## [0.48.0] - 2026-11-27

### Added
- **Device host keys on the SSH Keys page.** Every stored host key, with the
  device at its address and port. A key no device uses - left by a deleted
  device, a device moved to another address, or a connection test - is marked
  **Unused**, listed first and counted in the page's header, so it is clear it
  should go; administrators remove it there, confirmed with a small sum.
  Before, a host key was visible only on its own device's page, so one left
  behind by a deleted device could not be seen, and a device added later at
  that address would have been held to the old key.
- Removing a host key - here or on a device's page - is recorded in the Audit
  Log.

### Security
- **The password change page did not require signing in.** A signed-out
  visitor saw the form, and sending it ended in an error page; no password
  could be changed that way. It now sends the visitor to sign in, like every
  other page - and a test now checks every address of the application this
  way, so a page that forgets it fails before a release.

### Fixed
- An encrypted value read back from the database as a memory view (as some
  database drivers return binary values) failed to decode.

### Engineering
- **Lint in CI**: `ruff check` with the rules in `ruff.toml` (likely bugs,
  unused names, outdated constructs); about a hundred findings fixed, none
  changing what the application does.
- **Branch coverage from 93% to 97.75%**, about 360 new tests; the release gate
  is raised to 97%.
- Tests no longer reach the internet: the update page's test read MikroTik's
  real version pages (its stand-in was never used) and would have failed as
  soon as MikroTik published a new beta; and a test run no longer shares the
  temporary cache of an installation running on the same machine.

## [0.47.4] - 2026-11-27

### Removed
- The Migration timing workflow of 0.47.3: a one-off measurement does not
  belong in the software. Nothing in the app or its images changes.

## [0.47.3] - 2026-11-27

### Added
- **Migration timing** (Actions, started by hand): how long the automatic move
  of a PostgreSQL 16 database to PostgreSQL 18 takes, and how much disk it
  uses, on databases of realistic size - by default 1 GB and 5 GB: years of
  backups over 200 devices, a long audit log and availability history. It
  also reports whether the move stays within the time the database's health
  check allows. The numbers will replace the estimates in the upgrade guide.
  Changes nothing in the app or its images.

## [0.47.2] - 2026-11-27

### Fixed
- **Jobs with no job yet showed a "DataTables warning ... Requested unknown
  parameter '1'" popup** (since 0.45.0). The "No job yet" line was a row of its
  own across the columns, which the table's sorting and paging can not read; the
  table now says it is empty itself, in the same words. A test keeps every
  sortable table free of such rows.

## [0.47.1] - 2026-11-26

### Security
- **A tab left open no longer keeps a sign-in alive.** The half-minute check
  for changes (0.45.2) and the device list's status dots were counted as use,
  so a page left open renewed its session indefinitely. Background requests
  never count as use now: a sign-in ends when its time is up.
- **An ended sign-in sends the page to the sign-in page.** Expired, signed out
  in another tab, or the account switched off: an open page notices within
  half a minute - also on forms and settings pages, as soon as the tab is back
  in front - and goes to sign in; signing in again (password, code or passkey)
  returns to the page it was on. Only a page of this installation is ever
  returned to.
- A full scan of the repository and its history for secrets and personal
  data, and of the code (bandit) and the dependencies (pip-audit): nothing
  found; three tool findings, all on paths on devices or on escaped text,
  annotated, and the image-pruning script now calls GitHub's two hosts only.

## [0.47.0] - 2026-11-26

### Added
- **What's new, in the app.** The update icon in the top bar - and *Update
  available* in the status bar - opens a page laid out like About: what each
  release ahead of the installation brings (added, changed, fixed), newest
  first, then how to update; below, what the installed release brought. Any
  signed-in user can read it. The newer releases' notes come from the
  project's changelog, fetched only while the update check is on and kept for
  an hour; with the check off nothing leaves the installation. The text is
  rendered from escaped words only.

## [0.46.0] - 2026-11-26

### Added
- **File backups can be switched off** - in a backup profile, or for one
  device (*As the backup profile says / Take them / Skip them*). Off, a backup
  is the text alone: the binary file (RouterOS `.backup`, OpenWrt archive) is
  not made on the device, nor downloaded or stored. On by default, as before.

### Changed
- **About**: the supported platforms are the device types the installation
  offers - Cisco IOS / IOS-XE, Huawei VRP, Juniper Junos, MikroTik RouterOS,
  OpenWrt, Ubiquiti airOS, and any type added - read from the device types,
  so the list never goes stale; both buttons in the same colour; the
  introduction centred.
- **The device account's own rights are checked.** Every device information
  read also reads what the account may do (RouterOS: its group's policies). An
  update it may not install is shown **crossed out**: the arrows in the device
  list and on the device page with a slash, *Update system* and *Update
  bootloader* greyed, the missing rights (RouterOS: `write`, `reboot`) in the
  tooltip and in the device's panel; the update pages offer it nothing. The
  check is two settings of the device type, filled in for RouterOS; an answer
  that is not a list of rights blocks nothing.
- **What a read-only device account can and can not do** is said where the
  account is entered (device form, add-device wizard): backups, information,
  the connection test and the update check work; updates are shown, not
  installable. The device documentation lists the RouterOS policies each
  feature needs.

## [0.45.2] - 2026-11-26

### Fixed
- **A page open in another browser showed old data** - after a firmware
  update, say, the version stayed the old one until a reload. An open page
  now checks every half minute, and as soon as its tab is back in front,
  whether devices, backups or jobs changed, and refreshes what it shows in
  place - the device list keeping what was ticked, searched and chosen.

### Changed
- **Users, SSH Keys and Messages are lists again, rows opening on a click**:
  nothing about a user (e-mail, sign-ins), a key or a message shows until its
  row is opened. A link naming one opens its row.

## [0.45.1] - 2026-11-26

### Added
- **Clear List** empties the whole list of discovered devices - new, in RouterFleet
  and hidden - after a small sum; *Remove* takes one device off. Only
  RouterFleet's record goes: a device heard again comes back as new.

### Changed
- **Every action button carries an icon** - Cancel and Back (✕, ←), Save,
  Delete, Connect, Device on the console page, Compare two, Apply, Next,
  Reveal, Turn on/off, the confirmations' ✓ and ✕, the dialogs' buttons - so
  on a phone each shrinks to its icon like the rest. Only the view switches
  of a comparison keep their words.

## [0.45.0] - 2026-11-26

One design for every page. Collections are a list with the chosen item
beside it; histories are one calm table; object pages keep their header,
figures and timeline; forms keep their settings rows. A state is a dot and a
word everywhere.

### Changed
- **Discovered devices** as list and detail: New / In RouterFleet / Hidden,
  a dot for SSH reachability, the chosen device's address, MAC, version,
  protocols, where it was seen, and Add device, Check again, Hide, Show again.
- **Users**: the chosen user's level, contact, second factors, session, last
  sign-in and recent sign-ins as a timeline.
- **SSH Keys**: the chosen key's type, fingerprint, public key with Copy, and
  the devices using it.
- **Fleet Commander**: commands and system commands on the left, the chosen
  command with its schedules and variants on the right (the command page and
  the list are one page now); **Jobs** as one table; tabs Commands / Jobs /
  Schedule defaults.
- **Message Center**: messages on the left, the chosen one's full text,
  channel, state, attempts and error on the right - no more hovering to read.
- **Audit Log**, a device's **availability** and **imports** as calm tables
  under the same header and tabs; dates as 2026-11-26 09:30 everywhere.
- **Object pages** (device, backup, job, task): their section's tabs on top,
  the actions on a row under the title, the state as a dot and a word.
- The remaining card pages (forms, confirmations, comparisons) without the
  coloured stripe, with the same borders, titles and table headings.
- **Action buttons coloured by what they do**, the same on every page: teal
  console and backup, blue command and open, green system update and run,
  purple bootloader, amber edit, red abort and delete, grey hide, copy and
  export. On a phone a button shows its icon alone, its name in a tooltip.
- Device list: the green system-update arrow sits rightmost, the purple
  bootloader one to its left.

## [0.44.0] - 2026-11-26

Includes 0.43.1, which was not released on its own.

### Changed
- **Device Groups and Backup Profiles in the list-and-detail style** of the
  device and backup lists. Groups: the default one starred; the chosen group
  with its devices online/offline, the command schedules using or excluding
  it, its notes and its devices. Profiles: the chosen profile in words -
  daily on which days and at what hour, weekly, monthly, retention, retries,
  unchanged backups, export options - and the devices using it.
- The four list-and-detail pages share one layout and one rule for a
  device's state; their styles are one section of the stylesheet; unused
  imports removed.

## [0.43.1] - 2026-11-26

### Changed
- Device list: the update arrows sit at the right of the row - green for a
  system update, purple for the bootloader, the device page's arrow.
- The device beside the list: its actions carry their icons (console, command,
  update, backup, edit, open), and its recent activity is the dotted timeline
  of the device page again.

## [0.43.0] - 2026-11-25

Includes 0.42.1, which was not released on its own.

### Changed
- **Devices Manager: the list and the chosen device side by side.** The
  devices on the left - name, address, type, a dot for the state, a small ↑
  for an update waiting - and on the right the chosen device: state, address,
  system and version, model, bootloader, last backup and profile, last
  change, next backup, login, locks, recent activity, and the actions allowed.
  ↑/↓ move through the list; the address bar keeps the device; on a phone a
  device opens its own page. Search keeps `!` and `^`; group and state
  filters; ticking devices offers every bulk action in one menu; Export CSV
  writes every field of the devices shown. The column chooser and the
  per-column filters are gone.
- **Backup list: devices and their history.** The devices with a backup in
  the view on the left (All devices first), their backups on the right -
  finish time, schedule, result in words, hash - with each row's actions in a
  menu, Back up now, and ticking two backups to compare them. A day or the
  last 24 hours from the status page stays applied.
- Calm styling on both: no tags, a dot and a word for a state, colour only
  for what needs attention; the tabs of Devices Manager and Backup as
  underlined text. The menu on the left is unchanged.

### Fixed
- The device list now opens filtered to the default group, as the
  documentation always said (it named the group but listed every device).

## [0.42.1] - 2026-11-25

### Changed
- **The SSH key list in the style of the newer pages**: one row a key with
  its type and size (Ed25519, ECDSA P-384, RSA 4096...), its SHA256
  fingerprint - the one `ssh-keygen -l` and the devices show - and how many
  devices use it; *Add an SSH key* closes the list, for those who may add.

## [0.42.0] - 2026-11-25

### Changed
- **SSH Keys have a menu item of their own**, with a key icon, below User
  Manager - no longer a tab of Devices Manager. Same features, key
  generation included; the old addresses lead to the new ones.

### Added
- **Generate an SSH key in RouterFleet.** A new SSH key is generated here or
  pasted as before. The type is yours to choose, by algorithm and size:
  Ed25519 (the default), ECDSA P-256, P-384 or P-521, RSA 2048, 3072 or 4096.
  The key is stored encrypted - protected by a passphrase from the start when
  one is given - and its page opens with the public key and a *Copy* button,
  the key's name at the end of the line so devices list it recognisably.

## [0.41.0] - 2026-11-25

### Changed
- **Sections start closed, everywhere**: Device Discovery, Discovered
  devices, Tools, HTTP access, HTTPS, notifications and their channels, the
  mail server, message settings, updates, the device console, firmware, users,
  device types, Fleet Commander, backup profiles and My Settings show each
  section as a title and a one-line summary - opened on purpose, as System
  settings already did. What you open stays open for the browser session,
  also through the live refresh of a running discovery.
- A section opens by itself when it holds an error, when a required field in
  it is left empty on saving, or when a link points into it. Always shown: a
  running discovery's progress and findings, pages of a single form or list,
  and the steps of a new device type.

## [0.40.2] - 2026-11-25

### Fixed
- The release checks: the new test of the start-up script's settings ran
  them as code, which the coverage report then looked for as a source file;
  it now reads them as the plain value they are. 0.40.0 and 0.40.1 were not
  published; their changes ship in this release.

## [0.40.1] - 2026-11-25

### Fixed
- **SQLite installations did not start**: a comment added in 0.40.0 inside
  the SQLite settings of the start-up script held a double quote, which ended
  the shell string. Caught by the release checks - 0.40.0 was not published;
  its changes ship in this release. Two tests now check the settings the
  script writes.

## [0.40.0] - 2026-11-25

The findings of a second full review, fixed. Upgrading needs nothing; the
current compose file gives monitoring and the scheduler a key volume each.

### Security
- **One HTTP access entry could stop every later update reaching nginx** (and,
  after an nginx restart, take the web interface down): an IPv4 address written
  the IPv6 way (`::ffff:10.0.0.1`) is now stored as IPv4, and nginx's check
  accepts every form that is stored.
- **Aborting a firmware rollout never installs on a device any more**: a step
  that finishes after the abort no longer carries the device into installing.
- **A changed port asks for the device's password again**, like a changed
  address - in the device form and in bulk edit.
- **Browsers no longer fill your RouterFleet login into a device's
  credentials** (device form, bulk edit).
- **Monitoring and the scheduler each get a volume with their own key only**
  (`monitoring_keys`, `cron_keys`): neither can act as the other. 0.38/0.39's
  `service_keys` keeps working.
- **A secret encrypted with another key is never handed on** - not sent to a
  device, not used as an authenticator secret, never encrypted twice - and the
  status page warns administrators.
- Client-address headers are not believed from the host side (the published
  loopback port): no dodging the lockout, no getting someone banned.
- The current password typed in a session (adding a passkey, changing it)
  counts like a sign-in: recorded, and stopped by the lockout.
- *Forget host key* asks for a small sum, checked on the server.
- HSTS only for an uploaded certificate browsers trust.
- Signed-in pages are never kept in the browser cache (`no-store`).
- Accounts without an access level can no longer read the device list through
  the monitoring endpoints.
- The shared discovery folder is no longer world-writable, links planted in it
  are not followed, and a malformed listener file no longer breaks the page.
- Device reads are bounded and time out everywhere (inventory, connection
  test, Fleet Commander, firmware, neighbours); the SCP client takes nothing
  after its file; the reachability probe never reaches the stack's own networks.
- The console says plainly when the page is not HTTPS.

### Fixed
- Backups deleted by housekeeping or with their device left their binary files
  on disk.
- A notification could be sent twice when a sending run took over a minute.
- A LAN discovery could tie up the web workers (reachability checked one
  device after another in the page); two clicks could start two discoveries.
- Status updates by monitoring and by backups could overwrite each other.
- SQLite waits for a lock instead of failing at once; creating a device type
  with its commands is all or nothing; Zabbix no longer counts a queued backup
  as failed.
- Housekeeping removes old discovery runs, discovered devices not heard for 90
  days and long-ended bans.
- Discovery test samples and setup examples are free of environment details.

### Documentation
- Contradictions resolved (HSTS, permission levels, storage thresholds,
  compose version, loopback addresses), stale passages updated (monitoring's
  key, neighbour reads, downloads, channels), and what was missing added:
  volumes, the scheduler's discovery job, the architecture diagram, three
  management commands, Device Discovery permissions, application limits,
  build provenance, and upgrade notes from 0.36 on.

## [0.39.1] - 2026-11-25

### Fixed
- The release no longer fails on a passing error of GitHub's attestation
  service: the build provenance is tried a second time. 0.39.0 stopped there,
  so it got no GitHub Release; its changes ship in this one.

## [0.39.0] - 2026-11-25

### Added
- **Groups in the add-device wizard** (Device Discovery): tick the device
  groups the new device joins - the device list's default group is ticked to
  begin with - or name a new group, created with the device. An existing name,
  whatever its case, is that group.

### Changed
- The wizard says "device": *Add … as a device*, **Add device**.

## [0.38.3] - 2026-11-25

### Fixed
- **The status page's layout is back.** 0.38.2's new status bar used a style
  name the status page already had, which squeezed its charts and cards into
  one row. The bar now has names of its own, and a test makes sure its styles
  never reach another page.

## [0.38.2] - 2026-11-25

### Changed
- Device Discovery: the managed devices to read neighbours from are chosen in
  a scrollable list with a tick per device - its address, device type,
  version and model under the name - with a filter and a count of the chosen
  ones; past 10, the others are greyed out.
- The bottom bar is the status bar: on the left what the page is doing
  ("Ready", or "Live: …" in green while it updates itself), on the right the
  version. The floating "Live" box is gone; the credit line moved to the About
  page alone.
- Device Discovery shows what a discovery found above its timeline, for both
  kinds, one row per known device however many protocols heard it.

## [0.38.1] - 2026-11-25

### Fixed
- The discovery listener could not write its files once the application ran
  unprivileged: the monitoring container's root has every capability dropped
  and obeys file permissions, and the shared discovery folder now lets both
  write. Caught by the release checks - 0.38.0 was not published; its changes
  ship in this release.

## [0.38.0] - 2026-11-25

A security release: the findings of a full review, fixed. Upgrading needs
nothing; taking the new compose file adds two protections (see below).

### Security
- **Backup downloads can no longer write outside their folder.** A device (or
  whatever answers at its address) could make the SCP client write any file of
  the container. A file is now read over the command channel (`cat`) wherever
  the device has a shell, and SCP is used only where that is the only way,
  taking exactly one file at the path RouterFleet chose (no directory, no
  second file, no path in a name, at most 256 MB). airOS's configuration is now
  read over the command channel too, where its commands are the shipped ones.
- **A stored password only goes to the address it was set for**: changing a
  device's address asks for its password (and enable password) again.
  Forgetting a host key is for administrators.
- **Monitoring no longer holds the key to every device password**: with the
  new compose file it mounts only its own key (`service_keys` volume).
- **The scheduler's endpoints need its key** (new compose file): no process
  on the host and no other container can drive the installation through the
  application's port.
- **The application runs as an unprivileged user**; every container runs with
  `no-new-privileges`. `APP_USER=root` in `.env` restores root if needed.
- **Sign-in limits per account**: a successful sign-in clears only that
  account's failures, so holding one account no longer resets the lockout or
  the ban for guesses at others. Docker's own gateway address is never locked
  or banned as a whole.
- **Only monitoring reports a device's status**: a signed-in user or a link
  can no longer mark devices offline; a key in a URL is no longer accepted.
- **Values from devices and vendors are data**: a version reported by a device
  is matched as plain text in command checks; only a plain version from a
  vendor channel goes into an update command; HTTPS fetches go to the address
  that was checked (no second DNS lookup) with a size limit; the SSH console
  connects to the address it checked.
- The discovery listener and its import are bounded (devices, field lengths,
  file size); loopback is never probed.
- HSTS with a certificate browsers trust; an IPv6 access rule with a scope and
  a proxy range trusting almost everyone are refused.
- Adding a passkey asks for the account's password; the CSV import starts only
  from its button, never from a link; the password reset answers in the same
  time whether an account exists or not, with a limit shared by all workers.
- An account without an access level sees only its own settings; usernames
  are unique regardless of case; two simultaneous first-user requests can not
  both create an administrator; the console records the client's real
  address; anonymous actions are audited as anonymous.
- **Published images are the tested ones**: built once, those very images
  started on amd64 and arm64, then tagged, signed and given build provenance.
  `build_and_push.sh` publishes only to a registry of your own.

### Fixed
- A large command output could stall a backup (read after its exit status).
- Key files are written whole or not at all; a quote in a `.env` value can no
  longer break the settings.
- The configuration export: devices whose names became the same folder, extra
  named texts left out, manifest cells a spreadsheet could run as formulas.
- A backup with several binary downloads left the earlier files behind.
- An aborted rollout left devices halfway; a slow firmware upload could be
  started twice.

## [0.37.2] - 2026-11-25

### Changed
- The discovery test samples use documentation values only: neutral device
  names, addresses from 192.0.2.0/24 and MAC addresses from the range reserved
  for documentation.

## [0.37.1] - 2026-11-25

### Fixed
- **Device Discovery showed what a discovery found only on another page**: the
  timeline said a device was "listed under Not in RouterFleet yet", a section
  of Devices Manager → Discovered, so the devices seemed missing. Under the
  timeline, **Found in this discovery** now lists them - new ones first, with
  their reachability and **Add device** for a reachable one - and the timeline
  points there.

## [0.37.0] - 2026-11-25

### Changed
- **Confirmations inline, everywhere**: every confirmation - the sums before
  deleting, aborting, starting an update, changing a system command or
  switching HTTPS off, and the plain ones (removing a passkey, disabling
  hosts) - opens right below what was clicked, like the SSH key page, instead
  of a browser popup or a modal. Enter confirms, Escape cancels, a wrong
  answer asks a new sum; the server checks the confirmation as before.
  Informational notes ("no backup schedule", "the two choices must differ")
  are inline too.
- SSH key page: once revealed, the key's button reads **Hide / Protect**.
- **"Device" instead of "router"**, everywhere it is shown - pages, buttons,
  messages, notifications, the documentation and the Zabbix template's names
  (its keys, tags and macros are unchanged): *Router Manager* is now **Devices
  Manager**, *Add Router* **Add device**, the router list the **device list**.
  Only the name RouterFleet stays. Addresses and internal names are unchanged,
  so links and bookmarks keep working.
- **Device Discovery**, its own menu item: **adjacent devices** (the listener
  on RouterFleet's LAN, the default) or **from managed devices** - the
  neighbour tables of the devices you choose, up to 10, read one after the
  other over SSH. Neighbour tables are no longer read from every device with
  each inventory update. One discovery at a time, followed step by step: the
  steps, a countdown or the device being read, a progress bar, and a timeline
  of what happened when - every device heard or reported, over which protocol,
  new or already in RouterFleet, SSH reachability for a new one, a device that
  could not be read, then a summary. The page refreshes itself from the click
  on; a listener that does not start is reported; the scheduler moves a
  discovery on too.
- **Devices Manager → Discovered** lists the devices only, updating by itself
  while a discovery runs. An unreachable device is framed in yellow, saying
  why, with **Check again** for it alone; the eye hides a device at once,
  without reloading; **Show hidden devices** sits right under the list. One
  row per known device, however many protocols heard it.
- Pages that refresh themselves keep what was typed in a filter.

### Fixed
- A device in the listener's file counted as heard at every import: it is now
  timed by when the listener really heard it.
- Forms sent in the background posted to a wrong address when they had a
  field named "action".

## [0.36.2] - 2026-11-25

### Fixed
- CI's dual-stack check reached the application by its raw IPv6 and IPv4
  addresses without a host name, which Django rightly refuses (400); it now
  sends the host name nginx forwards. No change to the application: 0.36.0
  and 0.36.1 were not published, as their checks did not pass, and their
  changes ship in this release.

## [0.36.1] - 2026-11-25

### Fixed
- **IPv6 was never switched on inside the containers**: the check read the
  size of `/proc/net/if_inet6`, and files under `/proc` always report size 0.
  The application, the console server, nginx and the discovery listener now
  read the file, so they listen on IPv6 beside IPv4 as 0.36.0 described. CI
  now checks on the running stack that gunicorn is on `[::]` and nginx has its
  `[::]` listens.

### Documentation
- Aligned with the features: HTTP access lists and banning in their own
  section of Security (with the `http_access` command in Operations, a pointer
  from HTTPS, the access check in the Architecture request path), dual stack
  and the loopback port in Architecture and Monitoring, My Settings as it is
  now (Security settings, Visualization options, Router address links, Email
  notifications), System settings sections in Users, the README feature list.

## [0.36.0] - 2026-11-25

### Added
- **Discovery** (Router Manager → Discovered): devices revealed by LLDP, CDP
  and MikroTik MNDP, added in one click - the device form filled in with name
  and address, the device type guessed from the announced platform.
  - **From the neighbour tables of managed devices**: a new system command,
    *neighbours*, read with every router information update: RouterOS (MNDP,
    CDP, LLDP), Cisco CDP and LLDP, Junos LLDP details, Huawei LLDP and CDP,
    OpenWrt where lldpd is installed (LLDP and CDP). airOS lists no
    neighbours, but announces itself by CDP and Ubiquiti discovery. Reaches
    every network they touch; nothing to install.
  - **Discover adjacent devices** listens three minutes on RouterFleet's own
    LAN (MNDP, LLDP, CDP, Ubiquiti discovery), with a listener inside the
    monitoring container, dormant - no socket open - until asked; it sends
    nothing; request and findings pass through a file on a shared volume.
  - Already managed devices are matched; others can be hidden.

- **Discovered devices are checked from RouterFleet's host** (their SSH port,
  in parallel, every ten minutes and on request); a reachable one is added by
  an administrator with the **Add to hosts** wizard, by its IP address: the
  device, signing in (with *Test connection*), backups and monitoring.
- **HTTP access lists** (System settings → Security → HTTP access): allow and
  deny entries, IPv4 and IPv6, checked in order - the first match decides -
  then a final policy, Allow unless changed. Enforced by nginx in every HTTPS
  mode; a change that would shut out its author is refused;
  `manage.py http_access --reset` opens access again.
- **Banning after failed sign-ins** (fail2ban-like, built in): 5 failures from
  one address within 10 minutes ban it for 60 minutes (all adjustable) - nginx
  serves it nothing, the application refuses its sign-ins. Addresses an Allow
  entry of the access list matches, loopback and trusted proxies are never
  banned. Current bans listed with Unban.
- **IPv4 and IPv6 everywhere, dual stack**: RouterFleet's own network has IPv6
  beside IPv4 (a private ULA prefix; `IPV6=false` in `.env` only where the
  host's kernel has IPv6 off), so every container has both; nginx, the
  application and the console server listen on both, the application's
  loopback port on 127.0.0.1 and ::1; `SERVER_ADDRESS` takes an IPv6 address, bare or in brackets; devices
  by IPv6 address (brackets optional); links put IPv6 addresses in brackets;
  discovery reads IPv6 management addresses (never link-local ones) and hears
  MNDP over IPv6; the guard on RouterFleet's own networks knows its IPv6
  networks too; an IPv4 client on a dual-stack socket is recorded by its IPv4
  address.

### Changed
- **The monitoring container runs on the host's network** (every right
  dropped but the raw socket, which ping and the listener need), and reaches
  the application on the host's loopback: port 8001 is published on
  `127.0.0.1` only (`MONITORING_PORT` in `.env` changes it). Take the current
  compose file.

## [0.35.1] - 2026-11-24

### Changed
- **The private key is revealed and edited in the key's own page** -
  administrators only: *Reveal / edit* in the private-key box asks a small sum
  (checked by the server), then shows the key there, editable. Saving a
  replaced key, a new passphrase or its removal asks for another sum; *Cancel*
  keeps the stored key. The separate reveal page and the eye in the list are
  gone. Every reveal is still recorded in the change log.
- A protected key gets a new passphrase, or loses it, without being pasted
  again.

## [0.35.0] - 2026-11-24

### Added
- **SSH keys can have a passphrase** (optional, encrypted at rest). A
  protected key is given with it; an unprotected key given with a passphrase
  is stored protected by it. Keys are checked when saved - they must open -
  and the public key is derived when left empty. A red lock marks protected
  keys in the list.

### Changed
- **Private keys are shown only to administrators, on purpose**: never put
  back into the key form (left empty, the stored key is kept); *Show private
  key* (the eye in the list) asks for a small sum first, shows the key on a
  page of its own, and records it in the change log as *Secret shown*.
- **The sign-in page offers passkeys only where the HTTPS settings allow
  them** - HTTPS, reached by a name, a certificate browsers trust.
- **A backup shows a "Binary backup" tile only when it has a binary file**
  (OpenWrt archives, files a device type downloads); otherwise the place shows
  how long the backup took. RouterOS backups are text only.

## [0.34.0] - 2026-11-24

### Added
- **Password reset by email**: *Forgot your password?* on the sign-in page,
  offered only while the mail server works. A link to the account's email
  address, valid for an hour and once; the page answers the same whether an
  account matches or not, does not sign anybody in, and turns away an address
  asking too often.

### Changed
- **The mail server is checked before it is saved**: *Check and save*
  connects and logs in with the settings first; only settings the server
  accepts are saved, and that switches on email notifications and password
  reset. Refused settings are not saved, and the server's answer is shown (the
  password taken out). A server already switched on counts as checked.
- **Email is greyed out until the mail server works**, with the reason: the
  email switches in My Settings (the choices are kept) and the Email type of a
  channel. The email address stays editable - also where a reset link goes.
- **System settings are for administrators only**, and in the menu only for
  them. Their first section is **Media and messaging**: notification channels,
  the mail server, grouping and daily reports. Configuration Managers still
  start and follow device updates from the router list and the device page;
  the firmware repository itself is managed by administrators.
- **Message Center shows the messages only** - what was sent, to which
  channel, what failed; its settings moved to System settings.

## [0.33.2] - 2026-11-24

### Fixed
- **The console font on a phone held upright is small enough now**: the size
  is chosen by measuring the columns that really fit with the browser's own
  monospace font - phones' fonts are wider than the estimate 0.33.1 used - and
  goes down until about 72 columns fit (never under 7 px). Landscape keeps
  14 px.

## [0.33.1] - 2026-11-24

### Changed
- **Phones get denser rows**: less padding, smaller icons and slightly smaller
  text, so titles stay on one line - checked at phone width on every settings
  page, with no page wider than the screen. Titles that were too long are
  shorter (the HTTPS modes, the router address links, system commands without
  their "System:" prefix, a backup-profile switch); the full wording is in the
  line beneath or the tooltip.
- **The device console on a phone held upright** uses a smaller font, so a
  line of device output fits (about 60 columns, never under 8 px); turned to
  landscape, and on larger screens, it keeps 14 px. Turning the phone
  switches at once, and the device is told the new terminal size.

## [0.33.0] - 2026-11-24

### Changed
- **One look for list pages**: each list in a card - a title bar on top, tabs
  underlined, the column names in bold. The choice between two looks is gone
  from My Settings.
- **Adding something is the same everywhere**: the last row of its list - a
  coloured "+" with what it adds and what that means - for users, commands,
  device types, firmware and channels, instead of buttons beside the titles.
- **Colours that identify**: every section of the menu has a tone, and its
  icons carry it - Status sky, Router Manager blue, Backup teal, Fleet
  Commander green, User Manager rose, Message Center orange, Tools indigo,
  System settings purple, Audit Log amber, My Settings cyan - also in the
  menu itself. Grey icons are gone; meanings keep their colour (green up to
  date, amber to be set up, red locked or failing).
- **System settings in collapsible sections**, like My Settings, each with a
  coloured badge and what it holds.
- **My Settings**: the account - username and email - on top.
- **The message filter** is the first row of the message list.
- **The database on Tools**, smaller and clearer: its size on one row, the
  VACUUM FULL switch with a one-line summary (the details open on demand) and
  "Optimize now" as a row of the same group.

## [0.32.0] - 2026-11-24

### Added
- **Change your own password** in *My Settings → Security settings →
  Password*: the current one first, then the new one twice, checked against
  the password rules. Other devices signed in with the account sign in again.
- **Start an update from the device page**: next to the available OS version
  (orange) and the bootloader firmware that can be installed (purple), an arrow
  opens that update - for Configuration Managers and Administrators.

### Changed
- **My Settings in collapsible sections**, closed at first (what you open is
  remembered while you browse): *Security settings* first - authenticator
  app, password, passkeys, session expiration time - then the account,
  *Visualization options* (light or dark, list pages), *Router address links*
  and *Email notifications*. Passkeys are shown greyed out, with the reason,
  where the browser can not use them.
- **The Grouped list style is clearly its own**: tabs as a switch, a tinted
  header band and airy rows; both styles are shown small where you choose.
- Fleet Commander's **System commands** are a collapsible section, closed at
  first, with red locks.
- **Optimizing the database says what it did**: a plain PostgreSQL VACUUM
  makes deleted space reusable but does not shrink the files (its first run
  even adds small maps of free space), so it is no longer reported as "from X
  to Y". The VACUUM FULL option explains what it does, what waits meanwhile,
  what follows and when it is worth it.

## [0.31.0] - 2026-11-24

### Added
- **How long a sign-in lasts is each user's choice** (*My Settings →
  Security settings → Session expiration time*): 1 hour to 2 weeks, **24 hours by default**, from the last use.
  Pages refreshing by themselves and the scheduler's calls do not count, so a
  tab left open does not keep a sign-in alive. Until now every sign-in lasted
  two weeks from signing in.
- **Two styles for the list pages** (*My Settings → Visualization options*): **Cards** - a
  title bar on each list - or **Grouped** - a section title and a rounded
  group, like the settings pages. Each user chooses; the choice follows them to every device.

## [0.30.0] - 2026-11-24

### Added
- **Firmware updates for Huawei VRP**: the shipped type gets its procedure
  where still unset - `startup system-software`, then `reboot fast` with its
  confirmation answered; the upload checked by its size. Its OS version is now
  read as the release (`V200R010C00SPC600`) instead of the VRP number many
  releases share.
- **A Cisco IOS (classic) preset** for bundle-mode devices (ISR G2, Catalyst
  2960): the boot variable, `write memory`, `reload`. Create a device type from
  it; the shipped Cisco type keeps the IOS-XE install mode.
- **Commands can answer the device**: `reboot fast <<< y` answers each
  question that command asks (*[Y/N]*, *[confirm]*, *[yes/no]*), at most three.
- **The device form suggests a dedicated account** with the least rights
  RouterFleet needs, linking per-vendor examples (Devices, "A dedicated
  account").
- CI also starts the SQLite variant and boots the whole stack on arm64.

### Changed
- **Forms in the settings layout** (grouped rows, switches, titled sections):
  the device form, backup profile editor, schedule defaults, Fleet Commander
  commands, variants and schedules, groups, SSH keys, the import tool and the
  HTTPS page. Job history shows the state icons; a protected system command
  shows the red lock.
- **Sign-in lockout per account and address**: failing on purpose from one
  address no longer locks the owner out elsewhere. 5 failures for an account
  from one address lock it there; 5 from one address lock the address; 20 for
  an account from all addresses together lock it everywhere.
- **Passkey sign-in stores nothing until it succeeds**: the challenge is in a
  signed five-minute cookie instead of a session row per request, and stays
  single-use.

### Fixed
- **Versions are compared the way vendors number them**: Huawei
  `V200R010C00SPC600` / `SPC700` and Cisco `15.5(2)T1` / `15.5(3)M` compared as
  equal - a newer file was not offered, and a device could count as updated
  while still on the old release. Pre-releases rank below the release
  (7.21beta3 < 7.21rc1 < 7.21).
- The size check of an uploaded file failed on Cisco `dir` output (the date
  after the size ran into it) and did not read `52,434,816`.
- The test suite runs in about half the time (a fast password hasher in tests
  only).

## [0.29.0] - 2026-11-24

### Changed
- **States are shown as icons**: a green tick when all is well, the warning
  sign in yellow (worth a look), orange (needs attention soon) or red (act
  now), grey for information. On the status page the icon replaces the
  *OK* / *Look* / *Act* tags (pointing at it says it in words, as do screen
  readers); on object pages and in state badges it stands beside the words.
  Backup storage turns yellow from 75 %, orange from 85 %, red from 90 %;
  unmonitored devices are worth a look (yellow).

### Performance
- **Pages appear faster, the first one after signing in above all.** Static
  files carry the hash of their content in their names, so browsers keep them
  for a year and never run an old one after an update; nginx sends them
  compressed (pages themselves never, as they carry the CSRF token). The first
  page after signing in loaded about 1 MB of scripts and styles uncompressed,
  and pages asked for them again.
- The application serves several requests per worker on PostgreSQL (5 workers,
  4 threads each): the scheduler's work with devices, which can take up to a
  minute per job, no longer holds up a page clicked meanwhile. SQLite keeps one
  request per worker.
- The status page reckons the size of the backups at most every 10 minutes
  instead of reading every backup file at every load.
- The application's log shows how long each request took (Operations, "Pages
  are slow").

## [0.28.0] - 2026-11-24

### Changed
- **The move to PostgreSQL 18 happens by itself.** With the current compose
  file, `docker compose pull && docker compose up -d` is all: at its first
  start the new database finds the PostgreSQL 16 database beside it and moves
  it - a copy opened with PostgreSQL 16 (now carried in the database image),
  export, import of the database and its other roles, every table and the
  roles compared, the built-in ordering checked - and only then starts. The
  old volume is never changed and stays the way back. A move that does not
  complete keeps the database from starting, never on part of the data, and
  the log says why and how to try again. Free disk space is checked first.
- `RF_AUTO_MIGRATE=0` keeps the earlier behaviour: the database waits for
  `scripts/migrate-database.sh`, run at a moment you choose.
- The first start of the database may take up to 15 minutes before it counts
  as unhealthy (it moves the old database meanwhile).

## [0.27.2] - 2026-11-24

### Fixed
- **A first update to the current compose file is guided end to end**, after a
  field report where it took several tries:
  - the database's message, when it waits for the migration, lists every
    command - creating the `scripts` folder, downloading the script, running it
    on the host - and the ports to set when another web server holds 80 or 443;
  - the migration script checks the web ports **before** it changes anything,
    and stops with the `.env` line to add when another program holds them;
  - if RouterFleet does not start after a migration that succeeded, the script
    says the database is moved and what to fix;
  - the Updates page, while the database is still PostgreSQL 16, shows the
    commands before anybody takes the new compose file.
- Two checks of the CI migration test could never fail (a negated command does
  not stop a bash step); they test explicitly now.

## [0.27.1] - 2026-11-24

### Changed
- **"Update not checked" says why.** When a device's update check gives no
  version, what the device said is kept and shown - for RouterOS the status of
  its own check, such as `ERROR: could not resolve dns name` - in the version's
  tooltip and on the device page (inventory field *Update check status*).
- **Such a device is checked again after an hour** instead of a day.

## [0.27.0] - 2026-11-23

### Added
- **The rollout page is a timeline**, like a device page: the update and its
  progress, a tile per state, every device with its step, and every step of
  every device - the backup, the upload or download, the install, and after
  each reboot the reachability checks: gone, back over SSH with the version it
  reports, back on the new version. It updates itself.
- **A notification when a firmware update finishes**: a device back online on
  its new version, or an update that failed (event *Firmware update finished*,
  off for existing channels).
- **MikroTik bootloader firmware (RouterBOOT), as a process of its own**:
  a purple arrow in the router list when the device could install a newer
  bootloader firmware (the amber arrow stays the system update), *Update
  bootloader* on the device page and for selected hosts, its own page and
  rollout. The inventory reads the firmware the device can install.
- **Firmware procedures for more platforms**, from the vendors' documentation:
  OpenWrt online updates with `owut` (stable and oldstable channels, across
  major versions), Juniper Junos, Cisco IOS-XE install mode, Ubiquiti airOS.
  Classic IOS and Huawei VRP are not shipped: their reboot always asks for a
  confirmation. Channel lines can carry their own pattern, and a device type
  says whether a newer major version is offered.

### Changed
- A lock shows as a red lock icon - the job page, the router list's lock
  columns - instead of a "locked" tag.

### Fixed
- The rollout page did not update itself while the update ran.

## [0.26.0] - 2026-11-23

### Added
- **Update devices that have an update.** The amber arrow in the router list,
  *Update* on the device page and *Update firmware* for selected hosts open the
  options each device can take, in order: a file of the firmware repository made
  for it (type, model, architecture), newest first; then the device's own online
  update, with the newest version of **every release channel** - for RouterOS
  long-term, stable, testing and development. Only newer versions of the same
  major version are offered. The update runs as a rollout: a backup first, the
  update, the device back on exactly the version offered; one device first,
  then the rest.
- **Online updates are configuration**: each device type lists its release
  channels and where each publishes its newest version, and the system command
  *firmware - online update* says how the device installs it. RouterOS ships
  with both; other types can be given them.

## [0.25.2] - 2026-11-23

### Fixed
- **A refused backup could still count as successful.** 0.24.2 recognised a
  stored refusal by RouterOS's error text; field reports show one whose stored
  text was not that line, while its console recorded the device's exit code 1.
  On upgrade, a successful backup whose console shows a non-zero exit code for
  a command of its first phase becomes a failed one, with the reason (backups
  made from 0.24.2 on are failed at once).
- **Outages left open for disabled or unmonitored hosts end on upgrade.** 0.25.0
  ended them only for hosts disabled from then on. Each ends when its host was
  disabled, or where it began when that is not known - counting it to the
  upgrade would invent downtime.
- **An outage ended by disabling a host counted as no downtime at all**: its
  length was left at 0 (0.25.0). It is now counted.

### Documentation
- **Zabbix kit**: how to fetch it onto the Docker host (it is in the
  repository, not in the images); that the move to PostgreSQL 18 carries its
  role from 0.25.1 on, and a move made before needs the role's SQL again; and
  not to link Zabbix's generic PostgreSQL templates to the kit's role (they need
  `pg_monitor` and fill the database log with permission errors without it).

### Maintenance
- The CI migration test also checks that a role's `pg_monitor` membership comes
  along (`pg_ls_waldir()` readable after the move).
- A test checks that every column the kit's role is granted exists in the
  database, so a change that would break the kit's SQL is caught before a
  release.

## [0.25.1] - 2026-11-23

### Fixed
- **The move to PostgreSQL 18 carries other database roles along**: a role
  such as the Zabbix kit's `zbx_monitor` lives beside the database, not in its
  export, so the import stopped at its grants. The script now exports the roles
  (`pg_dumpall --roles-only`, password hashes included), creates them in the
  new database before the import, and compares them afterwards. CI migrates a
  database with the kit's role and checks it signs in and reads only what it
  was granted.
- The CI migration test uses random passwords for every run instead of fixed
  ones written in the workflow.

## [0.25.0] - 2026-11-23

### Added
- **Quick actions** in the router list: the column has a name, and **Back up
  now** starts an instant backup of that device without leaving the list.
- **Enable / Disable the selected hosts** in the router list (level 30). A
  disabled host is neither backed up nor monitored.

### Changed
- **Source data** on the device page is readable: each command with its
  output, real line breaks, in a scrollable box - instead of one line of JSON.

### Fixed
- **A disabled or unmonitored host could still be marked offline**: a status
  report already on its way opened an outage and sent a notification. It is
  ignored now, and disabling a host or switching its monitoring off ends an
  outage that was open, so it does not count as downtime for ever.

## [0.24.3] - 2026-11-23

### Maintenance
- **Every released migration is fingerprinted.** The test that keeps released
  migrations from being edited - what keeps databases of every earlier release
  upgradable - covered 91 of 121: the 30 added from 0.16 to 0.24.2 were not
  pinned. All are now, and a test fails if any migration lacks its
  fingerprint. Nothing changes for installations.

## [0.24.2] - 2026-11-23

### Fixed
- **RouterOS 6 backups failed** with *expected end of command (line 1 column
  10)*: *Include passwords and keys* added `show-sensitive`, a RouterOS 7
  word. Device types now hold the export words per OS version: RouterOS 7 is
  sent `show-sensitive` as before; RouterOS 6 is sent nothing to include
  passwords and keys, and `hide-sensitive` to leave them out.
- **Security: RouterOS 6 backups contained passwords and keys** even with
  *Include passwords and keys* off - RouterOS 6 exports them unless told
  `hide-sensitive`, which it was not. Backups taken before this release keep
  what they contain.
- **A refused command was stored as the backup.** The device's exit code was
  ignored, so its error message became the "configuration" of a successful
  backup. A refused command now fails the backup with the device's message, and
  it is retried. Backups already stored that way become failed ones on upgrade
  (only texts that are a single RouterOS command error are touched).
- **Device details say what a device did not report** instead of leaving the
  row empty: RouterOS on x86 or CHR has no RouterBOARD, so no model version,
  serial or firmware - the row now reads *not reported by the device*.
- The label *Architecture* was misspelled on the device page.
- RouterOS 6.49 (long-term, x86) is covered by the tests with real output:
  versions are read and the update offered.

## [0.24.1] - 2026-11-23

### Fixed
- **The upgrade guide gives the two ways explicitly**: keep your compose file
  (only the images change; the database stays on PostgreSQL 16), or take the
  current one and move the database with the migration script. Before, the
  general steps took the new compose file without saying that a PostgreSQL 16
  installation then needs the script - the database refused to start until it
  ran (no data was ever at risk).

## [0.24.0] - 2026-11-23

### Changed
- **The bundled database is PostgreSQL 18** on Alpine (`routerfleet-postgres18`),
  with the built-in `C.UTF-8` ordering, so text ordering never depends on the C
  library again. Existing installations move by export and re-import with
  `scripts/migrate-database.sh` - the old volume is never touched, and the new
  image refuses to start empty beside it. Compose files from before keep the
  PostgreSQL 16 image, still published, until they migrate.
- **The interface runs on AdminLTE 4 and Bootstrap 5.3**, replacing AdminLTE 3
  and Bootstrap 4, which no longer receives fixes. Pages look as before - same
  layout, colours, switches and dark mode, compared page by page - but no page
  loads jQuery any more: DataTables 3, Tom Select (in place of Chosen) and Font
  Awesome 7, all bundled. Page scripts and styles moved into static files.

### Security
- **A strict Content-Security-Policy on every page.** Only the installation's
  own scripts, styles and fonts load; no page carries inline script, inline
  handlers or inline styles any more, so markup that ever slipped past the
  escaping could not run. Values reach the page scripts as escaped attributes
  instead of being written into JavaScript. The device console alone allows
  inline style elements, which its terminal library needs
  ([Security](docs/security.md#response-headers)).

### Added
- **The ports are settings**: `HTTP_PORT` and `HTTPS_PORT` in `.env` (80 and 443
  by default), for a host where those are already taken - by another web
  server, for example. The compose file stays as shipped, and the HTTP
  redirect goes to the HTTPS port you chose instead of 443.

### Fixed
- **Export as CSV** in the router list works again: it relied on a table
  extension the pages never loaded. The file is written in the browser, and a
  cell that starts like a spreadsheet formula is written as text.
- The release notes of an update are shown as text, never as markup.
- **Forms work behind a published port other than 443** (`8443:443`): nginx
  passed the address on without its port, so Django saw `10.0.0.5` while the
  browser came from `https://10.0.0.5:8443`, and every form - the first one
  after creating the administrator - failed with *CSRF verification failed*.
  The device console was refused the same way. nginx now passes the address as
  the browser sent it, in every HTTPS mode; `SERVER_ADDRESS` needs no port.
- **`HTTPS_MODE_OVERRIDE` and `LETSENCRYPT_STAGING` in `.env` work.** They
  were documented since 0.16.0 but never reached the nginx container, so the
  emergency override and Let's Encrypt's test service did nothing.
- **`.env.example` explains every setting**, grouped (address and ports, HTTPS,
  database, general), with the optional ones commented out at their defaults.
  A test keeps it, the documentation and the compose files in agreement.
- A first installation no longer warns that `POSTGRES_HOST` and `POSTGRES_PORT`
  are not set: with the bundled database they are meant to be empty, and the
  compose files now say so. Nothing changes in how RouterFleet starts.

## [0.23.1] - 2026-11-23

### Security
- **No container has Docker access any more.** The in-app updater ran in the
  scheduler container with the Docker socket - root on the host: anyone running
  code in that container would own the machine. It is removed: the compose
  files mount the socket nowhere, and the scheduler image is back to cron and
  curl (no Docker client, no cosign, no updater script).

### Removed
- **Updates from System settings.** The Updates page keeps the running and the
  newest release, *Check now*, and the command to update on the host. Release
  images stay signed, and docs/updating.md shows how to verify one. An
  installation with the updater set up should drop its socket and update
  volumes from the compose file (docs/updating.md).

## [0.23.0] - 2026-11-23

### Added
- **Check for updates now** (System settings, Updates): asks the update source
  at once instead of waiting for the hourly check, and says what it found -
  update available, up to date, or that the source did not answer (the previous
  answer then stands). Administrators only; once every 30 seconds at most, so
  the button can not flood GitHub; follows UPDATE_CHECK and UPDATE_CHECK_URL.
  The page shows when the last check ran.

- **Database maintenance** (Tools, Database): the database's size, and
  *Optimize* - VACUUM and fresh statistics; on PostgreSQL optionally VACUUM
  FULL to give the space back to the disk. Also `manage.py optimize_database`.
  Statistics are refreshed after every backup clean-up.

- **An update mark in the device list**: an amber arrow after the operations
  of every device with a newer version available - by the same rule as the
  version colours and the status page's counts - whichever columns are shown;
  hovering it names both versions. The operations sit in fixed slots, so every
  icon is at the same place on every row, even where one does not apply.
- **Delete binary backups** (Tools, Backup clean-up): the stored binary
  files of chosen device types - RouterOS `.backup` by default - with their
  count and size shown first; every text backup stays. Confirmed with a sum,
  one entry in the change log.
- **Name, surname and phone** in a user's details (User Manager), shown in the
  user list; the phone is optional, checked, and in the change log.

### Changed
- **RouterOS backups are text only**: the `/export` output, nothing written on
  the device and nothing downloaded - the binary `.backup` is no longer taken.
  Installations whose RouterOS backup commands are as shipped are converted;
  edited ones keep theirs. Backups already stored keep their files until you
  delete them (above). A backup with nothing to download now finishes in one
  step instead of waiting for a second one.
- **Tools, User Manager, Message Center and Fleet Commander** use the layout of
  System settings. The message history can be filtered; grouping and daily
  reports explain each setting beside it; the user list and editor show each
  user's level and second factors.

### Fixed
- **The backup list was slow**: every row fetched its device with a query of
  its own and read the full configuration text and console log it never
  shows, for every backup ever taken. It now reads only the listed columns,
  with the device, in a fixed number of queries; shows the newest 500 (older
  ones by day, or "show all"); and the backup tables have indexes for the
  list, the queue, a device's history and retention. On 3,000 backups: from
  3,014 queries and 0.8 s to 15 queries and 0.04 s. A device's backup page no
  longer reads every earlier configuration text either.
- **Deleting duplicates was slow**: every duplicate was saved on its own, with
  its change detection and change-log work - 6,001 queries for 3,000. They are
  now freed in bulk (21 queries, 0.09 s), and the clean-up page no longer reads
  every configuration text to measure it.
- **Backup rows no longer load their configuration texts and console log**
  unless the code reads them: lists, counts, the scheduler and change detection
  stay light whatever the size of the configurations.
- **Indexes** for the message queue and history, notifications, the change log
  by object, sign-ins by user, downtime by device, and open console sessions.
- **Dark mode**: command payloads on a command's page were light text on a
  light background.

### Security
- **Try on a device** (device types) answers with a fixed sentence per kind of
  failure - refused login, changed host key, no prompt, no answer - and never
  with the error text itself; the cause goes to the log. Reported by CodeQL,
  with two smaller findings: a log line now quotes the device type it names,
  and the pager pattern is written so it is not mistaken for markup.
- **Scheduler image**: cosign is built with the fixed releases of the libraries
  that carried known vulnerabilities (go-chi, OpenTelemetry, x/crypto, x/net),
  and without a version stamp a scanner reads as an old cosign release. The
  four medium and unknown findings of 0.21.3 are gone.
- **Database image**: the GnuPG tools the official postgres image keeps after
  verifying its packages are removed - PostgreSQL never uses them - taking
  their findings (dirmngr, SQLite) with them. The image stays on Debian, so
  existing databases keep their text ordering; Debian's remaining findings have
  no published fix yet and are installed with every release as soon as they do.

### Documentation
- Every guide reflects what the release does: device types and the firmware
  repository in the README, the permission table, security (device types,
  firmware uploads and rollouts, outbound connections), the architecture
  (scheduler entries, data model, volumes), installation and devices.

## [0.22.0] - 2026-11-23

### Added
- **Device types are configuration** (System settings, Device types). How
  RouterFleet talks to a kind of device - one SSH command per channel or an
  interactive shell with a prompt, paging off, an enable step - how it
  recognises it, where each inventory value is found, which backups it takes,
  how it learns which version the device could run, how firmware is installed,
  and which links the device list offers: all edited per type, nothing written
  into the code. The shipped types can be edited and restored.
- **A wizard for new device types**, starting empty or from a shipped type,
  ending with **Try it**: the connection test, the inventory and the text
  backups of the form run against a device, showing what each found - before
  anything is saved.
- **Cisco IOS / IOS-XE, Juniper Junos and Huawei VRP**, through an interactive
  shell: `show running-config`; `show configuration` and its set format;
  `display current-configuration`. An optional enable password per device,
  encrypted and sent only to the stored address.
- **Text backups from command output**, nothing written on the device, with
  **several named texts** per backup where the device type defines them - each
  shown, compared and downloaded on its own, all counted for change detection.
  Lines the type marks as noise (timestamps) never count as a change.
- **Update checks modelled per device type**: the device itself, the vendor's
  release list (https only, an optional confirmation address, cached), and the
  firmware repository - the newest of them counts. A type with none shows "no
  update check configured" instead of a guess.
- **Firmware repository** (System settings): firmware per device type, limited
  to models and an architecture, SHA-256 computed and checked against the
  vendor's when given. **Rollouts**: a fresh backup of each device, upload by
  SCP, the upload verified on the device (SHA-256 or size) before anything is
  installed, the install, and the device must come back reporting the new
  version. One device goes first and alone, the others follow a few at a time;
  any failure stops the rest. RouterOS and OpenWrt procedures ship; the others
  are defined per platform.

### Changed
- RouterOS backups take the text from `/export` output instead of an exported
  file, where the backup commands were not edited (edited ones keep exactly what
  they did). OpenWrt's first "create" line becomes the text command.
- The Winbox link in the device list is a link of the RouterOS device type;
  other types can have their own.

### Removed
- **Mikrotik (Branded)**: its devices become Mikrotik (RouterOS) - the commands
  were the same; only the connection test told them apart. Fleet Commander
  variants for it fold into the RouterOS ones.

### Fixed
- The devices chart test depended on the time of day it ran at.

## [0.21.3] - 2026-11-22

### Fixed
- **The menu needed two taps on a phone** after the sidebar had been left
  collapsed: the first tap was spent on the hover that shows the labels. On
  touch screens the menu no longer expands on hover; one tap opens the page.

## [0.21.2] - 2026-11-22

### Changed
- **Comparing backups on a phone**: a new *Changes* view - every changed part
  in one column, long lines wrapped, removed lines red and added green, with
  old and new line numbers and a count of what changed. Phones open on it;
  wider screens keep side by side. *Side by side* and *Inline* are readable in
  dark mode.
- **The device's OS version card shows the version** it runs, and beside it
  whether it is up to date or which version is available - instead of only
  "Update waiting".

## [0.21.1] - 2026-11-22

### Changed
- **Lists on a phone**: the name, the selection and the quick actions stay on
  each row, side by side, instead of folding behind a "+"; columns that do not
  fit are left out (the name opens everything). The device list shows each
  device's status next to its name.

### Security
- 0.21.0 was stopped by the release gate: the cosign binary in the scheduler
  image bundled a `golang.org/x/net` with a known high-severity vulnerability.
  The image now builds cosign from its pinned source with the fixed library.
- The update request file is written owner-only. Reported by CodeQL.

## [0.21.0] - 2026-11-22

### Added
- **Updates from System settings.** An administrator approves the update with
  their password; the scheduler's updater installs it: only a newer release,
  only if every image is signed by the RouterFleet Improved release workflow
  (Sigstore, checked with cosign), after a database backup, and with the
  previous version and the backup put back if the new one does not start
  healthy. The web application has no Docker access. Needs the current compose
  file once; older ones keep updating by command. See docs/updating.md.
- Release images are signed in CI; their signatures are kept when older images
  are deleted.

- **Unchanged backups per device**: *Unchanged backups* in a device's settings
  follows its backup profile (as every device does after upgrading), or keeps
  every backup in full, or stores only changes - for that device alone. The
  backup clean-up follows the same decision.
- **Backup profiles explain themselves**: what daily, weekly and monthly
  backups are for, and that retention is how many days each is kept.
  *Retain backups on error* is now *Keep old backups while backups are
  failing*, with what it does.

- **Confirming with a small sum**: deleting, aborting, cleaning up and
  removing users ask how much two small numbers add up to, instead of typing a
  word. The server checks the confirmation as before.

### Fixed
- **Editing a user saved nothing but the level**: an email added in User
  Manager - or any change without a new password - was reported as saved but
  dropped. The password is left untouched.
- **Backup clean-up said "Nothing to clean" with thousands of duplicates**: it
  respects profiles that keep every backup, but did not say so. It now shows
  how many duplicates it left alone and how to clean them, and names each
  device's backup profile (with a link), so it is clear which profile decides.
- **Backup profile export options** are named and explained: *Include
  passwords and keys* (`show-sensitive`) and *One line per item* (`terse`).
- System settings mentions where unchanged backups are decided (the backup
  profile).

## [0.20.0] - 2026-11-22

### Added
- **System settings in sections**: Messaging, Display, Backups and jobs,
  Security - each setting of the installation in one place.
- **Default rows per table** (Display): 10, 25, 50 or 100 - what every list
  opens with, for everyone. Upgraded installations keep 10, as before; each
  list still offers the other sizes.

### Fixed
- The change log now records a channel's ntfy server, priority and the
  newer events (backup succeeded, Fleet Commander job with failures) when
  they change.

## [0.19.0] - 2026-11-22

### Added
- **Console: a way back when the connection closes.** *Connection closed*
  appears over the terminal with the reason, a button back to the devices list
  and one to the device; the output can be kept on screen to read or copy.
- **Devices remember when they were enabled or disabled**, on every save,
  single or bulk. Upgrading fills it in from the change log; a device already
  disabled with no record counts as off since its last change.

### Fixed
- **The devices chart showed wrong figures.** Online counted only devices whose
  status had changed before that day, so the line climbed as devices merely
  changed state; a device that changed today vanished from earlier days; and
  disabled devices were dated from change-log entries a bulk edit does not
  write per device, so a bulk disable appeared all on one day. Each day now
  counts each device once, from the day it was added: disabled from when it was
  switched off, offline during the offline periods the monitoring recorded,
  online otherwise.
- **Dark mode: command payloads and output were unreadable** (dark text on a
  dark background), as were other blocks styled for a light page.

## [0.18.1] - 2026-11-22

### Security
- **The old channel address carries over only a valid identifier**: the
  redirect from Message Center to System Settings passed the `uuid` value on
  as received; it now passes it only as a parsed UUID. Reported by CodeQL.

## [0.18.0] - 2026-11-22

### Changed
- **Notifications are configured in System Settings.** System Settings opens
  with HTTPS and Notifications; Notifications holds the mail server, the
  channels - email, ntfy, Telegram - each in its own editor, grouping and the
  daily reports, and the way to the message history, which stays in Message
  Center. The old channel and email pages lead there.
- **The channel editor explains each setting** for each type, with where the
  value comes from and realistic examples. A stored token is never shown again;
  leaving it empty keeps it.

### Added
- **ntfy with your own server**: server URL (the public ntfy.sh by default),
  an optional access token for protected topics - encrypted, and only ever sent
  over HTTPS - and a priority from 1 to 5. A server on RouterFleet's own
  internal networks is refused. Existing ntfy channels keep ntfy.sh.

### Removed
- **CallMeBot (WhatsApp) is no longer supported.** Upgrading switches existing
  CallMeBot channels off and keeps them, with their message history; System
  Settings lists them so they can be recreated as email, ntfy or Telegram.
  Messages still queued for them fail with that reason.

## [0.17.1] - 2026-11-22

### Added
- **Device console: a terminal on any device, in the browser.** SSH - the
  device's stored host key checked first - or Telnet where a device has nothing
  else, with the device's backup account (its secret never reaches the
  browser) or another account (the password goes once, encrypted, to the
  device login; never stored or logged). On a phone, with a bar of Esc, Tab,
  Ctrl-C, Ctrl-D and arrows. For Host Manager and above, from the device page
  or the device list. Security: a one-time ticket valid for 60 seconds, never
  in a URL and stored only as a hash; WebSockets refused from other sites and
  without a signed-in session; the level checked again every few seconds;
  addresses on RouterFleet's own internal networks, loopback and link-local
  refused, so a device address can not reach the database or the application;
  Telnet off per device until switched on, and no stored credential ever sent
  over it; one console per device, three per user. It closes at once when the
  page is closed or left, with Disconnect, or when the device ends it; within
  seconds of signing out; within about 40 seconds of a lost browser; after 15
  minutes idle or 4 hours. Each session is in the change log - who, the device,
  the account and when, never what was typed - and in the device's timeline.
  Served by uvicorn beside gunicorn inside the application container; nginx
  passes `/console/ws/` in every HTTPS mode. CI drives a real session to an
  SSH server through nginx on every push.
- **Email notifications.** Each user sets their address in My Settings and
  chooses what to receive: backup failed, backup succeeded (grouped), the daily
  backup and status reports, device offline and back online, and Fleet
  Commander jobs with failures. The mail server - host, port, STARTTLS, SSL/TLS
  or none, an optional login (the password encrypted, never shown again),
  sender address and name, a test email - is set by administrators in Message
  Center, Email. A shared mailbox is a channel of type Email. Administrators can
  set users' addresses in user management.
- **Two new notification events for every channel type**: backup succeeded
  (grouped like failures) and Fleet Commander job with failures. **Off for
  channels that existed**, so an upgrade sends nothing new.
- **Light and dark mode**: the moon in the top bar, or Automatic (the default,
  following the device), Light or Dark in My Settings; drawn in its theme from
  the start, without a white flash.

### Changed
- **Object pages**: the timeline is one vertical column beside the details,
  kept in view while scrolling; the detail panels start collapsed and stay as
  opened, also through live updates; events of the same minute keep their
  order.
- **The Live pill names what is running** ("Live: job running"); the status
  page refreshes quietly, without it.
- **My Settings in the style of a phone's settings**: grouped rows, the router
  address choice saved on tap, passkeys as rows, appearance and email
  notifications.
- **Devices status is a line graph again.**
- **The device form** has *Allow a Telnet console (unencrypted)* and the Telnet
  port.

### Fixed
- **"configuration Manager" is "Configuration Manager".**
- **The menu's icons and labels are aligned** (Backup's label sat further left).

### Monitoring
- No change to how backup rows are written. The application container also
  listens on port 8002 internally, for the console; nothing new is published.

## [0.16.3] - 2026-11-22

### Security
- **Files written to the certificate volume are readable by their owner
  only** (0600): the HTTPS settings and an uploaded certificate's chain, like
  its private key already was. Reported by CodeQL.

## [0.16.2] - 2026-11-22

### Added
- **System settings → HTTPS**, for administrators: a Let's Encrypt
  certificate obtained and renewed automatically (HTTP-01), a certificate you
  provide (checked before use: format, matching key, expiry, domain, trusted by
  browsers or not), a generated self-signed certificate, or HTTPS off - behind
  a reverse proxy that serves HTTPS, or plain HTTP. The page shows what nginx
  applied, the certificate's expiry and whether passkeys can work (HTTPS, a
  domain name, a trusted certificate), and warns before a change that would
  stop them for users who have one. Switching HTTPS off takes a red button and
  a sum to solve in a popup. nginx renders its configuration from fixed
  templates, tests it and reloads; a configuration it refuses is never used.
  The private key of an uploaded certificate never reaches the database.
  `manage.py https reset` and `HTTPS_MODE_OVERRIDE` in `.env` are the way back
  if a change locks you out. **On upgrade nothing changes**: HTTPS follows
  `HTTPS_REDIRECT_POLICY`, and the certificate already deployed stays.

### Changed
- **Object pages in the "Hero & timeline" layout**: a Fleet Commander job, a
  task, a device and a backup open with a hero - a progress ring (job
  progress, device availability over 7 days, backup phase) or a state icon,
  the name, a state chip, key facts and the actions - four tiles (a job:
  succeeded, running, waiting, failed; a device: last backup, failed backups,
  OS version, downtime; a backup: size, binary, change, retries), and a
  timeline of what happened. The details follow below. They update live.
- **"Devices online" is "Devices status"**: stacked by day - online (green),
  offline but enabled (red), disabled (purple, from the day the change log says
  the device was switched off). A part opens those devices.
- **On/off settings are iPhone-style switches** throughout the interface.
- **The logo on the project's GitHub page is 30% larger** (125 pixels, was 96).
- **A new sign-in page**: a central box on a dark navy background, in the
  colours of the logo, with the logo, the name and a short tagline at the top
  inside the box, and "RouterFleet Improved by Alessio Bravi" beneath it. The
  second-factor, first-administrator and signed-out pages share it. Fields
  carry labels for screen readers and the browser's autocomplete hints, the
  username field is focused on arrival, and the box fits a phone screen.
- **Notifications are a balloon at the top centre of the page**, gone after 5
  seconds - a bar shows the time left, and pauses while the pointer rests on
  it - or on a click. Several stack. They show text only: a device name in a
  notification can no longer insert markup, which the side toasts allowed.

- **Pages update themselves while something on them is running**: a
  Fleet Commander job (with a progress bar: tasks finished out of the total,
  and how many failed) and its tasks, the job list, a backup and the backup
  list, and a device's page while a backup, a command or an information read is
  under way. A "Live" pill shows while it updates; it stops by itself once
  everything has finished, pauses while the tab is hidden, never replaces a
  field being typed in, and stops on an expired session. The status page's
  cards refresh every 30 seconds.

### Monitoring
- No change to how backup rows are written. The compose files now also mount
  the certificate volume in the application container.

### Fixed
- **Two menu entries lit up at once** on a page whose address contains another
  section's name (a device's command page showed Router Manager and Fleet
  Commander). The menu now goes by the start of the address.
- **Saving a router said "it may take a few minutes until monitoring starts"
  whatever was changed**, also when monitoring had just been switched off. The
  message now says what the save means: monitoring off, router disabled,
  monitoring starting, or simply saved.
- **Error messages showed without their red colour** (Django's `error` tag had
  no matching style).

## [0.15.3] - 2026-11-22

### Fixed
- Wording of the 0.15.2 entry and of a test, which named the earlier projects
  outside the places the project's attribution policy allows.

## [0.15.2] - 2026-11-22

### Fixed
- **The upgrade guide's migration counts** for the two earlier projects it
  covers were each two short (11 and 24, not 9 and 22): the two
  system-command migrations of 0.15.0 were missing. Upgrades themselves
  were unaffected.

### Added
- **The upgrade rule is enforced by the test suite**: every released migration -
  all of the predecessors' among them - is pinned by its SHA-256, and a
  migration that is edited, renamed or removed fails the build. The counts in
  the upgrade guide are computed from the real migration plan and checked.

## [0.15.1] - 2026-11-22

### Monitoring
- **Backup rows are a documented contract for integrations** (Backups, "A
  contract for integrations"): every attempt is a row; a backup that kept only
  changes is still a success with its finish time; a failed attempt has no
  finish time; the latest attempt is the highest `id`. Tests enforce it. Future
  changes to it, or to the columns the Zabbix kit reads, are announced under
  this heading. Nothing in how rows are written changed in this release.

### Changed
- **Zabbix kit**: explains why keeping only changes leaves the backup-age
  signal intact, with a query to confirm it after an upgrade; recommends a
  `sudoers` rule scoped to the collector instead of `docker` group membership;
  documents what `-1` and the probe's `0` mean. The column-level grants and the
  `-1` handling stay as they were.

## [0.15.0] - 2026-11-22

### Added
- **System commands.** Everything RouterFleet itself sends to devices - the
  connection test, the inventory and versions read, and each step of a backup
  (create, files to download, remove from the device, clean leftovers) - is a
  Fleet Commander command now, tagged **System**, with one variant per device
  type. Their defaults are exactly what the code sent before. They can not be
  deleted, disabled, scheduled or run by hand. An administrator can edit a
  variant after reviewing the change line by line and confirming it with a red
  button and a sum to solve in the confirmation popup, checked on the server;
  *Restore default* goes back. Every change is recorded in the change log.
- **Test connection**, on the device form (the values typed in, nothing saved)
  and on the device's page (its saved settings).

### Changed
- **Saving a device never connects to it.** The credential test used to run on
  every save, so a device that did not answer could not be disabled, have its
  monitoring switched off, or be added in advance. The import tool does not
  connect either. The address must be a valid IP address or hostname; it no
  longer has to resolve.

### Security
- **The stored password is only sent to the stored address.** Testing a new
  address or port needs the password typed again.

## [0.14.0] - 2026-11-22

### Added
- **Execute a command on one device** from the router list - a terminal icon
  next to edit - or from the device's page, for operators (level 40). Only
  commands with a variant for the device's type are offered.
- **Every manual execution is confirmed first** - on one device, on a
  selection from the list, or on devices and groups from a command's page: a
  confirmation page shows, per device type, the exact commands that will be
  sent, the verification that follows and the devices they go to. Nothing runs
  until it is confirmed, and a command edited after the confirmation page was
  shown is shown again instead of run.
- **The update check is an icon in the top bar**, on every page, next to My
  Settings and sign out: green on the latest release, yellow when an update is
  available (its version in the tooltip, a click opens the release), grey when
  the check is off or has not run yet. It replaces the status page's card.

### Changed
- **The About page** opens with the logo, large and centred.
- **Tools** sits above Audit Log in the menu.
- **Phones**: tables that the list view does not already fold scroll sideways
  inside their card instead of widening the page; chart headers wrap.

### Fixed
- **An up-to-date OpenWrt device was counted as "without version
  information"**: when no newer release was offered, no version was stored to
  compare with. It now counts as up to date; a failed release-list download or
  a snapshot build stays unknown.
- **RouterOS update check waited a fixed 5 seconds** for the device to reach
  MikroTik's update server; a slower answer left the device without
  information. It now reads again every 3 seconds, for up to 15.
- **RouterOS "update available" compared versions as text**: a device ahead of
  its channel was flagged. Versions are compared as numbers, by the rule the
  list colours with.
- **airOS devices**, which can not be checked for updates over SSH, are no
  longer counted as missing information an information update could fill in.

## [0.13.0] - 2026-11-22

### Fixed
- **Retention could delete every backup of a device** offline for longer than
  its retention: an offline device is not attempted, so no failure stopped the
  sweep. A device's newest stored configuration is now never deleted, however
  old.

### Security
- **The first administrator's password is checked like every other.** The
  form that creates the first account - an administrator - accepted any
  password, `1` included; it now applies the same rules as the user manager
  (length, common passwords, entirely numeric, similarity to the username).
- The monitoring container refuses a device address that `fping` would read as
  an option (one starting with `-`), whatever the database holds.

### Added
- **Backup profiles keep only changes.** A scheduled backup whose
  configuration is the same as the device's last stored one is recorded - it
  succeeded, at its time, and counts for backup age - but its text and binary
  are not stored again; it points to the stored backup and is marked
  *unchanged*. The default for new profiles; **profiles that exist when you
  upgrade keep every backup, as before** - an upgrade does not change how
  backups are stored - and can be switched later. *Backup now* backups are
  always stored in full.
- **Tools**, a new section for administrators, with two tools: **Backup
  clean-up** audits the stored backups and frees the duplicates (as unchanged
  backups), removes files no backup refers to, and reconciles the database with
  the disk; **Export latest backups** downloads a zip with each device's latest
  configuration, one file per backup, with a manifest.
- **A redesigned status page.** Charts on top - backups and devices online per
  calendar day, over 7, 15 or 30 days; a click on a day's bar opens that day's
  backups. Below them, modern cards: a coloured edge and a chip saying what to
  do (OK, Look, Act), the number large, the change against the previous 24
  hours, and a sparkline wherever RouterFleet keeps the history - never an
  invented one. A new **Scheduler & monitoring** card turns red when either
  container has stopped working, which otherwise goes unnoticed.
- **Every status card opens what it counts.** Failed backups open the devices
  with a failed backup in the last 24 hours; offline, disabled, unmonitored,
  up to date, missing updates and without information open those devices; the
  backup cards open the last 24 hours of backups. The list says it is filtered,
  and holds exactly as many items as the card shows.
- **Zabbix kit: security and operations items.** Devices without a stored SSH
  host key, host keys learned in the last hour (a rebuilt, replaced - or
  impersonated - device), failed sign-ins over 15 minutes, recent configuration
  changes and failed Fleet Commander jobs, with triggers for the ones worth an
  alarm.
- **A Zabbix integration page** in the documentation (`docs/zabbix.md`): what
  the kit reports, what its role can and cannot read, what it needs, and the
  four setup steps - linked from the README and from its own group in the
  documentation index.

- **A logo.** A controller and three devices inside a hexagon whose rim closes
  on itself with an arrow: continuous improvement of the fleet. It is in the
  application's top-left corner next to the name, in the browser tab, and on
  the README.

### Changed
- **The About page is full width and rewritten**: what RouterFleet Improved by
  Alessio Bravi does, the supported devices, and where it comes from - the
  earlier RouterFleet projects it started from and was inspired by, with their
  authors credited. Its buttons are centred.
- **My Settings has its own menu entry**, at the bottom with About. It used to
  light up User Manager, which is administration.
- The sign-in button, and the code page's, are centred.
- **The Zabbix monitoring role reads only the columns it counts**, also in the
  new tables: whether a sign-in succeeded and when - not who, from where, or the
  keys of open sessions; when a change was recorded - not what it was.
- **A counter the collector cannot read reports `-1`, never `0`**, and one
  trigger fires on it: a missing grant used to look exactly like a healthy
  fleet. This also applies to the existing router and failing-backup counters.

## [0.12.3] - 2026-11-22

### Fixed
- **Command schedules failed with "Server Error (500)" on PostgreSQL.** The
  schedule defaults row is named `schedule_defaults` - 17 characters - in a
  column created for 16, so PostgreSQL refused to store it and every page that
  loads the defaults failed. A migration widens the column; installations
  repair themselves on upgrade, with nothing to do by hand. (The flaw came with
  the schedule defaults of the earlier projects' history.)
- **The change log listed a record's fields in the wrong order on
  PostgreSQL**, which stores JSON without key order. The order is rebuilt from
  the list of fields each model is recorded with, which also corrects the
  entries recorded before this fix.

### Added
- **CI runs the whole test suite on PostgreSQL 16 as well**, including the
  upgrade from both earlier projects' databases. The suite ran on SQLite only,
  which ignores length limits and keeps JSON key order - how both bugs above
  passed every test. A test also checks that every default and choice of every
  text field fits its field.

## [0.12.2] - 2026-11-22

### Fixed
- **Server errors are written to the container log.** With debug mode off,
  Django's default only e-mails a failed request's traceback, so a
  "Server Error (500)" left no trace anywhere an operator looks.
  `docker compose logs routerfleet` now shows the error and its traceback
  (the request line only - never request bodies).

## [0.12.1] - 2026-11-22

### Security
- A notification channel's token and destination are checked again every time a
  message is sent, not only when the channel is saved: a channel saved by an
  earlier version, never checked, could otherwise put an arbitrary path into
  the request to the notification service. Such a channel now fails with a
  message asking to edit it.
- The passkey endpoints answer with a fixed sentence when passkeys cannot be
  used, never with the text of an exception.

## [0.12.0] - 2026-11-22

### Added
- **Second factors.** Each user can turn on an **authenticator app** (TOTP,
  RFC 6238): signing in then asks for the password and a 6-digit code, each code
  is accepted once, and wrong codes count towards the sign-in lockout. And
  **passkeys**: sign in without a password, with the device's fingerprint, face
  or PIN. Both are managed in *My Settings*; an administrator can reset a user's
  second factors, and `manage.py reset_mfa` covers a locked-out sole
  administrator. Passkeys need the installation to be opened by a name with a
  trusted certificate - a browser rule - while the authenticator app works
  everywhere.
- **Update card on the status page:** green when this is the latest release,
  yellow with the version to update to when there is a newer one. The update
  check is now **on by default**: about once an hour it asks GitHub for the
  latest release, with nothing about the installation in the request.
  `UPDATE_CHECK=off` in `.env` turns it off.
- **Zabbix monitoring kit** in `contrib/zabbix/`: per-device backup age and
  result, fleet counters and a self-monitoring collector. Its database role can
  read only the ten columns it needs - not the device passwords, not the
  backed-up configurations - and CI runs it against a real database.

### Changed
- **The home page is the status page.** The former welcome text is the
  **About** page, at the bottom of the menu.
- Status cards are all the same size. **Failed Backups (24h)** and
  **Unmonitored Routers** (renamed from Not Monitored Routers) are green at 0.
  **Routers Up To Date** and **Routers Missing Updates** are hidden while they
  count nothing.
- The title is **RouterFleet Improved** throughout the interface.

### Removed
- **The WireGuard WebAdmin integration**, with its menu entry and pages. An
  upgrade drops its table and the token stored in it.

### Fixed
- A schedule could be saved with an end before its start; it is refused now.

## [0.11.5] - 2026-11-22 - First public release

The first public release of RouterFleet Improved: backup, inventory,
monitoring and remote command management for MikroTik RouterOS, OpenWrt and
Ubiquiti airOS fleets, published as five container images for amd64 and arm64.

An installation of an earlier RouterFleet project upgrades to it in place: its
database is migrated forward on first start, with no export or re-import. The
upgrade paths are tested on every push — see [Upgrading](docs/upgrading.md).

### Features
- **Backups**: daily, weekly, monthly and on demand, with retention per kind,
  text and binary, a line-by-line diff between any two, and a flag on every
  backup that changed the configuration.
- **Fleet Commander**: commands with a payload per device type, run by hand or
  on a schedule, with verified results. A command counts as successful only
  when a verification command proves it.
- **Inventory**: model, serial, OS and firmware version, architecture, CPU,
  and the version each device could be upgraded to.
- **Monitoring**: an independent container pings the fleet, records downtime
  and raises notifications on status changes.
- **Notifications**: Telegram, ntfy.sh and CallMeBot (WhatsApp), with
  concatenation and daily reports.
- **Audit log**: every sign-in attempt, and every configuration change field
  by field, in an append-only trail.
- **Bulk import** of devices from CSV, groups, per-user settings and five
  permission levels.

### Security
- Every stored credential is encrypted at rest — device and import passwords,
  SSH private keys, notification and integration tokens — with a key kept
  outside the database.
- Device SSH host keys are trusted on first use and checked on every
  connection; a different key is refused before any credential is sent.
- Every action that changes something is a POST carrying the CSRF token.
- Sign-in attempts are limited: 5 refused attempts for an account or from an
  address within 15 minutes.
- Session and CSRF cookies are `Secure` when HTTPS is enforced; responses carry
  `nosniff`, `X-Frame-Options: DENY` and a same-origin referrer policy; nginx
  does not announce its version.
- The scheduler endpoints are unreachable from outside; the debug endpoints
  need an administrator; the monitoring key never travels in a URL.
- Notification requests are built with encoded parameters, and a channel's
  token never appears in a stored error.
- No secret key in the repository; every outbound request has a timeout;
  nothing is loaded from another host by the browser.

### Release engineering
- Images based on Alpine (the database on Debian), installed with every
  available update, for amd64 and arm64.
- Every release is gated by a Trivy scan: no critical or high vulnerability in
  RouterFleet's images, none with a published fix in the database image, no
  committed secret. Each release's notes list what the scan still found.
- CodeQL code scanning on every push, on pull requests and weekly.
- Every action in CI is pinned to a commit.
- 490+ tests with a branch-coverage gate, the whole stack booted and checked
  in CI, and the upgrade from earlier databases tested on every push.
- Documentation with diagrams of every subsystem, in `docs/`.
