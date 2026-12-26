# 🌙 ZIPPTO NIGHT OWL
## Business Intelligence & Night Delivery Analytics

**India AI Open | Round 2 | Data Analyst Project**

[Live Dashboard](https://zippto-night-owl-2ksrqcjtfcubzpwtal9iym.streamlit.app/) | [GitHub Repository](https://github.com/niraliverma4-maker/zippto-night-owl)

---

## 1. Project Overview

Zippto Night Owl is a business intelligence and data analytics project designed to evaluate night-time food delivery performance across four Indian cities.

The project analyzes order behavior, delivery performance, customer retention, refunds, contribution margins, and a free-delivery experiment.

The objective is to determine whether night-time delivery operations are commercially viable and identify opportunities for operational improvement.

## 2. Business Objectives

- Analyze night versus day order performance.
- Measure revenue and net GMV across cities.
- Evaluate on-time delivery performance.
- Calculate contribution margin per order.
- Understand night customer retention.
- Evaluate the impact of free delivery.
- Identify cities requiring operational improvements.

## 3. Dataset Description

The project uses:

- `orders.csv` — Raw order transactions.
- `customers.csv` — Customer information.
- `stores.csv` — Store information.
- `riders.csv` — Rider information.
- `experiment_assignment.csv` — Experiment groups.
- `cost_sheet.json` — Business cost definitions.
- `cost_rider_by_hour.csv` — Rider costs by hour.
- `questions.md` — Twelve business questions.

## 4. Data Cleaning and Preparation

The data cleaning pipeline includes:

1. Timestamp conversion to Indian Standard Time (IST).
2. Standardization of city names.
3. Duplicate order identification and removal.
4. Order ID conflict validation.
5. Test order exclusion.
6. Separation of delivered, refunded and cancelled orders.
7. Night/day classification.
8. Launch-period identification.
9. Linking refund records with original orders.

**Business definitions:**

- Night: Orders placed between 00:00 and 04:00 IST.
- Day: All other orders.
- Launch date: 28 September 2026, 00:00 IST.
- Analysis uses cleaned data and delivered orders, with refunds treated separately.

## 5. Answers to the 12 Business Questions

| No. | Business Question | Answer |
|---|---|---|
| 1 | Total cleaned delivered orders | **316,981** |
| 2 | Highest net GMV city | **Bengaluru — ₹3,21,23,771.74** |
| 3 | Night order share | **16.89%** |
| 4 | Night vs day average order value | **₹475.08 vs ₹575.30** |
| 5 | Night vs day on-time delivery | **80.31% vs 66.58%** |
| 6 | Night vs day contribution margin/order | **-₹21.52 vs ₹97.17** |
| 7 | Most negative night contribution margin city | **Hyderabad — -₹52.14/order** |
| 8 | Night repeat customer rate | **85.72%** |
| 9 | Night vs day refund rate | **2.72% vs 1.81%** |
| 10 | Duplicate order rows removed | **3,702** |
| 11 | Raw timestamps stamped in UTC | **102,224** |
| 12 | Free-delivery experiment lift | **+14.85%** |

### City-wise Net GMV Ranking

| Rank | City | Net GMV |
|---|---|---:|
| 1 | Bengaluru | ₹3,21,23,771.74 |
| 2 | Mumbai | ₹2,91,64,027.49 |
| 3 | Gurugram | ₹1,70,17,372.66 |
| 4 | Hyderabad | ₹1,68,15,852.52 |

### Experiment Results

| Experiment Group | Assigned Users | Night Orders | Orders/User |
|---|---:|---:|---:|
| Free Delivery | 21,098 | 15,754 | 0.7467 |
| Control | 20,902 | 13,589 | 0.6501 |

**Percentage lift: +14.85%**

Calculation: (0.7467 / 0.6501 - 1) × 100.

## 6. Key Business Insights

### Revenue and Order Behavior
Night orders contribute 16.89% of delivered orders since launch. Night average order value is lower than day average order value.

### Delivery Performance
Night delivery on-time performance is 80.31%, compared with 66.58% during the day.

### Customer Retention
The night repeat customer rate is 85.72%, indicating strong repeat purchasing among customers who placed night orders.

### Profitability
Night contribution margin is negative at ₹21.52 per order, while day contribution margin is positive at ₹97.17.

Hyderabad has the most negative night contribution margin per order.

### Experiment
The free-delivery group generated 14.85% more night orders per assigned user than the control group.

## 7. Technology Stack

- Python
- Pandas
- Streamlit
- Plotly
- Git and GitHub
- PowerShell
- CSV and JSON

## 8. Project Structure

```text
zippto-night-owl/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── orders.csv
│   ├── customers.csv
│   ├── stores.csv
│   ├── riders.csv
│   ├── questions.md
│   └── processed/
│
├── notebooks/
│   ├── clean_data.py
│   ├── analysis.py
│   ├── link_refunds.py
│   ├── audit_duplicates.py
│   ├── audit_order_ids.py
│   ├── inspect_data.py
│   └── profile_orders.py
│
├── reports/
│   ├── business_answers.csv
│   ├── experiment_summary.csv
│   ├── net_gmv_by_city.csv
│   └── night_contribution_by_city.csv
│
├── requirements.txt
└── README.md
```

## 9. How to Run the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run data cleaning:

```bash
python notebooks/clean_data.py
```

Run business analysis:

```bash
python notebooks/analysis.py
```

Launch the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## 10. Interactive Dashboard

The dashboard includes:

- Business Overview
- Night vs Day Analysis
- City Performance
- Customer Retention
- Free Delivery Experiment
- Interactive city and period filters

**Live Dashboard:** [Add your deployed Streamlit URL here]

## 11. Conclusion

The analysis demonstrates that night-time delivery has strong customer repeat behavior and better on-time performance than day delivery, but its contribution margin remains negative.

The free-delivery experiment shows a positive lift in night orders per assigned user.

The business should investigate night operating costs, city-level profitability, and targeted delivery incentives before expanding night operations.

---

**Project:** Zippto Night Owl  
**Category:** Business Intelligence & Data Analytics  
**Program:** India AI Open — Round 2  
**Tools:** Python, Pandas, Plotly, Streamlit and GitHub
