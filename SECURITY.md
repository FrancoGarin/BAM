# Security policy

## Historical versions

BAM v1.0.0 is preserved for historical reproducibility. It is not a supported hardened release and should not be deployed as an untrusted multi-user service. Prefer later validated releases when available.

## Reporting

Use GitHub's private vulnerability reporting feature in the canonical repository if enabled. Otherwise contact the developer or corresponding author listed in `BAM.ipynb` privately. Do not post credentials, unpublished research data or sensitive file paths in public issues.

## Data handling

BAM runs in the user's Python/Jupyter environment and has no application-level account system. Input and output access depends on the host environment. Run locally or in an appropriately isolated environment, keep research files out of Git, and clear notebook outputs before committing. The original optional installation cell may contact package repositories; use the documented separate environment instead.
