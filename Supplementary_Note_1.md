# Supplementary Note 1 — Verification and measurement protocol for SAURUS-CLI v0.4.1

This note lists every command used to produce the measurements in Table 1 and the verification results in Section 3 of the manuscript, so that all reported numbers can be repeated on other hardware. All counts are pinned to data release v1.1.0 and CLI v0.4.1; a mismatch between the expected and observed values below indicates an environment or data-release problem, not a configurable difference. v0.4.1 is a patch release over v0.4.0: every count in Section C is unchanged, and the only measurement affected is the accession-export line count in Section D.

## A. Reference environments

| Environment | Hardware | Container runtime | Storage |
|---|---|---|---|
| Reference workstation (Table 1) | 16-core CPU (13th Gen Intel(R) Core(TM) i7-13620H), 16 GB RAM, 500 GB HDD | Docker version 29.9.3, build 5457199 | local disk |
| ZUPUTO HPC login node (Section 2.7) | shared cluster head node | Singularity 3.6.3, squashfs-tools 4.4 | network (Lustre) home |

## B. Installation and timing (Table 1)

```bash
time pip install saurus-cli                                       # cold cache, incl. dependencies
time pip install --force-reinstall saurus-cli                     # warm pip cache
docker images                                                     # artifact size (CONTENT SIZE)
time docker pull bbeckleyhub/saurus-cli:0.4.1                     # Docker row, install time
time docker run --rm bbeckleyhub/saurus-cli:0.4.1 --lineage USA300 --count
```

Container-on-HPC timing:

```bash
module load containers/singularity/3.6.4
module load squashfs-tools/4.4
time singularity pull -F saurus-cli_0.4.1.sif docker://bbeckleyhub/saurus-cli:0.4.1
time singularity exec saurus-cli_0.4.1.sif saurus --quiet --lineage USA300 --count
```

Measured values (as reported in Table 1):

- PyPI wheel: 17 MB (16.3 MiB), 16 data files plus DATA_VERSION; fresh-venv install including pandas and numpy: 73 s at ~4 Mbit/s (cold cache).
- First query, workstation: 1.6 s (both runs).
- Docker image: 138 MB (CONTENT SIZE); fresh pull: 9.0 s (time docker pull bbeckleyhub/saurus-cli:0.4.1).
- HPC: SIF conversion 41 s (115 MB SIF); query latency 1.8 s.

## C. Query correctness (Table 3; 24/24 agreement expected)

Each command must print the stated count:

```bash
saurus --quiet --lineage USA300 --count                                # 10,448
saurus --quiet --lineage USA300 --country USA --source blood --count   # 1,195
saurus --quiet --lineage USA100 --country USA --source blood --count   # 341
saurus --quiet --st 5 --sccmec II --agr II --capsule 5 --spa t002 --source blood --country USA --count   # 341
saurus --quiet --lineage EMRSA-15 --count                              # 1,209
saurus --quiet --lineage ST152 --count                                 # 16
saurus --quiet --st 152 --count                                        # 749
saurus --quiet --cc 8 --count                                          # 29,135
saurus --quiet --spa t032 --count                                      # 1,294
saurus --quiet --sccmec IV --count                                     # 48,018
saurus --quiet --agr I --count                                         # 75,123
saurus --quiet --capsule 5 --count                                     # 84,006
saurus --quiet --mrsa --count                                          # 80,220
saurus --quiet --mssa --count                                          # 53,940
saurus --quiet --has-sra --count                                       # 22,322
saurus --quiet --year 2020 --count                                     # 10,636
saurus --quiet --amr mecA --count                                      # 45,432
saurus --quiet --amr mecA,tetM --count                                 # 8,060
saurus --quiet --amr mecA,tetM --any --count                           # 45,915
saurus --quiet --amr mecA --vfdb lukS-PV --any --count                 # 47,301
saurus --quiet --vfdb lukS-PV --count                                  # 14,856
saurus --quiet --plasmid rep21 --count                                 # 14,039
saurus --quiet --cc 8 --mrsa --count                                   # 24,161
saurus --quiet --st 5 --agr I --capsule 8 --count                      # 0
```

