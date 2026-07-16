# Raw Data Dictionary

Dataset: UK Police street-level bicycle theft sample

Script:

- `scripts/download_uk_police_bicycle_theft.py`

Source:

- https://data.police.uk/docs/method/crime-street/

## Columns

- `id` - API record ID. This is not a police identifier.
- `persistent_id` - persistent unique identifier when available.
- `category` - crime category, expected to be `bicycle-theft`.
- `month` - month of the recorded incident.
- `latitude` - approximate latitude of the incident location.
- `longitude` - approximate longitude of the incident location.
- `street_id` - approximate street/location ID.
- `street_name` - approximate street/location name.
- `location_type` - source location type, such as Force or BTP.
- `location_subtype` - subtype for British Transport Police locations when available.
- `outcome_category` - latest outcome category when available.
- `outcome_date` - outcome date when available.
- `source_url` - API URL used to fetch the record.

## Important Limitations

- Locations are approximate and anonymized by the source.
- The raw dataset contains reported theft events only.
- Counts should not be interpreted as exact individual location risk.
- For modeling, we need to aggregate records into area/month features or combine them with negative/control samples.

