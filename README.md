# Best-fit Assessment for Models (BAM)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24976238.svg)](https://doi.org/10.5281/zenodo.24976238)

**Version 1.1.0 — security, performance and reproducibility update.**

BAM is an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. It compares independent and dependent raster datasets and produces standard and function-transformed statistical metrics, plots, rasters and a CSV summary of runs. The notebook supports solution-to-model (S2M), model-to-model (M2M) and solution-to-solution (S2S) comparisons.

## Get started

Download the desired release from the canonical repository’s Releases page and open `BAM.ipynb` in JupyterLab or Jupyter Notebook. This release requires Python 3.11.14 or a later 3.11.x release. Python 3.10 and 3.12+ are rejected by Setup Step 1. The saved notebook language metadata reports Python 3.12.8 from the source file; this is not a supported runtime. Select the correct kernel.

### Installation (dedicated Conda environment)

From a terminal in the extracted repository directory:

```bash
conda env create -f environment.yml
conda activate bam-v1-1-0
python -m pip check
jupyter lab
```

Alternatively, use a dedicated compatible Python environment with Tk installed, then `python -m pip install --only-binary=:all: -r requirements.txt`. The seven direct package pins below are taken from the notebook; Pillow, JupyterLab, ipykernel and transitive/native dependencies are not fully locked. Availability and installation of the entire environment have not been independently tested. Do not use a shared research environment for package synchronization.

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

1. Read the paper and raster preparation instructions. Run Setup Steps 1, 2 and 3 in order before the Tool cell. Step 3 checks readiness; it does not install anything by default. If you deliberately authorize synchronization, set `SYNC_LIBRARY_VERSIONS = True` in Step 3, then restart the kernel after any installation attempt, reset the flag to False and rerun the setup checks. Resolve any dependency conflicts before analysis. Do not skip the checks.
2. Prepare two trusted local TIFF/GeoTIFF rasters with matching dimensions, resolution, alignment and appropriate CRS/affine transform. Resolve NoData, invalid masks and nonfinite data yourself. Use zero for absence and positive feature values. Keep `RASTER_ALIGNMENT_MODE = 'BYPASS_NONE'`.
3. Set `INPUT_PATH`, `INDEPENDENT_RASTER_NAME`, `DEPENDENT_RASTER_NAME`, `PROJECT_DIR`, `TYPE_SUBDIR` and a fresh `RUN_ID` in the Tool cell. Filename and subfolder components must be 1–120 ASCII letters, digits, underscores, dashes or dots, start with an alphanumeric character and contain no consecutive dots or path separators. Input and project directory paths are separate settings.
4. Keep `AUTO_RASTER_RESOURCE_LIMITS = True`, `ALLOW_RESOURCE_LIMIT_OVERRIDE = False` and `ALLOW_OVERWRITE_EXISTING_OUTPUTS = False` unless you have assessed the consequences. Resource checks use local kernel-machine RAM and raster metadata; they do not resample your data. Output plots/rasters are protected from existing-file overwrites by default, but the project CSV intentionally appends across runs. Use separate project/output directories and unique run IDs.
5. Run the Tool cell. Manual PLR requires a GUI with Tk; disable `MANUAL_PLR` if not needed (Tk is still imported). Review outputs and numerical results. No input data are bundled. Keep research data and generated outputs out of Git.

## Changes in v1.1.0

- Explicit opt-in package synchronization, exact direct dependency pins, installation timeout and restart/readiness checks.
- Local raster resource preflight with conservative RAM and pixel thresholds and explicit overrides; no resizing or telemetry implemented by BAM.
- Input and output filename/path validation, default overwrite checks, safer CSV appending and formula-string escaping.
- Faster maximum-distance calculations using Euclidean distance transforms instead of repeated pairwise loops; equally close endpoints in plots may differ.
- Manual measurement input validation and finite threshold/plot resolution checks.

## Scientific validation and compatibility

The developer reports testing this version on the original study dataset and reproducing the results obtained with BAM v1.0.0 for the associated publication. This is author-performed validation for that dataset, not a claim of universal equivalence. Release preparation preserved the executable Python syntax tree and default parameters; only version labels and kernel identification metadata changed. The complete workflow was not independently run on the original study data during release preparation.

This release introduces stricter Python, dependency, filename, resource and output requirements. Some previously accepted workflows may require adjustments. The version designation is descriptive and does not assert strict Semantic Versioning compatibility. See [CHANGELOG.md](CHANGELOG.md). The [v1.0.0 release](https://github.com/FrancoGarin/BAM/releases/tag/v1.0.0) and [original Zenodo archive](https://doi.org/10.5281/zenodo.24976239) remain available, as does [v1.0.1](https://github.com/FrancoGarin/BAM/releases/tag/v1.0.1).

## Known limitations

NoData and validity masks are not explicitly handled; alignment checks do not require a non-missing CRS. The resource estimate is heuristic, not a crash guarantee; large plots and interpolation may still be expensive. Setup checks can be bypassed if the Tool cell is executed directly. The output guards are not a filesystem sandbox: directory creation happens before all destination checks and symlink/race conditions remain possible. CSV output intentionally appends and failures can leave partial results. The seven exact pins are not a complete environment lock or a guarantee of vulnerability-free packages. BAM is intended for trusted local research, not untrusted inputs or multi-user services. The optional pip step uses the configured package indexes and may access the network. Local paths, filenames and interpreter details can appear in notebook output or errors; clear outputs and review before sharing.

## Authors and contributors

- Developed by Franco Garin (University of South Florida).
- Supervised by Sylvain J. Charbonnier (University of South Florida).
- Contributors: Charles B. Connor (University of South Florida), Einat Lev and Samuel Krasnoff (Lamont-Doherty Earth Observatory, Columbia University), and Abani Patra (Tufts University).

BAM is also available through the [Volcanology Infrastructure for Computational Tools and Resources (VICTOR)](https://victor.ldeo.columbia.edu/).

## Citation

Please cite the exact BAM software release used, as described in `CITATION.cff`, using its version-specific DOI from [Zenodo](https://doi.org/10.5281/zenodo.24976238), and the associated paper:

Garin, F., Charbonnier, S. J., Connor, C. B., Lev, E., Krasnoff, S., & Patra, A. (2026). Best-fit Assessment for Models (BAM): an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. *Bulletin of Volcanology*, 88, 79. https://doi.org/10.1007/s00445-026-01983-9

## License and support

GNU General Public License version 3 (GPLv3); see `LICENSE`. Report ordinary software bugs through the canonical repository's issue tracker. For security issues, see `SECURITY.md`.
