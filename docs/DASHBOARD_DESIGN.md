# Dashboard experience · implementation notes

The second iteration treats PropertyOps as an operational workspace rather than a collection of charts.

## Information architecture
Overview supports monitoring and triage. Work orders supports investigation, search, sorting, paging and record inspection. Properties supports comparative analysis. How it works explains the engineering to portfolio reviewers. All three operational views share filters so a user does not lose context when moving between them.

## Design system
A restrained navy/teal palette, neutral surfaces, typographic hierarchy, consistent spacing and tabular numbers emphasize the information. Status uses labels as well as color. Responsive grids collapse into a single-column mobile workspace. The user can toggle light and dark themes; preferences are stored locally when permitted.

## Data contract and Python responsibility
`app/dashboard.py` enriches validated records with their UTC creation month and elapsed resolution hours. It calls the Pandas engine for reference portfolio metrics. Both the live API (`/api/dashboard`) and the static exporter use the same payload. The client verifies reference totals, completed counts and cost before rendering. Client-side filtering and recomputation permit combinations of filters without requiring a server. This is a deliberate small-data demonstration tradeoff, not a production large-data architecture.

## Drill-down and reporting
KPI cards, category bars, resolution legends and property watchlist entries lead to relevant filtered work orders. The table supports search, sorting, paging and a native modal detail view. CSV export includes all matching records rather than the current page, and guards against spreadsheet formula injection in text fields.

## Accessibility and verification
Semantic landmarks, native controls, visible focus, named buttons, keyboard-operable dialog, status announcements, chart data tables, text-based status and reduced-motion rules are included. Automated Python tests cover the data contract and export; actual browser and assistive-technology testing remain necessary before claiming accessibility conformance.

## Next steps
For larger deployments, move filter queries, aggregation and export to the backend, add authentication and authorization, introduce formal accessibility and end-to-end browser tests, and define operational service-level metrics with stakeholders. The current dataset is fictional and does not support actual SLA or business-performance conclusions.
