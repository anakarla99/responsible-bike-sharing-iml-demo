# Feature And Fairness Plan

Date: 2026-07-14

Project: ResponsibleBikeSharing risk scoring

## Model Goal

Estimate the probability that a rental will end with an unsafe return event.

```text
P(unsafe_return_event)
```

The model is not trying to decide whether a person is "good" or "bad."

It is trying to decide whether a specific bike rental context needs extra protection.

## Target Definition

Binary first version:

```text
unsafe_return_event = 1
```

if any of the following happens:

- bike not returned;
- bike returned very late;
- bike returned outside a valid return zone;
- serious defect/damage reported after ride;
- theft/loss report;
- renter remains responsible beyond allowed responsibility window.

Otherwise:

```text
unsafe_return_event = 0
```

## Possible Future Multi-Class Target

Later, split the event into:

```text
safe_return
late_return
outside_zone_return
damage_or_defect
lost_or_stolen
```

But for the course project, binary classification is simpler and better.

## Allowed Feature Groups

### Bike Features

- bike size category;
- bike type, if added later;
- electric vs normal bike, if added later;
- has lights;
- has bell;
- required caution/deposit;
- estimated bike value;
- bike age on platform;
- number of previous successful rentals;
- number of previous defects;
- owner-approved return-zone radius.

### Rental Context Features

- reservation hour;
- reservation day of week;
- weekend vs weekday;
- month or season;
- planned or observed rental duration;
- distance between pickup point and return point;
- pickup area risk score;
- return area risk score;
- weather, if later available;
- event/holiday indicator, if later available.

### Return Context Features

- return latitude/longitude converted to area features;
- distance to return-zone center;
- inside/outside return zone;
- return-zone radius;
- return hour;
- return day of week;
- return photo provided;
- lock closed confirmation;
- GPS confirmation quality;
- time since unlock;
- time since reservation.

### User Behavioral Features

These are allowed because they describe platform behavior, not identity:

- account age;
- identity/contact verification completed;
- number of previous rentals;
- previous successful-return rate;
- previous late-return count;
- previous unresolved incidents;
- previous cancellations after free window;
- payment/caution available;
- support/admin flags based on concrete platform events.

## Features To Avoid

Do not use:

- nationality;
- ethnicity;
- gender;
- religion;
- name;
- language;
- country of origin;
- exact home address;
- inferred income;
- protected or sensitive demographic attributes.

Avoid or treat carefully:

- age;
- residential neighborhood;
- phone country code;
- device type;
- social-media information;
- any feature that mostly acts as a proxy for protected identity.

## Why Avoid Demographics

The product goal is to protect bikes, not to classify people socially.

Demographic features could make the model learn unfair patterns from biased historical data. Even if they improve apparent accuracy, they can damage user trust and create discriminatory outcomes.

The safer direction is:

```text
risk = bike + trip + return context + platform behavior
```

not:

```text
risk = personal identity
```

## Fairness Checks

For the course prototype:

- state that demographic features are intentionally excluded;
- explain that location features are useful but can also create proxy risks;
- keep the model interpretable enough to explain;
- use feature importance or coefficients to inspect what drives predictions;
- avoid fully automated punitive decisions.

For a real product:

- audit model outcomes by available protected groups only if legally and ethically collected;
- monitor appeal/complaint rates;
- allow manual review for high-risk decisions;
- explain the reason for extra verification;
- keep friction proportional to risk.

## Recommended First Model Inputs For Course Prototype

Because the current downloaded dataset is public theft events, the first prototype can use:

- grid cell latitude;
- grid cell longitude;
- month;
- season;
- bicycle theft count;
- nearby theft density;
- previous-month theft count;
- city-center distance;
- high-risk label based on top quantile.

This is a proxy risk model, not the final app model.

## Recommended Production Inputs Later

Once ResponsibleBikeSharing collects data:

- bike features;
- pickup point;
- return point;
- return-zone distance;
- reservation and return time;
- bike/renter platform history;
- lock/photo verification;
- final outcome label.

This later dataset will answer the true product question.

