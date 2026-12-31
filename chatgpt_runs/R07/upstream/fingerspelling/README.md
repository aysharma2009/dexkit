# DexKit tactile fingerspelling

Start with the [S06 stand](stand/S06/README.md) and [R06 simulation notes](research/Science-Fair-R06.md).

![Rounded support](stand/S06/Stand-S06.png)

## Get the current stand

Download the repository ZIP and extract it locally. From the repository root run `python fingerspelling/stand/S06/unpack.py` with Python 3. The script joins three parts, verifies the archive and writes the models, grip pattern, checks and offline HTML viewer to a new folder called `extracted` under S06. Open Stand-S06.html locally. The archive can also be opened starting with .001 in 7-Zip.

## Earlier work

- [Stand revisions](stand/) contains S01 through S05 ZIPs, design scripts, checks and preview images. Use a separate directory for each revision. S04 excludes the raw B1.npz input required for regeneration. The development scripts are historical working files and may require original CAD inputs.
- [Research](research/) contains engineering handoffs and simulation logs. START-HERE.md describes R02. The R01–R06 simulation archives, standalone research visuals and original third-party inputs are absent. References to their files in the notebooks describe the original experiments.
- Simulation results are unvalidated design comparisons. No physical recognition rate was measured. The handoffs describe earlier assignments and do not authorize hardware operation.
