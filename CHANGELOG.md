# Changelog

## [1.1.0] — Security, performance and reproducibility update

### Added and changed

- Require Python 3.11.14 or later 3.11.x and check seven exact package versions. Optional synchronization defaults to disabled, uses binary packages and timeouts, and requires a kernel restart after installation attempts.
- Added local raster metadata/resource preflight with explicit overrides and no automatic resizing.
- Validate local raster filenames, output components and selected configuration values. Protect individual output files against accidental overwrites by default; preserve project CSV appending with string formula protection.
- Replace repeated pairwise maximum-distance searches with Euclidean distance transforms; equally close plotted endpoints may differ.
- Improve manual measurement validation.

### Scientific and compatibility notes

The developer reports reproduction of v1.0.0 results on the original paper dataset. This is not independent validation on all datasets. Stricter runtime, filenames and resource/output checks may reject earlier workflows. NoData/masks and complete dependency locking remain limitations. The source notebook was labeled v1.0.2 and dated November 18, 2026; publication uses v1.1.0, with executable code unchanged.

## [1.0.1] — Scientific accuracy and reliability update

### Added

- Configurable raster alignment checks, enabled by default (`BYPASS_NONE`).
- Explicit rejection of rasters without positive feature cells after preprocessing.

### Fixed

- Excluded edge-connected background and non-hole label 0 from hole-filling.
- Corrected dependent raster mean and median interpolation to use dependent raster neighbors.
- Accepted the documented `nearest_neighbor` interpolation name.
- Preserved fractional values during nonconstant interpolation and GeoTIFF export through data-type promotion.
- Corrected false-positive and false-negative boundary distance transformations.
- Handled zero denominators in standard and function-transformed metrics using NaN and displayed undefined percentages as N/A.
- Handled zero-distance Gaussian amplification and decay cases.
- Improved dependency checks, import-to-package mapping, error reporting and installation via the active Python interpreter.

### Scientific and compatibility notes

Corrected calculations may change numerical results relative to v1.0.0. Default alignment checks and empty-feature checks may reject inputs accepted by the earlier release. NoData handling and output overwrite protection remain limitations. The notebook records an update date of November 18, 2026; this is distinct from the public release date.

## [1.0.0] — Original implementation

- Initial historical repository release of Best-fit Assessment for Models (BAM).
- Jupyter Notebook workflow for solution-to-model, model-to-model and solution-to-solution comparisons.
- Raster thresholding and optional hole-filling; standard and function-transformed statistical metrics.
- Manual and skeleton-based length measurements; raster, figure and CSV output.
- Repository documentation, dependency specifications and citation metadata added for archiving. Original notebook code is unchanged.

See the README for historical release limitations. The original notebook records an update date of November 5, 2025; the GitHub and Zenodo publication dates are separate.
