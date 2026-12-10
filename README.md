# Best-fit Assessment for Models (BAM)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24976238.svg)](https://doi.org/10.5281/zenodo.24976238)

**Version 1.2.0 — NoData and raster validity update (December 10, 2026).**

BAM is an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. It compares independent and dependent raster datasets and produces standard and function-transformed statistical metrics, plots, rasters and a CSV summary of runs. The notebook supports solution-to-model (S2M), model-to-model (M2M) and solution-to-solution (S2S) comparisons.

## Get started

Download the desired release from the canonical repository’s Releases page and open `BAM.ipynb` in JupyterLab or Jupyter Notebook. This release requires Python 3.11.14 or a later 3.11.x release. Python 3.10 and 3.12+ are rejected by Setup Step 1. The saved notebook language metadata reports Python 3.12.8 from the source file; this is not a supported runtime. Select the correct kernel.

### Installation (dedicated Conda environment)

From a terminal in the extracted repository directory:

```bash
conda env create -f environment.yml
conda activate bam-v1-2-0
python -m pip check
jupyter lab
```

Alternatively, use a dedicated compatible Python environment with Tk installed, then `python -m pip install --only-binary=:all: -r requirements.txt`. The seven direct package pins below are taken from the notebook; Pillow, JupyterLab, ipykernel and transitive/native dependencies are not fully locked. The setup checks and original study analysis were completed successfully for this release. A separate clean installation from these environment files has not been independently verified. Do not use a shared research environment for package synchronization.

| Library | Notebook pin |
|---|---|
| numpy | 2.4.6 |
| matplotlib | 3.11.2 |
| rasterio | 1.4.4 |
| scikit-image | 0.26.0 |
| scipy | 1.17.1 |
| pyproj | 3.7.2 |
| affine | 3.0.1 |

### Run the notebook

1. Read the paper and raster preparation instructions. Run Setup Steps 1, 2 and 3 in order before the Tool cell. Step 3 checks readiness; it does not install anything by default. To explicitly authorize synchronization, set `SYNC_LIBRARY_VERSIONS = True` in Step 3, then restart the kernel after any installation attempt, reset the flag to False and rerun the setup checks. Resolve any dependency conflicts before analysis. Do not skip the checks.
2. Prepare two trusted local TIFF/GeoTIFF rasters with matching dimensions, resolution, alignment and appropriate CRS/affine transform. Choose `NODATA_POLICY` (`REJECT` by default); review [the illustrated NoData guide](docs/nodata-guide.md). Use zero for absence and positive feature values. Keep `RASTER_ALIGNMENT_MODE = 'BYPASS_NONE'`.
3. Set `INPUT_PATH`, `INDEPENDENT_RASTER_NAME`, `DEPENDENT_RASTER_NAME`, `PROJECT_DIR`, `TYPE_SUBDIR` and a fresh `RUN_ID` in the Tool cell. Filename and subfolder components must be 1–120 ASCII letters, digits, underscores, dashes or dots, start with an alphanumeric character and contain no consecutive dots or path separators. Input and project directory paths are separate settings.
4. Keep `AUTO_RASTER_RESOURCE_LIMITS = True`, `ALLOW_RESOURCE_LIMIT_OVERRIDE = False` and `ALLOW_OVERWRITE_EXISTING_OUTPUTS = False` unless the consequences have been assessed. Resource checks use local kernel-machine RAM and raster metadata; input data are not resampled. Output plots/rasters are protected from existing-file overwrites by default, but the project CSV intentionally appends across runs. Use separate project/output directories and unique run IDs. Choose a fresh project CSV filename for the v1.2.0 schema.
5. Run the Tool cell. Manual PLR requires a GUI with Tk; disable `MANUAL_PLR` if not needed (Tk is still imported). Review outputs and numerical results. No input data are bundled. Keep research data and generated outputs out of Git.

## New in v1.2.0: NoData and invalid raster values

![Feature, background and unknown](docs/images/01-presence-absence-nodata.svg)

The new Tool-cell setting `NODATA_POLICY = 'REJECT'` is recommended. `MASK` computes overlap on the common valid area; when inputs have missing cells, it withholds all spatial length, skeleton, distance and function-transformed metrics. `LEGACY` retains the raw-value behavior and warns. All policies report validity; safe modes prevent missing data from being treated as valid in exports. The per-raster Boolean switches `INDEP_ZERO_IS_VALID` and `DEP_ZERO_IS_VALID` default to `False` (respect the effective input mask). If zeros declared NoData are known background, set the corresponding switch to `True`. Optional advanced settings `INDEP_VALIDITY_MASK_NAME` and `DEP_VALIDITY_MASK_NAME` accept aligned 0/1 TIFFs; blank filenames disable custom masks. A custom mask only excludes additional cells; it cannot restore invalid cells. For mixed valid and unknown zeros in a pure NoData=0 mask, explicitly enable the corresponding switch and supply an accurate mask that excludes all unknown cells. Nonfinite checks, nonzero NoData sentinels and effective explicit masks remain protected. These options do not correct geographic alignment. LEGACY ignores the switches and custom masks with a warning if supplied. The validity report records original mask counts, restored zeros, effective switches, applied custom mask filenames and alignment policy. The detailed [illustrated NoData guide](docs/nodata-guide.md) explains all six changes with raster illustrations, including the coverage and Jaccard examples.

