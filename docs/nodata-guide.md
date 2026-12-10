# NoData and raster validity in BAM v1.2.0

**Release v1.2.0 — December 10, 2026.**

BAM compares an independent raster (for example, observed volcanic-flow extent) and a dependent raster (for example, predicted extent). A zero is a known absence; NoData means that the value is unknown. They are not interchangeable.

![Three tiles: 1 flow present, 0 flow absent, question mark NoData](images/01-presence-absence-nodata.svg)

## NoData policy selection

In the Tool cell, set one of the following:

```python
NODATA_POLICY = 'REJECT'  # REJECT, MASK or LEGACY
```

| Policy | Complete valid rasters | Rasters with missing or invalid cells |
| --- | --- | --- |
| `REJECT` (default) | Original full BAM metrics | Stops before creating output folders, rasters or CSV rows; prints validity counts. |
| `MASK` | Original full BAM metrics | Uses only pixels valid in both rasters; computes standard overlap metrics, protects missing cells from hole filling, and writes internal validity masks. Spatial metrics are N/A. Stops if no common valid pixels remain. |
| `LEGACY` | Original full BAM calculation path | Reads raw values as v1.1.0 did, warns, reports detected invalidity but does not exclude cells. Historical hole filling and raster-export behavior are retained. Results can be misleading. |

