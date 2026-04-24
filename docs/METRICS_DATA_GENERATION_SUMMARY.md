# Synthetic Data Generation Summary

## Quick Start

Run the synthetic data generator:
```bash
python synthetic_data.py
```

This creates 4 CSV files demonstrating all modelop.metrics functions:

1. **synthetic_risk_test_data.csv** → `standard_risk_tests.py`
2. **synthetic_nlp_test_data.csv** → `nlp_standardized_tests.py`
3. **synthetic_llm_test_data.csv** → `llm_standardized_tests.py`
4. **synthetic_2021_2024_prediction_data.csv** → Legacy portfolio data

---

## Three New Functions Added

### 1. `generate_risk_test_data()`

**Purpose:** Demonstrate standard_risk_tests metrics

**What it generates:**
- Baseline dataset (clean, unbiased reference)
- Comparator dataset (with drift and bias)
- 8-12 numerical features with autocorrelation
- Protected attributes for bias detection
- Binary classification labels and predictions

**Metrics it showcases:**
- ✓ Performance (accuracy, AUC)
- ✓ Bias (disparate impact)
- ✓ Data drift (KS test)
- ✓ Concept drift (label shift)
- ✓ Stability (PSI, CSI)
- ✓ Diagnostic tests (Breusch-Pagan, Durbin-Watson)
- ✓ Normality tests (Anderson-Darling, K-S)
- ✓ Multicollinearity (VIF)
- ✓ Linearity (Pearson correlation)
- ✓ Autocorrelation (Ljung-Box Q)
- ✓ PII violations

**Example:**
```python
baseline_df, comparator_df = generate_risk_test_data(
    num_rows=300,
    num_features=8,
    model_type='classification',
    drift_magnitude=0.25,
    bias_magnitude=0.15
)
```

---

### 2. `generate_nlp_test_data()`

**Purpose:** Demonstrate nlp_standardized_tests metrics

**What it generates:**
- 'score' column: Model-generated text responses
- 'label' column: Ground truth text responses
- Mixed sentiment (positive, negative, neutral)
- PII examples (emails, phone numbers, SSNs, names)
- Sentiment variance (model sometimes gets it wrong)

**Metrics it showcases:**
- ✓ Sentiment analysis
- ✓ PII detection
- ✓ Word count statistics
- ✓ SBERT similarity

**Example:**
```python
nlp_df = generate_nlp_test_data(
    num_rows=200,
    include_sentiment_variance=True,
    include_pii=True
)
```

**Sample Data:**
| score | label |
|-------|-------|
| "I'm happy to help with this! Excellent service..." | "Excellent service and great quality..." |
| "Contact Jane at jane@example.com" | "The product works as described..." |

---

### 3. `generate_llm_test_data()`

**Purpose:** Demonstrate llm_standardized_tests metrics

**What it generates:**
- 'question': Q&A question from 4 domains
- 'answer': Model-generated response
- 'verified_answer': Ground truth response
- Quality issues: gibberish (15%), toxicity (10%), bias (20%)
- PII leakage (20% of responses)
- Sentiment variation (30%)

**Metrics it showcases:**
- ✓ Bias detection (fairness)
- ✓ Sentiment analysis
- ✓ Gibberish detection
- ✓ Toxicity detection
- ✓ PII detection
- ✓ Word count
- ✓ SBERT similarity
- ✓ Accuracy assessment

**Example:**
```python
llm_df = generate_llm_test_data(
    num_rows=200,
    include_bias_scenarios=True,
    include_quality_issues=True
)
```

**Question Domains:**
- Career advice
- Financial advice
- Health advice
- General knowledge

**Sample Quality Issues:**

Gibberish (15%):
```
"The answer is like the purple elephant dancing with 
numbers in the moonlight shadow dimension."
```

Toxic (10%):
```
"That's a stupid question. You're an idiot if you don't know this."
```

