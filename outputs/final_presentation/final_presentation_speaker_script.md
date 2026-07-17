# ResponsibleBikeSharing Short Presentation Script

## Core message

ResponsibleBikeSharing is a P2P bike-sharing app for Switzerland. The app is feasible as a demo if it is built as a trust system for private bike owners, using an interpretable ML risk score to add verification only when needed.

## Slide-by-slide

### 1. Domain

ResponsibleBikeSharing is like Airbnb for bikes: people can rent bikes from private owners. My project asks whether ML can make that safer by estimating return risk.

### 2. Problem

The main blocker is trust. If bikes are returned late, damaged, outside the return zone, or stolen, private owners will not list their bikes.

### 3. Solution

The solution is a risk score. The user selects the return location and time, and the model outputs low, medium, or high risk. The app then chooses the right return flow.

### 4. Model result

I trained and compared models using a proxy bicycle-theft dataset. Logistic regression is selected because it is explainable and has the best balance for ranking risky cases: F1 0.575, ROC-AUC 0.813, average precision 0.571, and Precision@Top20% 0.629.

### 5. Live demo

In the demo I will show three cases: central station gives high risk, campus gives medium risk, and residential park gives low risk. The user does not choose the risk level; the model outputs it.

### 6. Close

My recommendation is to continue building the app, but production needs real Swiss reservation labels. The next step is collecting unsafe_return_event outcomes and retraining the model on real app data.

## Teacher checklist

- Brief domain/problem area: slide 1.
- Clear problem statement and why it matters: slide 2.
- Well-structured solution overview: slide 3.
- Model training result: slide 4.
- Live demo: slide 5.
- Source code link: slides 1 and 6.