**Use REJECT for new analyses whenever the entire comparison grid is intended to be valid.** Use MASK when missing values are unavoidable and the overlap-only results address the scientific question. Use LEGACY only for explicitly documented historical comparisons. To reproduce a published analysis exactly, use the corresponding archived release and environment; LEGACY does not restore every behavior of every previous release. The new input audit requires equal raster dimensions and real-valued numeric data even in LEGACY. REJECT and MASK require nonnegative thresholds (BAM's zero/positive convention).

## Choose how each raster defines missing data

The policy decides **what BAM does with invalid cells**. The zero switches and optional custom masks decide **which cells are invalid**. The safe defaults in the Tool cell are:

```python
NODATA_POLICY = 'REJECT'  # REJECT, MASK, LEGACY
# REJECT: stop before creating analysis outputs if any invalid cells remain.
# MASK: with missing cells, overlap metrics only; spatial metrics are N/A.
# LEGACY: raw historical values, no exclusion; warnings and validity counts.

INDEP_ZERO_IS_VALID = False
DEP_ZERO_IS_VALID = False
```

| Switch | Meaning |
| --- | --- |
| `False` (default) | Respect the effective band mask reported by Rasterio. |
| `True` | If NoData=0 is the sole source of the effective band mask, restore cells containing zero. Choose this only for confirmed background zeros, or with an accurate custom mask to identify genuine missing cells. |

For example, if both inputs declare zero as NoData but all zeros have been confirmed to represent known background, use:

```python
NODATA_POLICY = 'REJECT'
INDEP_ZERO_IS_VALID = True
DEP_ZERO_IS_VALID = True
```

BAM warns about NoData=0 and reports the number of restored cells before custom exclusions. It never guesses or modifies the source TIFF. Explicit internal/external masks and alpha information are not overridden by zero restoration. NaN, infinity and nonzero NoData sentinels remain subject to the existing validity safeguards.

### Advanced settings: optional custom validity masks

Most researchers can leave both filenames empty:

```python
INDEP_VALIDITY_MASK_NAME = ''
DEP_VALIDITY_MASK_NAME = ''
```

A custom validity mask is a second raster with 1 for valid and 0 for excluded cells. It is not a map of feature presence. A custom mask only **adds exclusions**: a 1 cannot make an otherwise invalid cell valid, whereas a 0 always excludes that cell in safe modes.

![Input raster, custom validity mask and BAM's interpreted raster; last column is excluded](images/11-custom-validity-mask.svg)

If valid and missing zeros coexist in a raster with a pure NoData=0 declaration, enable its zero switch and supply a carefully prepared mask that marks **every** genuinely missing cell with 0. For example:

```python
NODATA_POLICY = 'MASK'
INDEP_ZERO_IS_VALID = True
DEP_ZERO_IS_VALID = True
INDEP_VALIDITY_MASK_NAME = 'Observation_Mask.tif'
DEP_VALIDITY_MASK_NAME = 'Simulation_Mask.tif'
```

A mask can be supplied for either input or both. With a switch left False, a mask does not restore zeros already marked NoData. With True, the zero declaration is reinterpreted first and then the custom mask excludes unknown cells. A custom mask cannot override nonfinite values, nonzero NoData sentinels or effective explicit masks. The cells that genuinely contain information must be identified explicitly; BAM cannot infer this from identical zero values.

Place each optional TIFF in `INPUT_PATH`. Each must match its own input's dimensions, affine transform and CRS exactly, even when input-to-input geographic checks are bypassed. Every mask cell must itself be valid, finite and either 0 or 1; use one band and do not declare 0 as mask NoData. No resizing or resampling is performed.

| Policy | With a custom mask |
| --- | --- |
| REJECT | Stops if any invalid cells remain after the mask and other checks. |
| MASK | Excludes invalid cells; incomplete common coverage means overlap-only results. |
| LEGACY | Ignores both zero switches and custom masks (does not open the mask files); prints a warning if nondefault settings were supplied. |

A common valid domain of 100% after interpretation permits the ordinary full-metric path for either REJECT or MASK. MASK with incomplete data still provides overlap only. These choices do not correct geographic misalignment.

The intended domain in this implementation is the entire supplied aligned raster grid. No automatic cropping, resampling, reprojection, imputation, or separate study-area polygon is performed. Crop/align externally if needed. Keep `RASTER_ALIGNMENT_MODE = 'BYPASS_NONE'`.

## 1. Read and validate raster masks using Rasterio

A raster mask is a second map that says which cells contain usable information. It is like a missing-answer marker: it tells BAM which squares it should trust.

![Original five-by-five raster with minus 9999 in its last column; corresponding mask with 255 for valid and 0 for invalid](images/02-raster-mask.svg)

`-9999`, `-32768`, `65535` and sometimes `0` can be declared NoData values. BAM reads band 1 and Rasterio's effective band validity mask, including explicit masks and metadata as interpreted by Rasterio/GDAL. In a GDAL-style mask, zero means invalid and nonzero means valid (usually 255). Rasterio's effective mask takes precedence over a conflicting NoData declaration when an explicit mask is present. BAM does not guess missing-data sentinels if the file has no such metadata. A file that incorrectly declares valid zeros as NoData can be corrected in a separate copy by its owner, or handled with the explicit zero switch above if its meaning has been confirmed.

```python
data = src.read(1)
mask_invalid = src.read_masks(1) == 0
```

**Why:** BAM needs to distinguish real background from unknown data before applying thresholds. The original numeric arrays remain available in LEGACY.

## 2. Detect NaN and infinite values

`NaN` means Not a Number. Positive and negative infinity can arise from invalid or unbounded numerical operations. These are not ordinary flow measurements.

![Raster with finite thicknesses and three red cells containing NaN, positive infinity and negative infinity](images/03-nonfinite-values.svg)

| Value | Greater than zero? |
| --- | --- |
| 0 | No |
| 1.5 | Yes |
| NaN | No |
| Positive infinity | Yes |
| Negative infinity | No |

BAM detects these values independently of the file mask, using `np.isfinite`. A cell is valid only if the effective raster mask marks it valid **and** its value is finite. In LEGACY this detection is diagnostic only; raw values may still be thresholded or cause invalid outputs/errors.

**Why:** A simple threshold could otherwise turn positive infinity into a false feature or NaN into false background.

## 3. Define a common valid comparison area

Imagine two students are answering the same exam but one of the exams is missing questions. It is unfair to score missing questions as incorrect. Compare only questions available to both, and say how many were available.

![Reference with 20 valid pixels, model with 20 valid pixels, common area with 15 valid pixels out of 25](images/04-common-valid-area.svg)

In MASK, a pixel is compared only where both inputs are valid. The independent valid mask and dependent valid mask are combined with logical AND. A missing cell in either input is excluded from comparison; missing in both is counted only once. Thresholding and optional hole filling in the incomplete-data path use this common domain.

| Independent | Dependent | Classification |
| --- | --- | --- |
| Feature | Feature | True positive |
| Feature | Background | False negative |
| Background | Feature | False positive |
| Background | Background | True negative |
| Unknown | Feature | Cannot evaluate |
| Feature | Unknown | Cannot evaluate |

![Jaccard example: 100 predicted feature cells, 50 missing reference observations; treating missing as background gives 50 percent, excluding them gives 100 percent on the observed half](images/05-jaccard-missing.svg)

The 100% score applies only to the observed 50 pixels. Performance in the excluded half remains unknown. The illustration uses 50 missing pixels to demonstrate the effect of missing observations on Jaccard similarity.

### Which metrics are calculated?

| Metric | MASK with complete rasters | MASK with missing cells |
| --- | --- | --- |
| JSC | Yes | Yes, within common valid area (S2M, M2M, S2S) |
| Precision, sensitivity, DSC | S2M only | S2M only, within common valid area |
| PLR, mPLR, saPLR | Original behavior and options | N/A |
| Maximum distances and function-transformed metrics | Original behavior and options | N/A |
| Skeleton and distance-based exports | Original behavior and options | Not generated |

If a denominator is zero, the overlap result is undefined (displayed as N/A; numeric NaN in the CSV). M2M and S2S retain BAM's original JSC-only overlap convention. The incomplete MASK path can compute overlap even if one feature is empty; a no-common-valid-pixel case is rejected. The complete path retains the previous nonempty feature requirement.

Missing regions may cut a skeleton, hide a flow endpoint, or create a false boundary. Masking only the output of an ordinary distance transform would not solve this. This is why incomplete MASK results do not silently report these metrics. A later, scientifically validated spatial-mask methodology could extend their availability.

## 4. Prevent hole filling from turning missing observations into features

A known background hole and an unknown cell can both look blank, but they mean different things.

![Two before-and-after examples: a known enclosed zero may be filled with one; an unknown center remains a question mark](images/06-hole-filling.svg)

In incomplete MASK mode, only enclosed, common-valid zero components within the requested size can be filled. Components touching the grid edge or an unknown cell (including diagonal neighbors) are skipped. All six documented interpolation methods are available: `constant`, `mean`, `median`, `nearest_neighbor`, `bilinear` (linear griddata), and `bicubic` (cubic griddata). Interpolation donors must be finite, positive and inside the common domain. Interpolation can fail on insufficient or unsuitable donors; BAM stops rather than inventing a replacement. No interpolation of an unknown target is performed. The linear/cubic methods use valid donors across the common domain; they are not a new geostatistical barrier model.

| Cell type | REJECT or MASK | LEGACY |
| --- | --- | --- |
| Enclosed valid background hole | May fill when enabled | Historical behavior |
| Exterior background | Not filled | Historical behavior |
| Unknown or nonfinite | Rejected or excluded | May be processed as raw data |

**Why:** If BAM filled a missing cell, it would create an observation that was never available. Filling a known hole is a deliberate preprocessing decision, not missing-data reconstruction.

## 5. Preserve validity masks in exported rasters

An exported raster must still distinguish known zeros from unknown cells.

![Three four-by-four rasters: original with missing last column, incorrect export with a background column, and correct export retaining the missing column](images/07-export-mask.svg)

REJECT and MASK write single-band GeoTIFFs with internal validity masks and preserve CRS and affine transform. Source NoData metadata is not blindly copied to derived values (a source sentinel might be a valid output zero or one). Invalid raw output cells are zero placeholders; the internal mask, not the placeholder, determines validity. Use mask-aware software to read them.

- With complete inputs, all generated valid outputs have an all-valid mask.
- In incomplete MASK, `LimitedIndependent`, `LimitedDependent`, and S2M TP/FP/FN or M2M/S2S Intersection/Union have the common validity mask. `CommonValidity` is a separate 0/1 raster (all its own pixels are valid) showing the actual comparison domain. The masked comparison plot uses gray for excluded pixels and displays coverage.
- No skeleton, distance or transformed rasters are produced in incomplete MASK. LEGACY retains old export behavior, which may lose validity information.

The output raster's storage layout, compression, band count, and NoData metadata may differ from the source; georeferencing is retained. Do not strip masks when converting outputs to another format. The implementation refuses existing external mask/auxiliary sidecars to prevent stale masks from being reused.

**Why:** Another researcher should not mistake an excluded pixel for verified absence or a zero distance.

## 6. Report the number and percentage of excluded pixels

Two simulations can each receive 100% overlap, but one may have been evaluated on much less of the intended grid.

![Simulation A has 100 percent data coverage and 100 percent Jaccard; simulation B has 10 percent coverage and 100 percent Jaccard](images/08-coverage-comparison.svg)

BAM now prints validity counts before calculating and appends these fields to the project CSV after a successful run:

![Example validity report: one million pixels, forty thousand invalid independent, seventy thousand invalid dependent, ten thousand invalid in both, one hundred thousand excluded, ninety percent coverage](images/09-validity-report.svg)

| CSV field | Meaning |
| --- | --- |
| `NODATA_POLICY` | REJECT, MASK or LEGACY |
| `TOTAL_PIXELS` | Number of cells on the shared input grid |
| `INDEP_MASK_INVALID`, `DEP_MASK_INVALID` | Mask-invalid after zero restoration and any custom exclusions |
| `INDEP_ZERO_IS_VALID`, `DEP_ZERO_IS_VALID` | Effective Boolean switches (False in LEGACY) |
| `INDEP_DECLARED_NODATA`, `DEP_DECLARED_NODATA` | Original NoData declarations |
| `INDEP_ORIGINAL_MASK_INVALID`, `DEP_ORIGINAL_MASK_INVALID` | Counts in original effective band masks |
| `INDEP_RESTORED_ZERO_PIXELS`, `DEP_RESTORED_ZERO_PIXELS` | Counts restored from pure zero-derived masks (before other exclusions) |
| `INDEP_VALIDITY_MASK_NAME`, `DEP_VALIDITY_MASK_NAME` | Applied custom mask filenames (blank in LEGACY) |
| `RASTER_ALIGNMENT_MODE` | Input alignment check policy |
| `INDEP_NONFINITE`, `DEP_NONFINITE` | NaN or positive/negative infinity in each band |
| `INDEP_INVALID`, `DEP_INVALID` | Union of mask-invalid and nonfinite for each band |
| `INVALID_IN_BOTH` | Invalid in both rasters |
| `INVALID_UNION_PIXELS`, `INVALID_UNION_PERCENT` | Detected invalid in either raster (counted once) |
| `COMMON_VALID_PIXELS`, `COMMON_VALID_PERCENT` | Valid in both rasters |
| `EXCLUDED_PIXELS`, `EXCLUDED_PERCENT` | Actual exclusions in MASK; zero in LEGACY (none excluded) or successful REJECT (none present) |
| `ANALYSIS_SCOPE` | FULL, MASK_OVERLAP_ONLY or LEGACY_FULL |

The illustrated report is an example of MASK. When REJECT stops, there is no metrics CSV row and no exclusion-based result; consult the printed detected-invalid counts, not the `EXCLUDED_PIXELS=0` field. A diagnostic report is not a completed analysis. Counts are pixel percentages, not necessarily geographic area percentages. Mask-invalid and nonfinite categories may overlap. Coverage is based on the input grid, not feature area; no minimum coverage threshold is imposed. Compare competing simulations on an identical intended valid domain if possible. Missing model predictions should be investigated rather than assumed harmless.

**Use a fresh project CSV filename for v1.2.0** because the new columns change the schema. BAM refuses an existing incompatible header rather than corrupting the previous CSV.

## How the six safeguards work together

![Flowchart of reading raster masks, detecting invalid values, establishing the comparison area, safe hole filling, scientific calculations, masked exports and coverage reporting](images/10-workflow.svg)

REJECT stops at validation if invalid cells exist. MASK with incomplete input follows the overlap-only path. LEGACY deliberately bypasses mask-based preprocessing and mask-aware output for historical comparisons.

## Scientific validation and use with new datasets

All three Setup cells were executed, and the original study analysis was completed using REJECT with both zero-validity switches enabled. Agreement with the results obtained using BAM v1.0.0 and v1.1.0 was confirmed. The illustrated documentation was reviewed, and v1.2.0 was approved for release on December 10, 2026. The included synthetic tests provide additional checks of the validity safeguards. See [validation notes](validation.md) for details and limitations.

Researchers can run the included synthetic tests with `python -m unittest discover -s tests -v` in a dedicated compatible environment with Tk installed. These tests use a non-interactive plotting backend, no user data and no package synchronization. For a new study, confirm the meaning of NoData and zero values, verify raster alignment and compare the chosen policy against scientifically appropriate reference results. The dependency pins are unchanged; the supplied environment files have not been independently verified by a separate clean installation.

References: [Rasterio NoData masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [NumPy isfinite](https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html), [SciPy connected-component labeling](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.label.html), [SciPy binary dilation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.binary_dilation.html).
