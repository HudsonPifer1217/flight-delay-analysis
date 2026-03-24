# Predictors of U.S. Domestic Flight Delays (2020–2025)

## Background and Research Question

At some point, most people have been frustrated by a flight delay — missing a connection, arriving late to an important event, or simply waiting in an airport with no information. In 2023 alone, over 3 million passengers flew daily in the United States according to the FAA. Many experience delays; whether large or small, these create real costs for both passengers and airlines in time, resources, and satisfaction.

People commonly blame weather, airlines, or time of year for delays. But assuming a single factor is always to blame is often naive — the aviation network is a tightly coupled system where disruptions propagate.

This leads to the core research question:

> **What factors most strongly influence the probability and severity of flight delays in the U.S., and how do these effects vary across airports, airlines, and seasons?**

Answering this question provides actionable insight into the systemic forces driving delays for both consumers and airline operations.

### Hypotheses

- **H1:** Weather significantly increases the probability of flight delay, but its impact is disproportionately concentrated in severe delays rather than mild delays.
- **H2:** Taxi-out time (used as a proxy for airport congestion) has a stronger independent effect on delay probability than seasonal variation alone.
- **H3:** The effect of departure hour on delay probability is amplified in summer relative to winter.
- **H4:** After controlling for operational factors such as taxi-out time and departure hour, airline identity remains a statistically significant predictor of delay probability.
- **H5:** Weather-related delay severity is greater at smaller regional airports than at major hub airports, reflecting geographic and infrastructure heterogeneity.

*Note: this analysis focuses on explaining variation in delay probability and severity using statistical modeling rather than purely predictive machine learning.*


## Data and Methodology

This analysis uses the Bureau of Transportation Statistics (BTS) Airline On-Time Performance dataset from January 2020 through November 2025. After cleaning, the dataset contains approximately **36.3 million domestic flights**.

Airport latitude and longitude data were merged from the OpenFlights `airports-extended` dataset to support geographic visualization.

### Data Cleaning

The original dataset consisted of 71 monthly CSV files totaling approximately 17 GB. These were combined into a single master dataset using DuckDB, then converted into a cleaned Parquet file for querying and modeling.

Key steps:
- Cancelled and diverted flights were removed.
- Flights involving Puerto Rico (PR), U.S. Virgin Islands (VI), and a nonstandard airport code (TT) were removed.
- A focused subset of operational and delay-related variables was selected from the 100+ column raw dataset.
- Airport longitude and latitude data were joined from the OpenFlights `airports-extended` dataset for geographic visualization.

A flight was defined as "delayed" if either the Arrival Delay or Departure Delay exceeded 15 minutes — consistent with the FAA's official on-time threshold. Under this definition, **8,023,000 out of 36,367,047 flights were delayed** (22.1%).

Delay severity was categorized as follows:

| Category | Threshold |
|----------|-----------|
| On-time | ≤ 15 min |
| Mild | 16 – 60 min |
| Moderate | 61 – 180 min |
| Severe | > 180 min |


## Exploratory Data Analysis

### Distribution of Delays

The distribution of departure delays is highly right-skewed and zero-inflated. Most flights depart on time or with minimal delay, while a small fraction experience extremely long delays. Log-scaled histograms confirm a heavy-tail structure.

![Delay Distribution](../visuals/DistrOfDelays.png)

This justifies the choice to model delay as a binary outcome and severity category rather than a normally distributed continuous variable.

### Seasonality