## Previous changes in v1.1.0

- Explicit opt-in package synchronization, exact direct dependency pins, an installation timeout and restart/readiness checks were introduced.
- Local raster resource preflight was added with conservative RAM and pixel thresholds and explicit overrides; no resizing or telemetry was implemented by BAM.
- Input and output filename/path validation, default overwrite checks, safer CSV appending and formula-string escaping were introduced.
- Maximum-distance calculations were accelerated using Euclidean distance transforms instead of repeated pairwise loops; equally close endpoints in plots may differ.
- Manual measurement input validation and finite threshold/plot resolution checks were added.

## Scientific validation and compatibility

All three Setup cells were executed, and the original study analysis was completed using REJECT with both zero-validity switches enabled. Agreement with the results obtained using BAM v1.0.0 and v1.1.0 was confirmed. The illustrated documentation was reviewed, and v1.2.0 was approved for release on December 10, 2026. Agreement between v1.1.0 and v1.0.0 was also confirmed previously using the original study dataset. Seventeen synthetic tests covering the validity policies, custom masks, exports, CSV reporting and complete-input compatibility were passed during development. These checks support the published study workflow; they do not establish equivalence for every possible dataset or independently verify every interactive option. See [validation notes](docs/validation.md) for the scope and test environments.

The previous release introduced stricter Python, dependency, filename, resource and output requirements. This release adds equal-dimension and real-numeric-band requirements even in LEGACY, nonnegative thresholds for REJECT/MASK, and a new CSV schema. Some previously accepted workflows may require adjustments. The version designation is descriptive and does not assert strict Semantic Versioning compatibility. See [CHANGELOG.md](CHANGELOG.md). The [v1.0.0 release](https://github.com/FrancoGarin/BAM/releases/tag/v1.0.0) and [original Zenodo archive](https://doi.org/10.5281/zenodo.24976239) remain available, as does [v1.0.1](https://github.com/FrancoGarin/BAM/releases/tag/v1.0.1).

## Known limitations

Incomplete MASK does not compute spatial metrics; LEGACY can yield misleading results and retain historical export behavior. Unmarked or incorrectly marked NoData cannot be inferred. Do not set a zero switch to True if some metadata-masked zeros are unknown unless an accurate custom mask excludes every such unknown cell; otherwise correct the inputs or keep the switch False. Alignment checks do not require a non-missing CRS. The resource estimate is heuristic, not a crash guarantee; large plots and interpolation may still be expensive. Setup checks can be bypassed if the Tool cell is executed directly. The output guards are not a filesystem sandbox: directory creation happens before all destination checks and symlink/race conditions remain possible. CSV output intentionally appends and failures can leave partial results. The seven exact pins are not a complete environment lock or a guarantee of vulnerability-free packages. BAM is intended for trusted local research, not untrusted inputs or multi-user services. The optional pip step uses the configured package indexes and may access the network. Local paths, filenames and interpreter details can appear in notebook output or errors; clear outputs and review before sharing.

## Authors and contributors

- Developed by Franco Garin (University of South Florida).
- Supervised by Sylvain J. Charbonnier (University of South Florida).
- Contributors: Charles B. Connor (University of South Florida), Einat Lev and Samuel Krasnoff (Lamont-Doherty Earth Observatory, Columbia University), and Abani Patra (Tufts University).

The institutional affiliations listed correspond to those associated with the original research and development of BAM and do not necessarily reflect the authors' current institutional affiliations.

BAM is also available through the [Volcanology Infrastructure for Computational Tools and Resources (VICTOR)](https://victor.ldeo.columbia.edu/).

## Citation

Please cite the exact BAM software release used, as described in `CITATION.cff`, using its version-specific DOI from [Zenodo](https://doi.org/10.5281/zenodo.24976238), and the associated paper:

Garin, F., Charbonnier, S. J., Connor, C. B., Lev, E., Krasnoff, S., & Patra, A. (2026). Best-fit Assessment for Models (BAM): an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. *Bulletin of Volcanology*, 88, 79. https://doi.org/10.1007/s00445-026-01983-9

## License and support

GNU General Public License version 3 (GPLv3); see `LICENSE`. Report ordinary software bugs through the canonical repository's issue tracker. For security issues, see `SECURITY.md`.
