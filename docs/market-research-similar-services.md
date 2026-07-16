# Market Research: Similar Services And Implications

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## Research Question

What do existing bike-sharing and bike-rental services tell us about whether a peer-to-peer bike-sharing app can work in Switzerland?

## Short Answer

The market signal is positive but the risk-control requirement is serious.

Switzerland already has shared-bike behavior through station-based systems such as PubliBike/Velospot and app-based operators such as Donkey Republic. P2P bike rental has also existed internationally through services such as Spinlister. The main gap for ResponsibleBikeSharing is not "will anyone ever rent a bike through an app?" The gap is owner trust: private bike owners need enough protection against theft, late return, damage, and bad return locations.

Therefore, the ML project should support a feasibility argument:

```text
ResponsibleBikeSharing is feasible if owner risk is controlled through smart locks, deposits/caution, verification, return zones, and risk scoring.
```

## Similar Services

### 1. PubliBike / Velospot

Type:

- Swiss bike-sharing system.
- Mostly station/drop-off based.
- Bikes and e-bikes.
- Uses an app/SwissPass flow.

Relevant source notes:

- PubliBike's official instructions describe bike/e-bike rental, flexible breaks, and returns.
- PubliBike also supports SwissPass-based riding.
- Public market descriptions connect PubliBike and Velospot under the Swiss bike-sharing landscape.

Sources:

- PubliBike official guide: https://www.publibike.ch/en/how-it-works
- PubliBike overview: https://fr.wikipedia.org/wiki/PubliBike
- Swiss bike-sharing systems overview: https://de.wikipedia.org/wiki/Fahrradverleihsystem

Implication for ResponsibleBikeSharing:

- Swiss users are already familiar with app-based bike access and electronic locking.
- The idea of shared bikes is not new or strange in Switzerland.
- But PubliBike/Velospot are fleet systems, not peer-to-peer owner marketplaces.
- ResponsibleBikeSharing must solve a different problem: convincing private owners to list their own bikes.

What to copy:

- App-first rental flow.
- Clear pickup and return instructions.
- Lock confirmation.
- SwissPass-style low-friction identity/verification idea, if later possible.

What not to copy directly:

- Fixed station-only assumptions.
- Central fleet ownership.
- Risk absorbed only by operator.

### 2. Donkey Republic

Type:

- App-based bike rental.
- Users find bikes in the app, unlock through the app, ride, and end the trip at a shown drop-off.
- Offers classic and electric bikes.

Relevant source notes:

- Donkey Republic's official guide describes finding a bike in the app, unlocking it, and ending the trip by locking it at a Donkey drop-off shown in the app.
- It emphasizes flexibility and app-based operation.

Source:

- Donkey Republic official guide: https://www.donkey.bike/how-to-ride

Implication for ResponsibleBikeSharing:

- App-based pickup/return and digital locking is a normal user experience.
- Drop-off locations are important because users need to know where a trip can end.
- ResponsibleBikeSharing can use return zones similarly, but with owner-specific geofencing.

What to copy:

- Simple app flow: find, unlock, ride, lock/return.
- In-app drop-off guidance.
- Clear return completion state.

What to improve for P2P:

- Owner-facing confidence tools.
- Return photo.
- Responsibility tracking.
- Risk-based caution/deposit.

### 3. Spinlister / Cycleswap

Type:

- Historical peer-to-peer rental marketplace for bikes and outdoor gear.
- Often described as an "Airbnb for bikes."
- Showed that individual bike owners can list bikes for rental.

Relevant source notes:

- Spinlister was a website/mobile app for P2P sharing of outdoor gear with bikes as the primary market.
- It had listings across many countries and users from many countries.
- Wired described it as a service where individuals rent personal bicycles to others.

Sources:

- Spinlister overview: https://en.wikipedia.org/wiki/Spinlister
- Wired article: https://www.wired.com/2013/07/spinlister-bike-rentals

Implication for ResponsibleBikeSharing:

- The P2P concept is plausible and understandable.
- The hard part is not explaining the idea; the hard part is trust, liquidity, insurance/deposit, and operational support.
- A risk model can be positioned as part of the trust infrastructure for owners.

What to copy:

- Marketplace framing: private bikes can become rentable assets.
- Owner/renter two-sided marketplace logic.

What to avoid:

- Depending only on goodwill.
- Weak owner protection.
- No clear responsibility or return verification.

### 4. Santander Cycles

Type:

- Large public bicycle-hire scheme in London.
- Docking-station system.
- Not P2P, but useful for operational rules.

Relevant source notes:

- Transport for London lists ride pricing and extra charges for longer rides.
- TfL states that users can be charged up to GBP 300 if a cycle is not returned within 24 hours or is damaged.

Source:

- TfL Santander Cycles pricing and return rules: https://tfl.gov.uk/modes/cycling/santander-cycles/what-you-pay

Implication for ResponsibleBikeSharing:

- Late return and damage are normal operational risks, not edge cases.
- Large systems use financial responsibility to control those risks.
- ResponsibleBikeSharing's caution/deposit feature is not arbitrary; it matches how mature bike-sharing systems manage risk.

What to copy:

- Clear maximum responsibility amount.
- Strong return deadline logic.
- Explicit damage/non-return policy.

What to adapt:

- Deposits/caution should be proportional to bike value and context risk, not one flat amount for all rentals.

### 5. Vélib And Other Large Bike-Share Systems

Type:

- Large urban bike-sharing systems.
- Useful historical examples of theft/vandalism risk.

Relevant source notes:

- Public histories of Vélib and other bike-sharing systems discuss theft, vandalism, and maintenance as major issues, especially in early system phases.

Sources:

- Vélib overview: https://en.wikipedia.org/wiki/V%C3%A9lib%27
- Bicycle-sharing system overview: https://en.wikipedia.org/wiki/Bicycle-sharing_system

Implication for ResponsibleBikeSharing:

- Theft and vandalism are not imaginary risks.
- Smart locks, user identity, deposits, return checks, and maintenance workflows are core parts of the business model.
- If the app cannot control owner risk, the marketplace may fail even if renters like it.

## What This Means For Our App

ResponsibleBikeSharing should not pitch itself as simply:

```text
Bike rental app
```

It should pitch itself as:

```text
A P2P bike-sharing marketplace with built-in responsibility, geofenced returns, smart lock support, and risk-aware owner protection.
```

## Main Product Requirements Implied By The Market

1. Owner trust must be designed from the beginning.
2. Return completion must be unambiguous: lock status, GPS zone, timestamp, and optional photo.
3. Deposits/caution should be connected to actual risk and bike value.
4. The app should make safe returns easier, not only punish bad returns.
5. Risk scoring should guide friction: normal flow for low risk, extra verification for high risk.
6. The model should avoid demographic prediction and focus on bike/trip/return context.

## Market Hypothesis

ResponsibleBikeSharing can be feasible in Switzerland if it positions itself between two existing patterns:

- Convenience of app-based shared-bike systems.
- Trust mechanics of marketplaces and rental platforms.

The unique value is:

```text
private bike supply + app-based rental + risk-aware return responsibility
```

## What To Validate Next

For the final project presentation, we should validate:

- How many Swiss bike-sharing competitors exist and what model they use.
- Whether existing systems rely on stations, deposits, subscriptions, or penalties.
- Whether public theft/damage/late-return evidence supports the owner-risk problem.
- Whether a simple risk model can identify higher-risk return contexts.
- Whether the economics work: expected loss reduction must be larger than added friction and operating cost.

