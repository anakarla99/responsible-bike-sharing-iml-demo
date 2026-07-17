# ResponsibleBikeSharing Final Presentation Script

## Core message

ResponsibleBikeSharing is a P2P bike-sharing app for Switzerland. The project shows that an interpretable ML risk score can support owner trust by adding return verification only when a rental context looks risky.

## Slide-by-slide

### 1. Domain

ResponsibleBikeSharing is like Airbnb for bikes: people can rent bikes from private owners. The project asks whether ML can make this safe enough for owners to trust.

### 2. Math and problem

The business problem becomes a probability: `p = P(unsafe_return_event = 1 | x)`. The model estimates whether a return is likely to be unsafe, then converts the score into low, medium, or high risk.

### 3. Dataset

Because the app does not yet have real Swiss reservations, I used 2024 UK Police bicycle-theft data as a proxy. It has 2,850 raw theft records and 2,640 processed grid-month rows.

### 4. Features used

The trained proxy model uses time context, spatial grid location, urban concentration, and recent local theft history. I deliberately did not use demographic identity features such as name, gender, nationality, language, or home address.

### 5. Project flow

The workflow is raw data, processed modeling table, MLflow training, model evaluation, then the demo API that turns risk into a return action.

### 6. Models and results

I trained logistic regression, random forest, and gradient boosting. Logistic regression is selected because it has the best balance for this product: F1 0.575, ROC-AUC 0.813, and Precision@Top20% 0.629.

### 7. Solution

The app asks for return location and date/time. The model outputs the risk tier, and the app changes the return flow: normal return, photo reminder, or stronger lock/photo verification.

### 8. Live demo

Show central station as high risk, campus as medium risk, and residential park as low risk. Say clearly that the user chooses the context; the model outputs the risk.

### 9. Is it worth making?

The answer is yes for a controlled pilot, but not yet for a full launch. The economics can be positive in the base and optimistic scenarios, but production still needs real Swiss labels, fairness checks, legal review, and user testing.

### 10. Close

The demo is feasible, but production needs real Swiss `unsafe_return_event` labels from the app. The next step is collecting those outcomes and retraining the model.

## Teacher checklist

- Brief domain/problem area: slide 1.
- Clear problem statement and why it matters: slide 2.
- Dataset, math, features, and modeling method: slides 2-6.
- Well-structured solution overview: slides 5 and 7.
- Live demo: slide 8.
- Business recommendation: slide 9.
- Source code link: slides 1 and 10.
