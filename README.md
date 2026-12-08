# Best-fit Assessment for Models (BAM)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24976238.svg)](https://doi.org/10.5281/zenodo.24976238)

**Version 1.0.1 — scientific accuracy and reliability update.**

BAM is an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. It compares independent and dependent raster datasets and produces standard and function-transformed statistical metrics, plots, rasters and a CSV summary of runs. The notebook supports solution-to-model (S2M), model-to-model (M2M) and solution-to-solution (S2S) comparisons.

## Get started

Download the desired release from the repository's **Releases** page, extract it, and open `BAM.ipynb` in JupyterLab or Jupyter Notebook.

The notebook recommends Python 3.10 or newer and states that BAM has been checked with Python 3.10 and 3.11. Its saved kernel metadata reports Python 3.12.8; this does not establish compatibility with that version. The exact dependency versions used for v1.0.1 were not supplied. The environment files below are proposed starting specifications, not a validated or locked environment. Use a dedicated environment and record the versions actually used in your analysis.

### Installation (Conda recommended)

From a terminal in the extracted repository directory, with Conda installed:

```bash
conda env create -f environment.yml
conda activate bam-v1-0-1
jupyter lab
```

Alternatively, in a dedicated Python environment with Tk installed, use `python -m pip install -r requirements.txt` and launch `jupyter lab`. Tkinter is a Python/system component, not a pip package. Do not install into a shared or important research environment.

### Run the notebook

1. Read the associated paper and the notebook's raster preparation instructions.
2. Select the appropriate Python kernel. Run Setup Steps 1 and 2 to inspect the environment. If dependencies are missing, install them explicitly in the dedicated environment or intentionally run Setup Step 3, which now uses the current kernel’s Python interpreter and improved import-to-package mappings. Step 3 installs missing packages without version pins. Restart the kernel after installing packages and rerun the checks; resolve any remaining import errors before analysis.
3. Prepare two local TIFF/GeoTIFF rasters with matching dimensions, resolution, spatial alignment and, for geographic data, CRS and affine transform. Use 0 for absence and appropriate positive feature values as described in the notebook. Resolve NoData/masks and non-finite values explicitly before comparison; this version does not explicitly handle them.
4. In the main Tool cell, set `INPUT_PATH`, `INDEPENDENT_RASTER_NAME`, `DEPENDENT_RASTER_NAME`, `PROJECT_DIR`, `TYPE_SUBDIR` and a fresh `RUN_ID`. Set your comparison, raster and analysis options. Keep `RASTER_ALIGNMENT_MODE = 'BYPASS_NONE'` (the default): this checks dimensions and, in GeoTIFF mode, CRS and affine transforms. Bypass modes do not align or resize rasters. Use an output directory separate from input data and previous runs.
5. Run the Tool cell. Manual PLR measurements require a desktop GUI with Tk; disable `MANUAL_PLR` if you do not need them (Tk is still imported by this release). Review all numerical results and exported files.

No input datasets or validated example results are bundled. Do not commit your research data or generated outputs.

## Changes in v1.0.1

- Improved dependency checking and installation, including corrected import-to-package mappings and use of the active Python interpreter.
- Corrected hole-filling to exclude edge-connected background and to use the dependent raster for dependent mean/median interpolation; accepts the documented `nearest_neighbor` option.
- Added raster alignment checks and rejection of empty positive-feature rasters.
- Improved handling of undefined percentages and zero-distance Gaussian transformations.
- Corrected boundary-based FP/FN distance transformations.
- Preserved fractional values in interpolated and exported rasters by promoting data types.

See [CHANGELOG.md](CHANGELOG.md) for the version history. Results may differ from v1.0.0 because of the corrected calculations. The [v1.0.0 release](https://github.com/FrancoGarin/BAM/releases/tag/v1.0.0) and its [version-specific Zenodo archive](https://doi.org/10.5281/zenodo.24976239) remain available for historical reproducibility.

## Known limitations

This snapshot preserves the supplied v1.0.1 notebook code. The changes have been reviewed statically; the supplied snapshot has not been independently validated against study rasters or regression tests as part of release preparation. NoData and raster validity masks are not explicitly handled. Alignment bypasses can permit invalid comparisons; strict GeoTIFF checks do not independently require a non-missing CRS. Output files can overwrite earlier results, so use a fresh run ID and a separate output directory. Dependencies are not pinned, and manual measurements require a desktop GUI. Function-transformed metric behavior should be checked against the published methodology where original raster magnitudes are relevant. BAM is intended for trusted local use, not deployment as an untrusted multi-user service.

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