A chi-square test strongly rejects independence between month and delay status (*p* < 0.001), but the effect size is modest (Cramér's V = 0.082).

Delay rates peak in summer months (June and July ≈ 28–29%) and are lowest in early fall (September ≈ 18%). Seasonality exists but is not overwhelmingly strong on its own.

### Airline and Airport Variation

Airline identity shows statistically significant variation in delay probability (*p* < 0.001, Cramér's V ≈ 0.093). Airport-level variation is also statistically significant but slightly weaker (*p* < 0.001, Cramér's V ≈ 0.069).

This suggests airline operational practices contribute more to cross-flight variation than geographic location alone.


## Deep Dive: The Impact of Weather

Weather-related delays are rare, occurring in approximately 1% of all flights. Across all flights, the average weather delay is just 4.18 minutes. However, when a flight does experience a weather delay, the distribution is strongly right-skewed: the median weather delay jumps to approximately 34 minutes, and the mean to 70 minutes.

![Distribution of Weather Delays (Conditional on Weather Occurring)](../visuals/DistrWeatherDelayWhenWeather.png)

To understand where severe delays happen, we can map average weather delay severity (conditional on weather occurring) across the U.S.

- [Interactive Weather Delay Map](../visuals/WeatherDelayMap.html)

As the map illustrates, weather impact is highly heterogeneous. The darkest red clusters — indicating the highest average weather delay severity — are not at massive coastal hubs, but rather at smaller regional airports in mountainous and snow-prone regions (e.g., SUN, GTF, ASE). This suggests that local infrastructure constraints and geographic conditions heavily mediate how disruptive a weather event becomes.

While geography dictates *where* severe delays happen, seasonality dictates *when*. A chi-square test confirms that weather delay frequency varies by month (*p* < 0.001, Cramér's V = 0.042), peaking in summer. However, a Kruskal-Wallis test reveals that the median *severity* of those delays does not differ significantly across months (*p* = 0.535). To investigate this interaction further, an animated month-by-month map tracks hotspots over time.

- [Animated Monthly Weather Delay Map](../visuals/WeatherDelayAnimationMap.html)

The animation reveals two distinct temporal patterns:

- During **winter months**, weather delays are widespread, with severity heavily concentrated in the Mountain West and Pacific Northwest.
- During **summer months**, significant delay hotspots shift primarily to the East Coast.

Ultimately, summer brings more frequent weather disruptions to the network, but the severity of a weather delay — once it occurs — is relatively constant year-round and highly dependent on local airport geography. Mild delays are primarily operational, whereas weather contributes meaningfully to severe delays. This partially supports H1.


## Multivariate Modeling and Interactions

A logistic regression model was fit to estimate the probability of delay using operational and seasonal variables. To account for the heavy class imbalance inherent in flight delays (where the vast majority of flights are on-time), a balanced class weight parameter was applied. This ensures the model does not artificially inflate accuracy by defaulting to predicting every flight as "on-time."

### Model Performance and Evaluation

The model achieved an overall accuracy of 64.9% and an ROC-AUC score of 0.688.

![ROC Curve](../visuals/ROCCurve.png)

An AUC of 0.688 demonstrates that the model performs significantly better than random chance at identifying delayed flights based purely on operational and seasonal metadata — indicating a moderate and statistically robust ability to distinguish between classes.

Because the model was balanced, it successfully captured 61.4% of all actual delays (Recall = 0.614), a significant improvement over standard baseline models. The precision of 33.5% for delayed flights reflects the inherent volatility of airline operations: the model effectively identifies flights with high-risk operational profiles, even if operational buffers occasionally allow some of those high-risk flights to arrive on time. This confirms the model functions as an **explanatory tool** that identifies systemic delay pressures rather than a strict predictive engine.

### Key Drivers of Delay

To understand the driving factors, we extracted the coefficients from the balanced logistic regression model. Because numeric variables were standardized, coefficients represent the relative impact each feature has on the log-odds of a flight being delayed.

![Top 20 Feature Coefficients](../visuals/Feature_Importance.png)

Interestingly, while operational factors like taxi-out time are consistent systemic pressures, the most extreme statistical drivers of delay log-odds are specific origin airports.

- **Geographic extremes:** The top 20 features are dominated by small, remote regional airports rather than major coastal hubs. For instance, originating from BET (Bethel, AK) or TYR (Tyler, TX) dramatically increases the log-odds of delay, while originating from SLN (Salina, KS) or HIB (Hibbing, MN) strongly decreases them.
- **Supporting regional heterogeneity:** This finding aligns with the earlier geographic weather analysis. At massive hubs, delays are a product of high-volume congestion; at small regional airports, local infrastructure, specific weather patterns, and scheduling quirks create extreme binary outcomes — flights are either highly prone to disruption or strictly buffered against it.


## Interaction Effects

To formally test the remaining hypotheses, interaction terms were evaluated using logistic regression in statsmodels. This allows an assessment of whether the relationships between variables change depending on context.

- **Month × Departure Hour (H3):** The effect of departure hour is amplified in summer months. In July, each additional hour increases delay odds by approximately 12%, compared to ~7% at baseline. This supports H3 and demonstrates seasonal amplification of delay accumulation.

- **Weather × Airport Type (H5):** An interaction between weather effects (`WeatherPresent`) and airport size (`LargeHub`) was evaluated. The model confirmed a massive main effect for weather presence (coefficient = 6.2234, *p* < 0.001), but the interaction term `WeatherPresent:LargeHub` yielded *p* = 0.296 — well above the 0.05 significance threshold. Thus, H5 is not strongly supported in terms of binary delay probability, although severity heterogeneity exists descriptively in the geographic maps.

### Relative Predictor Strengths

Synthesizing EDA effect sizes and final regression coefficients:

| Factor | Relative Strength |
|--------|-------------------|
| Origin Airport | Very strong (extremes at small regional airports) |
| Departure Hour | Strong |
| Taxi-out Time | Strong |
| Airline | Moderate |
| Month / Seasonality | Small–moderate |
| Weather (probability) | Strong for severe delays; weak for mild delays |

Ultimately, while severe weather events create the most disruptive individual delays, day-to-day operational congestion (taxi-out) and network cascading (departure timing) remain the most consistent systemic predictors of delay probability.


## Conclusions

This analysis set out to determine the true drivers of domestic flight delays, moving past the common assumption that bad weather is the primary culprit. The data reveals a clear divide between what causes a flight to be delayed in the first place, and what causes that delay to become severe.

### Operational Strain over Weather (H1 & H2)

While weather attracts the most public blame, it is surprisingly rare — affecting only about 1% of flights. However, when it does occur, it is a massive driver of severe delays (H1 supported). For day-to-day flying, airport congestion — measured through taxi-out time — is a much stronger and more consistent predictor of a flight being delayed than seasonality or weather (H2 supported).

### The Cascading Effect of Time (H3)

The later in the day a flight departs, the higher the probability of delay. As hypothesized, this compounding effect is significantly worse in summer months — tight turnaround schedules break down when the network is at peak capacity (H3 supported).

### Airlines Matter (H4)

Even holding airport congestion, time of day, and seasonality constant, airline identity remains a statistically significant predictor of delay. This proves that an airline's internal operational practices and scheduling buffers directly impact passenger experience (H4 supported).

### Regional Wildcards (H5)

The most surprising finding came from the logistic regression model, which identified specific origin airports as the most extreme mathematical drivers of delay probability. Interaction testing showed that weather does not fundamentally change the *probability* of a delay differently between large hubs and small airports — but the descriptive maps confirmed that smaller, geographically constrained airports suffer much higher *severity* when weather strikes (H5 partially supported).

**In short:** The U.S. aviation network is a highly sensitive operational system. While severe weather creates the most disruptive individual spikes in delay time, your odds of being delayed on any given flight are fundamentally driven by **where you are flying from**, **how long you sit on the tarmac**, and **how late in the day you depart**.


## Limitations

1. **Observational data.** The dataset is observational, which prevents establishing strict causal relationships due to the interconnectedness of airline networks.

2. **Self-reported weather attribution.** The "weather delay" metric is an attribution made by airlines after the fact. It is their internal categorization of the delay — not a direct meteorological measurement like wind speed or precipitation.

3. **Explanatory, not predictive.** The logistic regression functions as an explanatory tool. Due to the inherent volatility of daily airline operations, the model can flag flights with high-risk profiles, but predicting the outcome of a single flight with high precision is not feasible with this feature set.


## Sources

- Bureau of Transportation Statistics — Airline On-Time Performance Data: https://www.transtats.bts.gov/DL_SelectFields.aspx
- FAA Air Traffic By The Numbers: https://www.faa.gov/air_traffic/by_the_numbers
- OpenFlights Airport Database: https://openflights.org/data.html
