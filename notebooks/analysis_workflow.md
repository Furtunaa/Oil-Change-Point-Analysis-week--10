# Brent Oil Price Analysis Workflow, Assumptions, and Methodology

This document outlines the systematic workflow and statistical methodology for analyzing historical Brent crude oil prices (1987–2022) to detect structural changes (change points) and understand the impact of major global events.

---

## 1. Defining the Data Analysis Workflow

The analysis process consists of six sequential stages, moving from raw data ingestion to causal investigation and business recommendations:

```
+---------------+     +--------------------+     +-----------------------+
|  1. Ingestion  | --> | 2. Preprocessing & | --> | 3. Exploratory Data  |
|  & Loading    |     |    Validation      |     |    Analysis (EDA)     |
+---------------+     +--------------------+     +-----------------------+
                                                             |
                                                             v
+---------------+     +--------------------+     +-----------------------+
|  6. Decision  | <-- |   5. Event-Impact  | <-- |   4. Change Point     |
|   Support     |     |      Analysis      |     |      Modeling         |
+---------------+     +--------------------+     +-----------------------+
```

### Step 1: Ingestion & Loading
*   Read raw data from `data/BrentOilPrices.csv`.
*   Establish error handling to catch file access failures (`DataLoadError`) and structure anomalies (`DataValidationError`).

### Step 2: Preprocessing & Validation
*   Parse dates and clean invalid formats.
*   Enforce schema constraints: column existence, non-negative numerical prices, and unique, chronological timestamps.
*   Filter outliers and handle missing entries through validated cleaning pipelines.

### Step 3: Exploratory Data Analysis (EDA)
*   **Trend Analysis**: Trace price levels over time and compute compound annual growth rates (CAGR).
*   **Stationarity & Returns**: Compute log returns to stabilize variance and remove unit roots. Test for stationarity using the Augmented Dickey-Fuller (ADF) test.
*   **Volatility Analysis**: Calculate rolling standard deviation (volatility) to identify periods of market instability and volatility clustering.

### Step 4: Change Point Modeling
*   Apply statistical change point detection models (e.g., CUSUM, Bayesian Change Point Detection, or Markov Switching models) to identify structural breaks in price levels or returns.
*   Segment the historical series into distinct regimes based on statistical changes in mean and variance.

### Step 5: Event-Impact Analysis
*   Overlay the identified change points with the compiled historical events dataset (`data/events.csv`).
*   Assess whether change points temporally align with specific geopolitical conflicts, OPEC decisions, or economic shocks.

### Step 6: Decision Support (Insight Generation)
*   Translate identified regimes and event impacts into actionable business implications.
*   Develop strategic recommendations for inventory management, risk mitigation, and pricing policies.

---

## 2. Time Series Properties and Modeling Choices

Time series data exhibits distinct statistical properties that dictate appropriate modeling techniques:

### A. Trend Analysis
*   **Property**: Brent crude oil prices show long-term upward and downward movements driven by global demand, industrialization, and inflation.
*   **Modeling Implications**: Non-zero trends violate the constant mean assumption of stationarity. I must address deterministic or stochastic trends (e.g., via differencing) to avoid spurious regression results when using models that assume stationary inputs.

### B. Stationarity
*   **Property**: A time series is stationary if its mean, variance, and autocovariance are constant over time. Price levels are typically non-stationary $I(1)$ processes (possessing a unit root).
*   **Testing**: I check this using the Augmented Dickey-Fuller (ADF) test.
*   **Modeling Implications**: If the null hypothesis of a unit root cannot be rejected, I must analyze the first differences (or log returns) of the series, which are typically stationary $I(0)$ and suitable for statistical inference and autoregressive modeling.

### C. Volatility Patterns
*   **Property**: Volatility is not constant; instead, high-volatility days cluster together, and low-volatility days cluster together. This is known as *autoregressive conditional heteroskedasticity* (volatility clustering).
*   **Modeling Implications**: Single-parameter variance assumptions are inadequate. I must ensure models account for dynamic variance (e.g., using rolling windows or GARCH models) to represent the actual uncertainty in prices.

---

## 3. Change Point Models: Purpose and Outputs

### Purpose
Change point detection (CPD) identifies times when the underlying probability distribution of a time series changes. In oil prices, CPD helps isolate structural breaks (e.g., sudden shifts in supply/demand dynamics) from ordinary, high-frequency market noise.

### Expected Outputs
1.  **Change Point Dates**: Estimates of when the structural breaks occurred, often expressed with posterior probabilities in Bayesian formulations.
2.  **Regime Parameters**: Shifted parameters (e.g., new mean return $\mu$ and volatility $\sigma$) characterizing the behavior of the price series within each isolated period.
3.  **Regime Segments**: A partition of the time series into homogeneous epochs.

### Limitations of Change Point Models
*   **Detection Lag**: Online detection algorithms exhibit delay in identifying a change point because they require subsequent data to confirm a structural shift.
*   **Sensitivity to Outliers**: Extreme single-day shocks (e.g., temporary short squeezes) may be misidentified as permanent regime changes.
*   **Model Specification & Prior Over-fitting**: Results depend heavily on chosen parameters, window sizes, or prior probability distributions in Bayesian models.

---

## 4. Assumptions and Limitations of the Analysis

### Critical Concept: Correlation vs. Causation

> [!WARNING]
> **Identifying a statistical correlation in time does NOT prove causal impact.**
>
> If a change point in Brent oil prices is detected on the same day as an OPEC production decision, I have identified a **temporal correlation**. I cannot immediately conclude that the OPEC decision *caused* the price change. 
> 
> To prove causality, I would need:
> 1.  **Counterfactual Estimation**: Establishing what the oil price would have been in the absence of the OPEC decision (e.g., using synthetic control groups or structural vector autoregressions).
> 2.  **Control of Confounding Variables**: Accounting for concurrent global factors (e.g., a simultaneous slowdown in Chinese manufacturing or USD exchange rate moves).
> 
> Hence, my analysis overlays event data as **temporal matches** and provides *suggestive evidence* of causal influence rather than absolute mathematical proof of causation.

### Additional Assumptions & Limitations
*   **Data Completeness**: I assume the daily closing price represents the market equilibrium, ignoring intra-day volatility and liquidity constraints.
*   **Stationary Regimes**: I assume that between change points, the data generating process remains stationary, which is a simplification of real-world oil market dynamics.
*   **Event Attribution**: The historical CSV lists discrete dates for events, but geopolitical tensions often build up gradually, meaning market expectations may price in events *before* their official start dates.