## D. Export structure (Table 4)

```bash
saurus --quiet --lineage USA300 --format tsv,csv,json,accession,sra,biosample,bioproject -o usa300
wc -l usa300.tsv usa300.csv usa300.json usa300.txt usa300_sra_runs.txt usa300_biosamples.txt usa300_bioprojects.txt
```

Expected line counts: 10,449 / 10,449 / 229,857 / 10,448 / 1,821 / 10,442 / 378.

Note: the accession export terminates in a newline from v0.4.1 (POSIX text-file convention), so `wc -l` reports 10,448 for 10,448 accessions. The v0.4.0 export carried no terminating newline and `wc -l` reported 10,447 for the same 10,448 rows; the TSV, CSV, and JSON counts are unaffected.

## E. Config/flag byte-identity (Section 3.3)

```bash
saurus --config usa100_surveillance.json
saurus --lineage USA100 --country USA --source blood --mrsa --year 2020-2025 --format tsv,accession -o flags_run
sha256sum usa100_surveillance_2020_2025.tsv flags_run.tsv usa100_surveillance_2020_2025.txt flags_run.txt
```

## F. Error paths (Section 2.6)

```bash
saurus --vfdb notagene --count; echo $?     # exit 1, catalogue diagnostic
saurus --lineage NOPE --count; echo $?      # exit 1, available lineages listed
echo '{"badkey": 1}' > bad.json && saurus --config bad.json --count; echo $?   # exit 1, valid keys listed
saurus --lineage USA300 | head -3           # clean exit, no traceback (BrokenPipeError handled)
```

## G. Container deployment (Section 2.7)

```bash
singularity pull -F saurus-cli_0.4.1.sif docker://bbeckleyhub/saurus-cli:0.4.1
singularity exec saurus-cli_0.4.1.sif saurus --version          # v0.4.1, data v1.1.0
singularity run --bind "$HOME/vol:/data" saurus-cli_0.4.1.sif --lineage USA300 --count   # 10,448
ls "$HOME/vol"                                                  # DATA_VERSION + module dirs (entrypoint seeding)
```

## H. Data-release integrity

```bash
python scripts/verify_data_release.py        # release-gate: coverage and checksum checks
sha256sum -c saurus_data.zip.sha256          # bundle checksum (fatal on mismatch)

# Expected: TSV 810a03514446d254620cada4b27c845dea30123a8c5304eaabe35dc1fa14f053, TXT 10b19c5ae0834d366a7cbd88f64953a179816ff5d677be2f35a969c9a58fea15.
saurus init -f saurus_data.zip               # offline install; refuses without the .sha256 sidecar
```

## I. Automated verification summary

```bash
python3 -m pytest tests/                            # 27 passed, 36 skipped (fixture only)
SAURUS_DATA_DIR=<data dir> python3 -m pytest tests/ # 63 passed with the v1.1.0 release data
bash smoke_test_v040.sh                             # PASS 47, OK 8, DIFF 0, FAIL 0 (55 checks)
bash table3_check.sh                                # PASS 11, DIFF 0, FAIL 0
SAURUS_DATA_DIR="$HOME/saurus-cli/data" bash r2_regression_test.sh   # PASS 50, FAIL 0
```

The 63-test suite comprises 27 fixture tests and 36 release-gate tests. The run-everything harness is 55 checks (47 expected-count and 8 recorded-count); the Table 3 spot-check harness covers 11 further queries; and the regression harness re-runs every externally reported case from the review round against the current release pair. All three harnesses, the differential checker script, and their result logs are included with this submission as supplementary files, and both suites were re-run in a clean environment against the PyPI wheel with identical results.

## J. Data provenance

Typing layer generated de novo with the StaphScope pipeline (BMC Genomics 27:261; mlst v2.35.0, spaTyper, SCCmecFinder v1.2.0, agrVATE, ABRicate v1.4.0): early batches on v2.0.0, later batches including the GenBank layer on v2.1.0, with no typing schema change between the two versions; outputs were merged by accession. Run on the ZUPUTO HPC cluster, University of Ghana, from an NCBI Assembly snapshot of approximately 134K genome assemblies downloaded 2026-09-27.
