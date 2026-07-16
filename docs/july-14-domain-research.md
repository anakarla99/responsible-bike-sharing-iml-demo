# July 14 Domain Research

Date: 2026-07-14

Project: ResponsibleBikeSharing loss and theft risk scoring

## Research Goal

The goal today is to make the project less like an idea and more like an industrial ML project:

- understand the domain risk;
- select a dataset that can illustrate the problem;
- identify what the first model can and cannot claim;
- prepare for the July 15 modeling work.

## What We Know From The Course

The teacher expects the project to start from business and process understanding, not from model choice.

For Week 1, the assignment asks for:

- business or research project formulation;
- math problem statement and validation;
- business goal and model usage scenario;
- domain research summary;
- dataset selection;
- potential economic-effect estimation;
- 15-minute pitch.

Local class source:

- `C:/Users/Daniel/Downloads/industrial_machine_learning/hs_iml_w1l1_problem_statement_emeli_dral_26 - hs_iml_w1l1_problem_statement_emeli_dral_26.pdf`
- `C:/Users/Daniel/Downloads/industrial_machine_learning/hs_iml_w1l2_economi_effect_emeli_dral_26 - hs_iml_w1l2_economi_effect_emeli_dral_26.pdf`

## Domain Understanding

ResponsibleBikeSharing is a P2P bike sharing service. The platform does not own the bikes, so a loss event harms the bike owner directly and also damages trust in the platform.

This makes the risk problem different from ordinary station-based bike sharing:

- There is no central fleet owner absorbing all loss.
- Bike value can vary strongly by owner.
- Return zones may be more flexible than fixed docking stations.
- A single bad loss event can discourage owners from listing bikes.
- The app already has a responsibility concept, so risk scoring can be connected to a real business process.

## Relevant Real-World Pattern

Bike sharing systems depend on return behavior, locking, location, and trust. PubliBike is a useful nearby comparison because it operates in Switzerland and uses electronic locks. Public descriptions say users unlock bikes with the app or SwissPass and manually lock the bike at the end of the ride. The same public summaries mention past criticism around lock/security issues and temporary service interruptions caused by theft/vandalism in Swiss networks.

Important caveat:

PubliBike is not the same as ResponsibleBikeSharing. PubliBike is a station-based professional bike-share operator. ResponsibleBikeSharing is peer-to-peer, so owner trust and individual bike loss are even more central.

Source used:

- PubliBike overview: https://fr.wikipedia.org/wiki/PubliBike
- PubliBike German overview: https://de.wikipedia.org/wiki/Publibike

## Dataset Reality

The ideal dataset would be ResponsibleBikeSharing reservations with labels like:

```text
not_safely_returned = 1 or 0
```

But the platform does not yet have enough real historical reservation outcomes.

So the first course version needs a proxy dataset.

The proxy dataset should let us demonstrate:

- location/time risk patterns;
- feature engineering;
- risk scoring;
- model comparison;
- economic-effect calculation;
- a realistic path to replacing proxy labels with platform data.

## Recommended First Dataset

Use the UK Police street-level crime API, focusing on the `bicycle-theft` category.

Why this dataset is useful:

- It has a documented public API.
- It supports monthly data.
- It includes latitude and longitude, although approximate.
- It has a specific `bicycle-theft` category.
- It can be downloaded programmatically.
- It can produce a usable first risk surface by location and month.

Sources:

- Street-level crimes API: https://data.police.uk/docs/method/crime-street/
- Crime categories API: https://data.police.uk/docs/method/crime-categories/
- Crimes at location API: https://data.police.uk/docs/method/crimes-at-location/

Important limitation from the API documentation:

Street-level crime locations are approximate, not exact incident locations. This is acceptable for area-level risk scoring, but not for exact address-level decisions.

## What The First Modeling Dataset Should Look Like

The first useful table can be a grid-month risk table:

```text
grid_cell_id
month
center_lat
center_lon
bicycle_theft_count
all_crime_count
hour_proxy_or_month_features
season
is_high_risk
```

Possible target for the first model:

```text
is_high_risk = 1 if bicycle_theft_count is in the top 20% of grid-month cells
is_high_risk = 0 otherwise
```

This is not the final business label, but it gives us a practical first classification/ranking exercise.

## How This Connects Back To ResponsibleBikeSharing

For the final app, every reservation return can be converted into features:

```text
return_lat
return_lon
returned_at
bike_value_or_caution
return_zone_radius
reservation_duration
photo_provided
user_history_features
bike_history_features
```

Then the model can output:

```text
risk_score = P(not_safely_returned)
risk_tier = low / medium / high
```

For the course demo, the UK Police dataset can stand in for historical area-level risk.

## Research Questions For The Pitch

1. Can location/time patterns identify higher-risk bike return contexts?
2. Can risk-aware return guidance reduce unsafe returns without blocking normal users?
3. Can a tiered caution/deposit strategy reduce owner loss while keeping renter friction acceptable?
4. How much does the unsafe-return rate need to improve for the system to be economically positive?

## Assumptions To State Clearly

- The first dataset is a proxy, not ResponsibleBikeSharing data.
- Public crime locations are approximate.
- Theft reports are not the same as theft risk because exposure is missing.
- A high-crime area may also simply have more bikes and more people.
- The first model is decision support, not an automatic punishment system.
- The long-term production model should be trained on platform reservation outcomes.

## July 14 Decision

Proceed with the UK Police street-level bicycle-theft API as the first dataset source.

Use it to build a first risk-scoring demo, while documenting clearly that the final production dataset must come from ResponsibleBikeSharing reservation and return outcomes.

