# NYC family shelter census

[NYC Department of Homeless Services Daily Report](https://data.cityofnewyork.us/d/k46n-sa2m) · [CSV API](https://data.cityofnewyork.us/resource/k46n-sa2m.csv?$limit=50000)

The initial [snapshot](families.csv) contains 2,130 consecutive daily counts from March 1, 2021 through December 29, 2026. The unit is a family with children staying in DHS shelter on the census date. A family can appear on many consecutive days. Summing daily counts would measure family-days, not unique households.

Run `python3 ingest.py` to replace the snapshot from NYC Open Data. The importer retains only the census date and family count, sorts dates and rejects gaps, duplicates, negative counts and responses reaching the row limit. Review changes in Git for revisions before updating model outputs.

These observed citywide counts are separate from the fictional development proposals. Shelter capacity, eligibility, entries and exits can all affect occupancy. These data cannot estimate unmet housing demand, borough allocation or applications for specific buildings.
