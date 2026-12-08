# Best-fit Assessment for Models (BAM)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24976238.svg)](https://doi.org/10.5281/zenodo.24976238)

**Version 1.0.0 — original implementation (historical release).**

BAM is an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. It compares independent and dependent raster datasets and produces standard and function-transformed statistical metrics, plots, rasters and a CSV summary of runs. The notebook supports solution-to-model (S2M), model-to-model (M2M) and solution-to-solution (S2S) comparisons.

## Get started

Download the desired release from the repository's **Releases** page, extract it, and open `BAM.ipynb` in JupyterLab or Jupyter Notebook.

The original notebook recommends Python 3.10 or newer; its saved kernel metadata reports Python 3.12.8. This is not proof of a tested compatibility range. The exact historical package versions were not supplied. The environment files below are starting specifications, not a validated or locked historical environment. If you have the original working environment, prefer it for reproducing original results.

### Installation (Conda recommended)

From a terminal in the extracted repository directory, with Conda installed:

```bash
conda env create -f environment.yml
conda activate bam-v1-0-0
jupyter lab
```

Alternatively, in a dedicated Python environment with Tk installed, use `python -m pip install -r requirements.txt` and launch `jupyter lab`. Tkinter is a Python/system component, not a pip package. Do not install into a shared or important research environment.

### Run the notebook

1. Read the associated paper and the notebook's raster preparation instructions.
2. Select the appropriate Python kernel. Run Setup Steps 1 and 2 to inspect the environment. If dependencies are missing, install them explicitly in the dedicated environment rather than running the original automatic installation cell (Setup Step 3). That cell can confuse import names with distribution names. Restart the kernel after installing packages and rerun the checks.
3. Prepare two local TIFF/GeoTIFF rasters with matching dimensions, resolution, spatial alignment and, for geographic data, CRS and affine transform. Use 0 for absence and appropriate positive feature values as described in the notebook. Resolve NoData/masks and non-finite values explicitly before comparison; this version does not explicitly handle them.
4. In the main Tool cell, set `INPUT_PATH`, `INDEPENDENT_RASTER_NAME`, `DEPENDENT_RASTER_NAME`, `PROJECT_DIR`, `TYPE_SUBDIR` and a fresh `RUN_ID`. Set your comparison, raster and analysis options. Use an output directory separate from input data and previous runs.
5. Run the Tool cell. Manual PLR measurements require a desktop GUI with Tk; disable `MANUAL_PLR` if you do not need them (Tk is still imported by this release). Review all numerical results and exported files.

No input datasets or validated example results are bundled. Do not commit your research data or generated outputs.

## Historical release limitations

This repository snapshot preserves the original notebook without modifying its code. It is provided for historical reproducibility, not as a claim of numerical validation or secure shared-server deployment. Known or potential limitations identified by static review include incomplete spatial alignment and NoData validation, possible undefined statistical and Gaussian calculations, interpolation and distance-transform issues, loss of fractional values when saving some rasters, and possible overwriting of previous run outputs. The setup cell may install incorrect package names if dependencies are missing. Function-transformed metric behavior should be checked against the published methodology. Use isolated local environments and separate output folders; prefer a later validated release for new analyses when available.

## Authors and contributors

- Developed by Franco Garin (University of South Florida).
- Supervised by Sylvain J. Charbonnier (University of South Florida).
- Contributors: Charles B. Connor (University of South Florida), Einat Lev and Samuel Krasnoff (Lamont-Doherty Earth Observatory, Columbia University), and Abani Patra (Tufts University).

BAM is also available through the [Volcanology Infrastructure for Computational Tools and Resources (VICTOR)](https://victor.ldeo.columbia.edu/).

## Citation

Please cite the exact BAM software release used, as described in `CITATION.cff`, and the associated paper:

Garin, F., Charbonnier, S. J., Connor, C. B., Lev, E., Krasnoff, S., & Patra, A. (2026). Best-fit Assessment for Models (BAM): an open-source Python-based statistical tool for assessing the performance of numerical models in volcanology. *Bulletin of Volcanology*, 88, 79. https://doi.org/10.1007/s00445-026-01983-9

## License and support

GNU General Public License version 3 (GPLv3); see `LICENSE`. Report ordinary software bugs through the canonical repository's issue tracker. For security issues, see `SECURITY.md`.
