# Feasibility Research Story

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## One-Sentence Thesis

ResponsibleBikeSharing can be feasible in Switzerland if it solves the owner-trust problem: private owners need evidence that their bikes can be rented, returned, and protected with acceptable risk.

## What The Market Shows

Swiss users are already familiar with app-based shared bikes. PubliBike describes rental instructions for bikes and e-bikes, flexible breaks, hassle-free returns, and SwissPass riding. That tells us the behavior of finding and unlocking a shared bike is not strange in Switzerland.

Source:

- https://www.publibike.ch/en/how-it-works

Donkey Republic shows the same pattern internationally: find a nearby bike in the app, unlock it, ride, then end the trip by locking the bike at an app-shown drop-off. This supports the idea that app-based unlock and guided drop-off are normal parts of modern bike rental.

Source:

- https://www.donkey.bike/how-to-ride

Spinlister shows that P2P bike rental is conceptually understandable. Wired described it as a service where people rent out personal bikes to strangers, essentially like Airbnb for bikes. This is close to the ResponsibleBikeSharing idea, but it also highlights the hard part: trusting strangers with private property.

Source:

- https://www.wired.com/2013/07/spinlister-bike-rentals/

## What Existing Services Teach Us

### Lesson 1: Shared-bike demand exists

PubliBike, Velospot, Donkey Republic, and Santander Cycles all show that users accept bike sharing when the app flow is simple and the return rule is clear.

Implication:

ResponsibleBikeSharing does not need to prove the whole idea of shared bikes from zero. It needs to prove that peer-to-peer supply can be safe enough.

### Lesson 2: Return control is central

Donkey Republic ends rides at app-shown drop-offs. PubliBike explains return flows. Santander Cycles has explicit return and damage rules.

Implication:

ResponsibleBikeSharing needs strong return completion evidence:

- GPS inside return zone;
- lock closed;
- timestamp;
- optional return photo;
- responsibility release.

### Lesson 3: Financial responsibility is normal

Transport for London states that if a Santander Cycle is not returned within 24 hours, or if it is damaged, the user could be charged up to GBP 300.

Source:

- https://tfl.gov.uk/modes/cycling/santander-cycles/what-you-pay

Implication:

A caution/deposit feature is not unusual. What is special in ResponsibleBikeSharing is that the caution should be risk-aware and bike-specific, because the bike belongs to a private owner.

### Lesson 4: P2P changes the risk economics

Fleet systems can spread losses across thousands of operator-owned bikes. P2P systems cannot treat a lost bike as only a fleet-average cost, because one owner directly loses one personal asset.

Implication:

Owner trust is the main feasibility bottleneck.

## Product Feasibility Question

The project should answer:

```text
Can ResponsibleBikeSharing create enough owner trust through return zones, smart locks, caution/deposits, verification photos, and ML risk scoring?
```

## ML Feasibility Question

The model should answer:

```text
Can observable rental context identify higher-risk bike rental or return situations?
```

For the course prototype, we cannot yet use real ResponsibleBikeSharing reservation labels. So we use public bicycle-theft data as a proxy for location/time risk and clearly state the limitation.

## Business Goal

Reduce unsafe return events per 1,000 reservations while keeping renter friction low enough that the marketplace can grow.

Unsafe return includes:

- stolen bike;
- bike not returned;
- very late return;
- outside-zone return;
- serious damage or defect;
- responsibility window exceeded.

## Model Usage Scenario

At reservation time:

- estimate the risk level for this bike, place, and time;
- set normal or higher caution/deposit;
- optionally require stronger confirmation for expensive bikes.

At return time:

- score the proposed return location and context;
- accept low-risk returns normally;
- require return photo for medium risk;
- suggest a safer return point or extra verification for high risk.

## Why We Avoid Demographic Features

The app should not estimate whether a person is risky based on identity. It should estimate whether a specific rental situation needs protection.

So the first model should use:

- bike features;
- rental timing;
- pickup/return location context;
- return-zone behavior;
- platform behavior such as previous safe returns.

It should avoid:

- nationality;
- ethnicity;
- gender;
- name;
- language;
- home address;
- inferred income.

## Feasibility Claim For The Pitch

ResponsibleBikeSharing is plausible because shared-bike behavior already exists, and P2P bike rental is understandable as a marketplace concept. The feasibility risk is owner trust. A risk-scoring model does not solve everything, but it can support a safer product by adapting verification, return guidance, and caution/deposit to the actual rental context.

