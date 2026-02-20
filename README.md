# project-plan.md

This repository now includes a reusable `CoursesDashboard` widget for a CustomTkinter desktop application.

## Included module

- `courses_dashboard.py`: Arabic-enabled dashboard that reads course data from SQLite (`data.db`) and renders:
  - Summary card for total courses.
  - Breakdown charts by course type, location, and scheduling.
  - Monthly timeline chart.
  - Top 10 courses list with export-to-Excel support.
