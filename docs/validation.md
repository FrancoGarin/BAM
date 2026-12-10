# Scientific validation: BAM v1.2.0

**Release date: December 10, 2026.**

The NoData policies were added to the v1.1.0 baseline. Validation comprised local execution of the original published study workflow and separate synthetic and diagnostic checks performed during development.

## Validation of the original study

All three Setup cells were executed, and the original study analysis was completed using REJECT with both zero-validity switches enabled. Agreement with the results obtained using BAM v1.0.0 and v1.1.0 was confirmed. The illustrated documentation was reviewed, and v1.2.0 was approved for release on December 10, 2026. The prepublication checklist, including local execution and comparison of results, was completed. Validation was performed using the original study dataset; independent reproduction of the full paper workflow has not been performed. No study data or private results are bundled.

## Additional development checks

- Notebook format validation (nbformat 4) was completed: 17 cells were identified, and all four executable cells compiled successfully. Setup code was preserved. All outputs and execution counts were cleared, and generic Python 3 kernel identification was retained.
- Seventeen test methods in `tests/test_nodata.py` passed during development of the released implementation. The actual Tool cell or its helper definitions were exercised, rather than a duplicate implementation. Six interpolation methods were separately exercised in subtests. The tests checked sentinel NoData, NaN, positive and negative infinity, overlap of invalidity reasons across inputs, rejection before output, no common valid cells, masked overlap and undefined denominator, S2M/M2M/S2S behavior, internal GeoTIFF mask readback and CRS, preservation of valid zero values, LEGACY ignoring a declared mask, matching clean-input policy metrics, and refusal of an older CSV header.
- Revision checks confirmed that explicit zero restoration preserved nonfinite and nonzero sentinel invalidity, internal and external explicit masks remained unchanged, and custom mask validation rejected missing/nonbinary cells and mismatched dimensions. End-to-end REJECT/MASK and custom-mask runs confirmed the scope, overlap metrics and CSV counts. Additional tests verified that custom masks only restrict validity (both with and without the zero switch), that explicit masks are preserved when combined with custom masks, that REJECT stops before output when a custom mask excludes cells, that switches are independent and strictly Boolean, and that LEGACY ignores nondefault switches and does not open custom masks.
- Two-raster diagnostic (inputs not included in this package): all zero values were confirmed to represent valid background. Both rasters used a pure zero-valued NoData declaration. Both zero switches set to True restored complete validity without modifying source files (SHA-256 hashes checked). The default strict alignment check continued to reject a subpixel origin difference. In a separate diagnostic run only, BYPASS_GEO, zero thresholds, no hole filling and no manual measurements were used to compare REJECT/MASK with LEGACY. Ten metric fields matched exactly. This diagnostic alone does not validate the geographic alignment or reproduce the paper's complete analysis; the separate validation of the original study is described above.
- Separate baseline check (earlier development iteration): the original v1.1.0 Tool cell and the new REJECT Tool cell were executed on matching synthetic 8×8 rasters with partially overlapping 4×4 features, with no hole filling or manual measurements. JSC, PREC, SENS, DSC, PLR, saPLR, ft_JSC, ft_PREC, ft_SENS and ft_DSC were compared (including N/A values where appropriate) for each of S2M, M2M and S2S. All ten fields matched in each mode. This is one fixture per mode; not a proof for all possible inputs.
- All ten prior illustrated SVGs were preserved byte-for-byte, a custom-mask diagram was added, and local links were checked.

## Test environment and scope

Tests used Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, Rasterio 1.5.0, Matplotlib 3.10.8, scikit-image 0.26.0, Pyproj 3.7.2 and Affine 2.4.0. These were the libraries available in the separate test environment, **not** the notebook's required Python 3.11.x and exact pinned libraries. The tests ran the Tool cell directly with manual PLR disabled, an Agg plotting backend, plot file saving disabled and automatic resource checks disabled for the small fixtures. The setup cells, real GUI interaction, live package installation, resource-check behavior and exact pinned environment were not exercised in these independent synthetic tests. Non-interactive plot warnings are expected. Two study rasters were used for the separate diagnostic only, as described above. All Setup cells were subsequently executed, and the original paper analysis was repeated locally. A separate clean installation from the supplied environment files, independent reproduction of the complete paper workflow, and individual verification of all interactive options are not claimed.

## Reproduce the tests

After creating a compatible dedicated environment and selecting the correct Python interpreter, from the repository root run:

```bash
python -m unittest discover -s tests -v
```

No extra test package is required. Tk must be installed because the existing Tool cell imports its backend. Tests use temporary directories and synthetic inputs and do not use the network.

## Reusing BAM for other studies

1. Run all three setup checks in a dedicated compatible environment; run the synthetic tests if changing dependencies or code.
2. Investigate validity metadata if REJECT refuses an input; set a zero switch to True only for confirmed background or with an accurate aligned custom mask excluding all genuinely missing cells. Do not switch to LEGACY or bypass geographic alignment merely to obtain agreement without documenting why.
3. For incomplete MASK analyses, confirm the overlap-only interpretation suits the scientific question and verify mask readback in GIS software.
4. Use a fresh project CSV for v1.2.0 and record the exact software version and settings used. Preserve prior releases and DOIs for reproducibility. The v1.2.0 designation is descriptive; the changed CSV schema and stricter default validation may break earlier workflows.

## Limits

The incomplete MASK mode intentionally withholds length, skeleton, distance and function-transformed metrics. Additional scientific design and validation are needed before supporting these on incomplete spatial domains. LEGACY is a calculation compatibility path, not byte-for-byte reproduction of the old repository or CSV format. Unmarked NoData cannot be detected automatically. This is not a complete security audit or a guarantee against resource exhaustion or partial outputs.
