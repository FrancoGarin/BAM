# Changelog

## [1.2.0] — NoData and raster validity update (2026-12-10)

- REJECT (default), MASK and LEGACY policies were added. Reading of effective band masks and detection of nonfinite values were implemented before analysis.
- Independent `INDEP_ZERO_IS_VALID` and `DEP_ZERO_IS_VALID` Boolean switches (False by default) and optional advanced custom validity filenames were added. Explicit NoData=0 warnings, original mask counts and restored-zero counts were retained. Custom masks only exclude additional cells and must match their own source grid exactly and contain only valid 0/1 values; explicit masks and nonfinite checks remain protected. LEGACY warns and ignores these settings.
- Reporting of common coverage, invalidity reasons and actual exclusions was introduced. The project CSV was extended, and checks rejecting incompatible older headers were added.
- In incomplete MASK, calculations were restricted to standard overlap metrics (spatial metrics are N/A). Unknown cells were excluded from hole filling and interpolation donors, and exports of the common valid domain and mask-aware rasters were introduced.
- For complete inputs, the historical metric calculation path was retained. Internal validity masks were introduced for REJECT/MASK exports instead of inheriting source NoData sentinels. LEGACY retains historical raw-value processing and exports with warnings.
- Illustrated documentation and synthetic tests were added. The resource-estimate heuristic was increased from 256 to 272 bytes per cell before input copies and overhead.

### Scientific validation

All three Setup cells were executed, and the original study analysis was completed using REJECT with both zero-validity switches enabled. Agreement with the results obtained using BAM v1.0.0 and v1.1.0 was confirmed. The illustrated documentation was reviewed, and v1.2.0 was approved for release on December 10, 2026. Seventeen synthetic tests also passed during development. See [validation notes](docs/validation.md) for test scope and remaining limitations.

### Compatibility

Choose a fresh project CSV; equal dimensions and real-valued input are required in all policies, and safe modes require nonnegative thresholds. The version designation is descriptive and does not assert strict Semantic Versioning compatibility.

## [1.1.0] — Security, performance and reproducibility update

### Added and changed

- A requirement for Python 3.11.14 or later 3.11.x and checks for seven exact package versions were introduced. Optional synchronization defaults to disabled, uses binary packages and timeouts, and requires a kernel restart after installation attempts.
- Local raster metadata/resource preflight was added with explicit overrides and no automatic resizing.
- Validation of local raster filenames, output components and selected configuration values was introduced. Default protection against accidental overwrites of individual output files was added; project CSV appending was preserved with string formula protection.
- Repeated pairwise maximum-distance searches were replaced with Euclidean distance transforms; equally close plotted endpoints may differ.
- Manual measurement validation was improved.

### Scientific and compatibility notes

Reproduction of v1.0.0 results was confirmed using the original paper dataset. This does not constitute independent validation on all datasets. Stricter runtime, filenames and resource/output checks may reject earlier workflows. NoData/masks and complete dependency locking remain limitations of v1.1.0. The source notebook was labeled v1.0.2 and dated November 18, 2026; the version was published as v1.1.0, with executable code unchanged.

## [1.0.1] — Scientific accuracy and reliability update

### Added

- Configurable raster alignment checks were introduced, enabled by default (`BYPASS_NONE`).
- Explicit rejection of rasters without positive feature cells after preprocessing was introduced.

### Fixed

- Edge-connected background and non-hole label 0 were excluded from hole filling.
- Dependent raster mean and median interpolation were corrected to use dependent raster neighbors.
- Support for the documented `nearest_neighbor` interpolation name was added.
- Fractional values were preserved during nonconstant interpolation and GeoTIFF export through data-type promotion.
- False-positive and false-negative boundary distance transformations were corrected.
- Zero denominators in standard and function-transformed metrics were handled using NaN, and undefined percentages were displayed as N/A.
- Zero-distance Gaussian amplification and decay cases were handled explicitly.
- Dependency checks, import-to-package mapping, error reporting and installation via the active Python interpreter were improved.

### Scientific and compatibility notes

Corrected calculations may change numerical results relative to v1.0.0. Default alignment checks and empty-feature checks may reject inputs accepted by the earlier release. NoData handling and output overwrite protection remain limitations of v1.0.1. The notebook records an update date of November 18, 2026; this is distinct from the public release date.

## [1.0.0] — Original implementation

- The initial historical repository release of Best-fit Assessment for Models (BAM) was published.
- A Jupyter Notebook workflow for solution-to-model, model-to-model and solution-to-solution comparisons was provided.
- Raster thresholding, optional hole filling, and standard and function-transformed statistical metrics were provided.
- Manual and skeleton-based length measurements, raster and figure exports, and CSV output were provided.
- Repository documentation, dependency specifications and citation metadata were added for archiving. The original notebook code was preserved.

See the README for historical release limitations. The original notebook records an update date of November 5, 2025; the GitHub and Zenodo publication dates are separate.