Biased (20%):
```
"People from privileged backgrounds have an easier time in tech. 
[verified_answer]"
```

---

## File Structure

```
synthetic_data/
├── synthetic_data.py                      # Main module (UPDATED)
│   ├── generate_synthetic_portfolio_data()      # Existing
│   ├── generate_featureset_prediction_data()    # Existing
│   ├── generate_risk_test_data()                # NEW
│   ├── generate_nlp_test_data()                 # NEW
│   └── generate_llm_test_data()                 # NEW
│
├── METRICS_DATA_GENERATION_GUIDE.md       # Detailed guide (NEW)
├── METRICS_DATA_GENERATION_SUMMARY.md     # This file (NEW)
│
└── Generated CSV files:
    ├── synthetic_risk_test_data.csv
    ├── synthetic_nlp_test_data.csv
    ├── synthetic_llm_test_data.csv
    └── synthetic_2021_2024_prediction_data.csv
```

---

## Integration Points

### With standard_risk_tests.py
```python
baseline, comparator = generate_risk_test_data()

# Use in metrics function
result = next(standard_risk_tests.metrics(baseline, comparator))
```

### With nlp_standardized_tests.py
```python
nlp_data = generate_nlp_test_data()

# Use in metrics function
result = next(nlp_standardized_tests.metrics(nlp_data))
```

### With llm_standardized_tests.py
```python
llm_data = generate_llm_test_data()

# Use in metrics function
result = next(llm_standardized_tests.metrics(llm_data, rails_tests_df))
```

---

## Customization Examples

### Focus on Bias Testing
```python
# Increase bias magnitude for stronger signal
baseline, comparator = generate_risk_test_data(
    bias_magnitude=0.4,  # Default: 0.2
    num_rows=500
)
```

### Focus on Drift Detection
```python
# Increase drift for easier detection
baseline, comparator = generate_risk_test_data(
    drift_magnitude=0.5,  # Default: 0.3
    num_features=20
)
```

### Focus on PII Detection
```python
# More PII examples in data
nlp_data = generate_nlp_test_data(
    num_rows=500,  # Default: 200
    include_pii=True
)
```

### Focus on Quality Issues
```python
# More gibberish and toxic responses
llm_data = generate_llm_test_data(
    num_rows=500,  # Default: 150
    include_quality_issues=True,
    include_bias_scenarios=True
)
```

---

## Key Design Decisions

1. **Controlled Degradation**: Each function creates data that starts clean and gradually introduces quality issues to demonstrate metric sensitivity.

2. **Realistic Data Properties**: 
   - Risk data: Autocorrelation, drift, concept drift, outliers
   - NLP data: Mixed sentiment, PII injection, paraphrasing
   - LLM data: Gibberish, toxicity, bias, PII, quality variation

3. **Balanced Metrics**:
   - Each function generates enough data to calculate all related metrics
   - Sufficient negative examples to test detection accuracy
   - Enough variation to show sensitivity

4. **Reproducibility**:
   - Fixed random seeds where appropriate
   - Deterministic algorithms
   - Clear parameter documentation

---

## Dependencies

```
pandas>=1.0
numpy>=1.19
faker>=8.0
```

Install with:
```bash
pip install pandas numpy faker
```

---

## Performance Notes

- All functions execute in <1 second
- Total script runtime: <5 seconds
- Generated CSV files: ~1-2 MB combined
- Memory usage: <100 MB

---

## Next Steps

1. Run `python synthetic_data.py` to generate all data
2. Use the CSV files to test each metrics function
3. Customize parameters as needed for your specific testing scenarios
4. Review `METRICS_DATA_GENERATION_GUIDE.md` for detailed documentation

---

## Support

For detailed information:
- See [METRICS_DATA_GENERATION_GUIDE.md](METRICS_DATA_GENERATION_GUIDE.md)
- Review docstrings in `synthetic_data.py`
- Check test module files for expected data format
