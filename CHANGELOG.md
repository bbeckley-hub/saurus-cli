# Changelog

All notable changes to SAURUS-CLI are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.4.1] — 2026-12-16

Patch release addressing the final reviewer comments (BMC Bioinformatics,
round 2). Paired with data release `saurus-data-v1.1.0`
([github.com/bbeckley-hub/argus-data](https://github.com/bbeckley-hub/argus-data)),
which is unchanged from v0.4.0.

### Fixed
- **Accession export lacked a terminating newline** — accession lists
  (`.txt`) now end with a POSIX trailing newline, so `wc -l` reports
  10,448 lines for 10,448 genomes (previously 10,447: `wc -l` counts
  newline characters, and the file ended `GCA_...\nGCA_...` without a
  final terminator). TSV, CSV, and JSON exports are unchanged.
- **Missing gene table was silently skipped** — a requested `--amr` /
  `--vfdb` / `--plasmid` module whose annotation table is absent from the
  data directory now aborts with exit code 1 and a catalogue diagnostic,
  in both ALL and `--any` modes (previously the filter was silently
  dropped and the query returned unfiltered metadata matches)

### Added
- **Cohort annotation-coverage warning** — after gene filtering, the CLI
  reports how many genomes of the final selection fall outside the
  module's annotation snapshot and states that the absence of a requested
  gene in those genomes is UNKNOWN, not confirmed absence

### Changed
- **No data or schema changes** — all 24 Table 3 counts are identical to
  v0.4.0; the only reported measurement that moves is the Table 4
  accession line count (10,447 → 10,448)

### Verified
- 55-check smoke harness (`smoke_test_v040.sh`): PASS 47, OK 8, DIFF 0,
  FAIL 0 on CLI v0.4.1 + data v1.1.0
- Table 3 checker: PASS 11, DIFF 0, FAIL 0 (cross-module
  `--amr mecA --vfdb lukS-PV --any` = 47,301)
- R2 regression harness (`r2_regression_test.sh`): PASS 50, FAIL 0
  (offline zip-install checks skip cleanly when no local bundle zip)
- 63-test pytest suite (27 fixture + 36 release-gate)
- `wc -l` on the USA300 accession export = 10,448 (one line per genome,
  trailing newline present)

## [0.4.0] — 2026-11-26

Paired with data release `saurus-data-v1.1.0`
([github.com/bbeckley-hub/argus-data](https://github.com/bbeckley-hub/argus-data)),
which repairs the truncated virulence table shipped in data v1.0.0
(Excel 1,048,575-row cap; the VFDB table has 1,136,551 annotation rows and
98,948 annotated genomes, up from 13,978).

### Added
- **Data releases resolved from the standalone `argus-data` repository** —
  `saurus init` resolves the newest `saurus-data-*` tag, verifies the
  `.sha256` sidecar, and installs; releases are namespaced by tag prefix so
  the other ARGUS CLIs share the same repository without interference
- **`saurus init -v <tag>` verified remotely** — pinned downloads (e.g.
  `-v v1.1.0`) now resolve against the argus-data release assets (previously
  a 404, since data was attached to the code release)
- **Checksum enforcement for offline installs** — `init --from-file` refuses
  to install when the `.sha256` sidecar is missing or fails; the explicit
  `--allow-unverified` flag is the only way to install unverified, and a
  checksum mismatch remains fatal in all cases
- **Validation harnesses** — `smoke_test_v040.sh` (55 checks), a Table 3
  checker, and `r2_regression_test.sh`, which re-runs every test performed
  during external review of v0.3.0 against the corrected release pair
- **Test suite** — 63 pytest tests: 27 regression tests on a synthetic
  fixture bundle plus 36 release-gate tests pinned to the published v1.1.0
  bundle (golden counts and data-content pins)
- **Docker in-image gate** — the build now pins the bundled-data smoke test
  to the expected count (`--lineage USA300` = 10,448), so a wheel carrying
  stale data fails the build instead of shipping

### Fixed
- **Unknown gene in `--any` mode returned the entire collection (134,273)** —
  now aborts with exit code 1 and a diagnostic in both `--any` and ALL modes
- **`--cc` matched nothing for valid clonal complexes** (e.g. `--cc 8 --mrsa`
  returned 0) — CC mapping repaired; `--cc 8 --mrsa` = 24,161
- **`--country` used substring matching** (Oman matched Romania, India
  matched Indiana) — now exact or explicit-prefix semantics
- **`tet(M)` returned 0 rows** — allele-name normalisation makes `tetM` and
  `tet(M)` interchangeable; no regex needed
- **`lineage` key in `--config` was silently ignored** — honoured now; CLI
  flags still override config values
- **Unknown config keys were silently ignored** — now fatal (exit 1)
- **Numeric `--year` values crashed the filter** — handled
- **`saurus init -v <tag>` returned HTTP 404** — data assets moved from the
  code release to the argus-data release repository

### Changed
- **Data release URL** — `saurus init` now downloads from
  `github.com/bbeckley-hub/argus-data` releases (tag prefix `saurus-data-`)
  instead of code-release assets
- **`init --help`** documents the new checksum-enforcement behaviour
- **Toolchain recorded** for the v1.1.0 typing layer: StaphScope v2.0.0–
  v2.1.0 (mlst 2.35.2, Ridom spaTyper, SCCmecFinder 1.2.0, RPet, agrVATE,
  ABRicate 1.4.0)

### Verified
- 24-query differential validation against an independent pandas
  re-implementation (24/24 agreement)
- 63-test pytest suite pinned to the released bundle
- 55-check smoke harness; all ten lineage shortcuts, seven export formats,
  config≡CLI equivalence, and error paths
- Docker build gate: wheel data count ≥ 16, bundled-data smoke = 10,448,
  `--version` reports CLI v0.4.0 + data v1.1.0
- Remote install verified: `saurus init -v v1.1.0` downloads 16.3 MB from
  the argus-data release, checksum verified, 16 files / 16.5 MB

## [0.3.0] — 2026-11-10

### Added
- **`saurus init --from-file <zip>`** — install data from a local zip (offline
  installs, air-gapped HPC, CI/CD cached artifacts)
- **`saurus init --version <tag>`** — pin to a specific data release
  (e.g. `saurus init -v v1.0.0`) for reproducible methods sections
- **`saurus init -o <path>`** — install data to a custom directory
- **`$SAURUS_DATA_DIR` environment variable** — controls where the CLI reads
  and where `saurus init` writes, in priority order above all other defaults
- **XDG data home support** — `~/.local/share/saurus` on Linux,
  `~/Library/Application Support/saurus` on macOS,
  `%LOCALAPPDATA%\saurus` on Windows, and `$XDG_DATA_HOME/saurus` if set
- **Progress bar** during `saurus init` download
- **SHA256 checksum verification** — `saurus init` fetches a `.sha256` sibling
  and refuses to extract on mismatch
- **`DATA_VERSION` file** — bundled in pip/conda/Docker packages and in the
  release zip; `saurus --version` now prints it
- **Docker entrypoint** — auto-seeds `/data` volume from bundled data on first
  run, redirects writes to `/data` for `saurus init` updates
- **`VOLUME ["/data"]`** in the Dockerfile for persistence across container
  restarts and upgrades
- **`--from-file` help text** documenting all `saurus init` options
- **HPC shared-directory pattern** — install once under `/opt/saurus`, export
  `SAURUS_DATA_DIR=/opt/saurus`, all users read the same copy

### Changed
- **Data directory resolution rewritten** — `find_data_dir()` now searches
  `--data-dir`, `$SAURUS_DATA_DIR`, XDG, `~/.saurus/data`, `./data`, and
  `sys.prefix/share/saurus/data` in strict priority order
- **`saurus init` target resolution rewritten** — `_resolve_init_target()`
  overwrites existing writable data in place, otherwise falls back to XDG
  default; **skips read-only locations** (pipx/uv bundled venv data) so
  `saurus init` never fails with `PermissionError`
- **`--version` output** — now shows both CLI version and data version,
  e.g. `Data version: v1.0.0  (/home/user/.local/share/saurus)`
- **Default `--data-dir`** — no longer hardcoded to `./data`; the flag is now
  optional and the search order above is used when omitted
- **Data release URL** — points to `saurus-cli` release assets instead of the
  web repo (`github.com/bbeckley-hub/saurus-cli/releases`), separating code
  releases from data releases
- **CHANGELOG structure** — added `[Unreleased]` section for future work

### Fixed
- **`sarus init` typos** in the "data not found" error message
- **Stale data warning** — `saurus --version` now clearly shows which data
  directory is active, so users can spot stale installs
- **Cross-platform data paths** — Windows `LOCALAPPDATA` and macOS
  `Application Support` are handled explicitly rather than assuming Linux
  conventions
- **`DATA_VERSION` not bundled** — added to `pyproject.toml` `data-files` and
  to the release zip; `--version` no longer reports `unknown` for packaged
  installs

### Removed
- **Dead `include-package-data` and `package-data`** entries in `pyproject.toml`
  — no-ops for `py-modules`-only packages
- **Hardcoded `~/.saurus/data`** as the sole init target

### Verified
- `pip install` → `saurus --lineage USA300 --count` returns 10,448 without
  running `saurus init` (data bundled in wheel)
- `pipx install` → `saurus init` writes to XDG instead of the read-only pipx
  venv, and subsequent queries pick up the new data
- Docker `--rm` fresh run → 10,448 genomes, zero setup
- Docker `-v saurus_data:/data` → volume persists across `docker rm`, updates
  via `saurus init --force`
- `SAURUS_DATA_DIR=/shared/saurus saurus init` → installs to shared location,
  all users read the same copy
- `saurus init --from-file dist/saurus_data.zip` → offline install works with
  checksum verification

## [0.2.0] — 2026-11-05

### Updated
- SAURUS data now covers **134,160 typed genomes** with a 134,184-record
  metadata layer (previous release shipped only the RefSeq subset)
- General improvements across page generation and CLI startup
- Reference counts in `--examples` and `--about` updated to match the
  full collection

### Added
- `--format sra`, `--format biosample`, `--format bioproject` — export SRA
  raw-read accessions, BioSample IDs, and BioProject IDs directly
- `--has-sra` flag — filter to genomes with at least one retrievable SRA run
- `_serialize_list()` helper for deduplicating and sorting SRA/BioSample/
  BioProject outputs (handles comma-separated multi-run cells)

### Fixed
- `--lineage ST152` was matching only the canonical genotype; documented the
  narrower scope in `--examples` and pointed users to `--st 152` for the full
  set

## [0.1.0] — 2026-10-28

### Added
- `saurus init` command to download the SAURUS data bundle to `~/.saurus/data`
- Rotating science quotes in the footer (12 quotes, random per run)
- `--examples` — full gallery of example queries in the terminal
- `--about` — author, affiliation, citations, and links
- `--version` — clean version output
- `--quiet` / `-q` — silent mode for pipelines
- `--debug` — per-filter row-count tracing
- `--lineage` — pre-defined clonal signatures (USA100, USA300, EMRSA-15, etc.)
- Multi-format output via `--format tsv,json,accession` (writes multiple files
  at once)
- ASCII art banner on `--examples`, `--about`, and bare invocation
- ANSI colors (respects `NO_COLOR`, `FORCE_COLOR`, and TTY detection)
- Automatic `~/.saurus/data` search when `./data` is absent

### Fixed
- `BrokenPipeError` when piping output to `head` or `less`
- SCCmec filter previously matched `II` against `III` — now uses proper
  roman-numeral extraction
- Country and source filters now search both normalized and raw columns

### Changed
- Default `--data-dir` falls back through `./data` → `~/.saurus/data`

## [0.0.0] — 2026-10-15

### Added
- Initial release
- Query by MLST, spa, SCCmec (CGE + RPet), agr, capsule
- Metadata filters: country, source, host, collection year
- Gene filters: AMR, virulence, plasmid
- JSON config file support (`--config`)
- Accession-first export model

[Unreleased]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.4.1...HEAD
[0.4.1]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/bbeckley-hub/saurus-cli/compare/v0.0.0...v0.1.0
[0.0.0]: https://github.com/bbeckley-hub/saurus-cli/releases/tag/v0.0.0
