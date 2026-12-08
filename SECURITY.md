# Security policy

## Versions

BAM v1.0.1 is a scientific accuracy and reliability update. It improves dependency checks and raster validation but is not a hardened release. BAM v1.0.0 is retained for historical reproducibility. Neither version should be deployed as an untrusted multi-user service. Prefer later validated releases when available.

## Reporting

Use GitHub's private vulnerability reporting feature in the canonical repository if enabled. Otherwise contact the developer or corresponding author listed in `BAM.ipynb` privately. Do not post credentials, unpublished research data or sensitive file paths in public issues.

## Data handling

BAM runs in the user's Python/Jupyter environment and has no application-level account system. Input and output access depends on the host environment. Run locally or in an appropriately isolated environment, keep research files out of Git, and clear notebook outputs before committing. Setup Step 3 can contact package repositories to install missing dependencies without fixed versions; use a dedicated environment and restart the kernel after installation. Installation output and errors may contain local environment details; do not publish them without review. Use trusted input files, separate output directories and unique run identifiers because v1.0.1 does not prevent overwriting existing results.
