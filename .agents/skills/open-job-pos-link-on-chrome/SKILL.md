---
name: open-job-pos-link-on-chrome
description: >-
  Open job posting URLs from job-search CSV files in Google Chrome using a
  standalone script. Use when the user asks to open links from a job
  opportunity CSV (all rows, a custom URL column, or selected hex IDs) or
  when running the Chrome CSV link-opener independently.
---

# Open Job Position Links on Google Chrome

Use [open_links.py](./scripts/open_links.py) to read a URL column in a loop from any job-search CSV generated in `2- Opportunities/` and open those links in Google Chrome.

## Confirmation Rule (from AGENTS.md)

- **Ask for Confirmation Before Opening Links:** After generating or updating a job search CSV, never auto-launch Google Chrome without the candidate's explicit confirmation of which rows to open (all rows, top-scored matches, or specific hex `id`s).

## Standalone Script Usage

Run [open_links.py](./scripts/open_links.py) directly from any working directory:

- **Open all links from the default `link` column:**
  `python3 .agents/skills/open-job-pos-link-on-chrome/scripts/open_links.py -path "<csv_path_or_file_url>"`
- **Specify a custom URL column:**
  `python3 .agents/skills/open-job-pos-link-on-chrome/scripts/open_links.py -path "<csv_path_or_file_url>" -column "<column_name>"`
- **Filter by specific hex `id`s (optional):**
  `python3 .agents/skills/open-job-pos-link-on-chrome/scripts/open_links.py -path "<csv_path_or_file_url>" -ids "<id1,id2>"`
- **Preview URLs without launching Chrome (dry run):**
  `python3 .agents/skills/open-job-pos-link-on-chrome/scripts/open_links.py -path "<csv_path_or_file_url>" -dry-run`

### Parameters

- `-path` (required): Local filesystem path or `file://` URL pointing to the CSV file.
- `-column` (optional, default: `link`): Name of the CSV column to iterate over and open in Google Chrome.
- `-ids` (optional): Comma-separated hex `id` values to filter rows before opening.
- `-dry-run` (optional): Print the matched URLs as JSON without launching the browser.

## Validation

Test URL extraction without launching the browser:
`python3 .agents/skills/open-job-pos-link-on-chrome/scripts/open_links.py -path "<csv_path>" -dry-run`
