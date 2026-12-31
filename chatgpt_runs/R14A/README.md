# Archive layout

Dr. Jonathan P. King created the baseline CMU DexKit hand. The subsequent routing proposals, simulations and analyses are AI-assisted student research.

* Start with [the changelog](../CHANGELOG.md). R01–R06 preserve reported history only. R07 through R14 contain the available files, including original failures. The publication dates differ from the research dates.
* The initial inventory contained 11,779 local file entries, including symlinks. 3,841 are preserved, totaling 679,121,886 source bytes. [The index](../LARGE_FILES_INDEX.md) accounts for all 7,938 exclusions. ZIPs with any unmatched member were retained. The R09 grid within the duplicate study ZIP matched the oversized original on disk.
* The numbered folders contain stage records and file inventories. R08 remains under R07. R08A, R10A and R11A point to the original guide, paper and overview locations. Root-level research records are unchanged. The archive instructions in AGENTS.md are new.
* R07/upstream is a file snapshot of the donor checkout at 7e25bc2c1e2ad4872dc6678063e0ab20b92e87af. Git reserves the folder name .git. Its files are stored as inert reference data under R07/upstream/_git_metadata/. The combined pack has SHA-256 `0fe9f6914e047a0fe426c0a4b6012fd692bf7413ebdcf32b9f7a633cabe39193`. To verify it without activating the nested checkout, run the following from chatgpt_runs.

```sh
cat R07/upstream/_git_metadata/objects/pack/pack-2fb2ea2c4364142f8b0e2d5120241fb15c8a1a43.pack.part0[123] | shasum -a 256
```

* Simulation inputs and archived executables are research records. Their presence does not establish safe motor limits. Hardware observations describe earlier tests. No new experiments were performed as part of this upload.
