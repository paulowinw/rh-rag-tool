# Job Opportunities Folder

Store job-search CSV trackers and per-company application kits here.

## Naming Standard

- **CSV trackers:** `job_positions_<role_slug>_<YYYYMMDD_HHMMSS>.csv`
  - Required columns: `id,position_name,company_name,link,location,match_score,target_cv,notes`
  - `id` is a unique 6-character lowercase hex ID (e.g., `a1b2c3`).
  - `link` must always be a direct, active application URL (never generic homepages, `/careers` pages, or search listings).
- **Per-job folders:** `<Company - Role>/` (or `<Country>/<Company - Role>/`) containing:
  - `Keywords.md`
  - `Introduction.md`
  - `CoverLetter.md`
  - `InterviewPrep.md`
  - Optional tailored `.docx` CV (`CV<CandidateName>V<n>.docx`)
