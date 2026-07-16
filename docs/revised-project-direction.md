# Revised Project Direction

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## New Core Question

The project should answer:

```text
Is a peer-to-peer bike-sharing app feasible in Switzerland, and can risk scoring make it safer for owners and acceptable for renters?
```

This is stronger than only asking:

```text
Can we predict bike theft?
```

The research is now about product feasibility, market risk, and whether an ML model can support the app.

## Why This Direction Is Better

The teacher wants a business goal, math problem statement, usage scenario, dataset, and economic effect.

This framing gives us all of them:

- Business goal: make P2P bike sharing safe enough that owners are willing to list bikes.
- Research goal: understand whether the market and risk level make the app realistic.
- Math goal: estimate probability of unsafe return, late return, damage, or theft.
- Product goal: use the score to choose caution/deposit, return verification, or safer return suggestions.
- Economic goal: compare prevented losses against model cost and user friction.

## Product Feasibility Questions

### 1. Market Feasibility

Questions:

- Are people in Switzerland already using shared bikes?
- Which similar systems exist?
- Are there P2P examples outside Switzerland?
- What makes ResponsibleBikeSharing different from station-based systems?

Relevant examples:

- PubliBike: Swiss station-based bike sharing.
- Velospot: Swiss bike-sharing system, now connected with PubliBike through the market landscape.
- Donkey Republic: app-based bike-sharing operator present in several Swiss cities.
- Spinlister / Cycleswap: examples of peer-to-peer bike rental marketplaces outside Switzerland.

Important difference:

Most Swiss bike-sharing competitors are fleet/station-based. ResponsibleBikeSharing is peer-to-peer, closer to "Airbnb for bikes." That creates a trust problem: the bike owner needs confidence that the renter will return the bike safely.

### 2. Operational Risk Feasibility

Questions:

- How common are stolen bikes or damaged shared bikes?
- Are late returns a known operational issue in bike sharing?
- Do deposits, memberships, smart locks, photos, and return checks reduce risk?
- What is the cost of one failed return for a bike owner?

Relevant pattern:

Bike-sharing history shows that theft, vandalism, damaged bikes, and late returns can be material operational problems. Some systems introduced smart cards, deposits, docks, CCTV, or late-return charges to reduce losses and keep users responsible.

### 3. ML Feasibility

Questions:

- Can available data predict risk well enough to be useful?
- Which features are available before a ride begins?
- Which features are available during return?
- What labels will the app collect over time?
- Can the model improve owner safety without unfairly punishing renters?

The first course model will not perfectly answer the final production question. It will show whether a risk-scoring workflow is technically plausible.

## Updated Target Events

Instead of only "bike stolen," define a broader target:

```text
unsafe_return_event = 1
```

This includes:

- stolen bike;
- bike not returned;
- very late return;
- return outside valid zone;
- serious defect or damage after rental;
- return without required verification when verification was needed;
- responsibility window exceeded.

Safe outcome:

```text
unsafe_return_event = 0
```

Meaning:

- bike returned on time or within acceptable tolerance;
- returned inside valid return zone;
- no serious defect;
- lock/return confirmation completed;
- owner/platform accepts the return.

## Model Output

The model should estimate:

```text
P(unsafe_return_event | rental_context, bike_features, trip_context, return_context)
```

The product can convert this probability into:

```text
low risk / medium risk / high risk
```

## Product Actions From The Score

Low risk:

- normal caution/deposit;
- normal return flow.

Medium risk:

- require return photo;
- remind user of responsibility;
- suggest best return zone nearby.

High risk:

- larger caution/deposit;
- owner/admin confirmation for expensive bikes;
- stronger return verification;
- safer return-point recommendation;
- optionally do not allow certain high-risk combinations.

The model should support decisions, not automatically punish users.

## Fairness Direction

The model should avoid demographic features such as:

- nationality;
- gender;
- ethnicity;
- age, unless legally and ethically justified;
- inferred income;
- neighborhood of residence;
- language;
- name-based features.

This is important because the app should estimate risk from the rental context and behavior, not from who the user is.

Allowed user-related features should be behavioral and platform-specific:

- account verification completed;
- number of previous successful rentals;
- previous late returns;
- previous unresolved incidents;
- account age;
- payment/caution status;
- whether required return photo was provided.

Even these features should be audited because some behavioral features can become indirect proxies for protected characteristics.

## Updated Research Structure

The research should have four parts:

1. Market study: similar apps and Swiss bike-sharing context.
2. Risk study: theft, late return, damage, and operational responsibility.
3. Data/model study: which features and labels can predict unsafe return.
4. Feasibility conclusion: what would need to be true for the app to work.

## Updated Pitch Claim

A good final pitch claim would be:

```text
ResponsibleBikeSharing is feasible if owner risk is controlled. A risk-scoring model can help by identifying higher-risk rental and return contexts, adjusting verification/deposit rules, and creating safer return guidance. The first prototype uses public bicycle-theft data as a proxy, while the production model would learn from actual reservation outcomes.
```

## Current Evidence And Sources To Use

Market / similar apps:

- PubliBike overview: https://fr.wikipedia.org/wiki/PubliBike
- Velospot overview: https://fr.wikipedia.org/wiki/Velospot
- Swiss bike-sharing systems table: https://de.wikipedia.org/wiki/Fahrradverleihsystem
- Spinlister P2P bike-rental example: https://en.wikipedia.org/wiki/Spinlister

Bike-sharing operational risk:

- Bicycle-sharing system history and anti-theft mechanisms: https://en.wikipedia.org/wiki/Bicycle-sharing_system
- Santander Cycles late-return fees example: https://en.wikipedia.org/wiki/Santander_Cycles
- Vélib theft/vandalism example: https://en.wikipedia.org/wiki/V%C3%A9lib%27

First proxy dataset:

- UK Police street-level crimes API: https://data.police.uk/docs/method/crime-street/

Swiss crime context:

- Swiss Federal Statistical Office police statistics page: https://www.bfs.admin.ch/bfs/en/home/statistics/crime-criminal-justice/police.html

## What To Do Next

1. Add market-research notes on similar services and what they imply for our app.
2. Build the first processed modeling table from the downloaded theft data.
3. Define a "future ResponsibleBikeSharing dataset" schema.
4. Train first baseline models using only allowed, non-demographic feature groups.
5. Prepare a feasibility conclusion, not just a model score.

