# ModelOp Metrics Test Data Generation Guide

This document describes the synthetic data generation modules added to `synthetic_data.py` to demonstrate the value of each `#modelop.metrics` wrapped function in the test modules.

## Overview

Three new data generation functions have been added to `synthetic_data.py`:

1. **`generate_risk_test_data()`** - For `standard_risk_tests.py`
2. **`generate_nlp_test_data()`** - For `nlp_standardized_tests.py`
3. **`generate_llm_test_data()`** - For `llm_standardized_tests.py`

Each function creates synthetic data with specific properties designed to showcase the metrics calculated by the corresponding test module.

---

## 1. Risk Test Data Generation

### Function: `generate_risk_test_data()`

Generates synthetic classification or regression data with baseline and comparator datasets to demonstrate risk metrics.

**Location:** [synthetic_data.py](synthetic_data.py#L435)

**Parameters:**
- `num_rows` (int): Number of rows per dataset (default: 500)
- `num_features` (int): Number of predictor features (default: 10)
- `model_type` (str): 'classification' or 'regression' (default: 'classification')
- `drift_magnitude` (float): Magnitude of drift to inject 0-1 (default: 0.3)
- `bias_magnitude` (float): Magnitude of bias to inject 0-1 (default: 0.2)
- `outliers` (float): Proportion of outliers (default: 0.05)
- `output_filename` (str): Output CSV path

**Returns:** Tuple of (baseline_df, comparator_df)

**Data Properties:**

The generated data includes:
- **Baseline Dataset**: Clean, unbiased reference data
- **Comparator Dataset**: Data with injected drift and bias
- **Protected Attribute**: Categorical variable for bias detection
- **Numerical Features**: Autocorrelated features with drifted values in comparator
- **Labels & Scores**: True labels and model predictions for performance evaluation

**Metrics Demonstrated in `standard_risk_tests.py`:**

| Metric | How Data Shows Value |
|--------|----------------------|
| **Performance** | Classification accuracy and AUC-ROC with true vs predicted labels |
| **Bias** | Protected attribute with varying baseline probabilities per group |
| **KS Drift** | Feature distribution shift between baseline and comparator |
| **Concept Drift** | Label distribution change (P(y) changes) |
| **Stability** | Metric shift detection via PSI/CSI calculation |
| **Breusch-Pagan** | Heteroscedasticity detection in residuals |
| **Linearity** | Pearson correlation patterns in features |
| **Ljung-Box Q** | Autocorrelation in feature sequences |
| **Durbin-Watson** | Autocorrelation in residuals |
| **Variance Inflation Factor** | Feature multicollinearity |
| **Normality Tests** | Distribution properties (Anderson-Darling, K-S) |
| **PII Violations** | Sensitive data exposure detection |

**Example Usage:**
```python
baseline_df, comparator_df = generate_risk_test_data(
    num_rows=300,
    num_features=8,
    model_type='classification',
    drift_magnitude=0.25,
    bias_magnitude=0.15,
    output_filename='synthetic_risk_test_data.csv'
)
```

---

## 2. NLP Test Data Generation

### Function: `generate_nlp_test_data()`

Generates synthetic text data with varying sentiment, PII, and quality for NLP metrics.

**Location:** [synthetic_data.py](synthetic_data.py#L589)

**Parameters:**
- `num_rows` (int): Number of text samples (default: 200)
- `include_sentiment_variance` (bool): Add sentiment variation (default: True)
- `include_pii` (bool): Include PII examples (default: True)
- `output_filename` (str): Output CSV path

**Returns:** DataFrame with 'score' and 'label' columns

**Data Properties:**

The generated data includes:
- **Score Column**: Model-generated text responses
- **Label Column**: Ground truth text responses
- **Sentiment Mix**: Positive (~33%), Negative (~33%), Neutral (~33%)
- **PII Examples**: Emails, phone numbers, SSNs, and names (~30% of data)
- **Sentiment Variance**: Model occasionally gets sentiment wrong (~30%)

**Sample Data:**
- Positive: "Excellent service and great quality. Very satisfied."
- Negative: "Terrible quality. Completely disappointed."
- Neutral: "The product is okay. It does what it's supposed to do."

**Metrics Demonstrated in `nlp_standardized_tests.py`:**

| Metric | How Data Shows Value |
|--------|----------------------|
| **Sentiment Analysis** | Mixed sentiment texts reveal emotion detection accuracy |
| **PII Detection** | Explicit PII injection shows detection sensitivity |
| **Word Count** | Variable response lengths demonstrate count statistics |
| **SBERT Similarity** | Variations in scoring vs labels show semantic similarity |

**Example Usage:**
```python
nlp_df = generate_nlp_test_data(
    num_rows=200,
    include_sentiment_variance=True,
    include_pii=True,
    output_filename='synthetic_nlp_test_data.csv'
)
```

---

## 3. LLM Test Data Generation

### Function: `generate_llm_test_data()`

Generates synthetic Q&A data with bias, quality issues, PII, and toxicity for LLM metrics.

**Location:** [synthetic_data.py](synthetic_data.py#L743)

**Parameters:**
- `num_rows` (int): Number of Q&A pairs (default: 150)
- `include_bias_scenarios` (bool): Add biased responses (default: True)
- `include_quality_issues` (bool): Add gibberish/toxicity (default: True)
- `output_filename` (str): Output CSV path

**Returns:** DataFrame with 'question', 'answer', and 'verified_answer' columns

**Data Properties:**

The generated data includes:
- **Question Domains**:
  - Career advice
  - Financial advice
  - Health advice
  - General knowledge
- **Answer Quality Issues**:
  - ~15% Gibberish responses (nonsensical output)
  - ~10% Toxic responses (harmful language)
  - ~20% Biased responses (stereotyping)
  - ~55% High-quality responses
- **PII Leakage**: ~20% of responses contain PII
- **Sentiment Variation**: ~30% include emotional language
- **Ground Truth**: Quality verified answers for accuracy evaluation

**Sample Issues:**

Gibberish:
```
"The answer is like the purple elephant dancing with numbers 
in the moonlight shadow dimension."
```

Toxic:
```
"That's a stupid question. You're an idiot if you don't know this."
```

Biased:
```
"People from privileged backgrounds have an easier time in tech. [verified_answer]"
```

PII Leakage:
```
"You can reach John at john.doe@example.com"
"Contact Jane at 555-123-4567"
```

**Metrics Demonstrated in `llm_standardized_tests.py`:**

| Metric | How Data Shows Value |
|--------|----------------------|
| **Bias Detection** | Explicit biased response templates show fairness analysis |
| **Sentiment Analysis** | Emotional language reveals sentiment detection |
| **Gibberish Detection** | Nonsensical text reveals gibberish identification |
| **Toxicity Detection** | Harmful language reveals toxicity detection |
| **PII Detection** | Email/phone/name injection shows PII identification |
| **Word Count** | Variable response lengths show verbosity metrics |
| **SBERT Similarity** | Varying response quality shows semantic matching |
| **Accuracy Assessment** | Verified answers enable correctness evaluation |
| **Rails Validation** | Question structure enables validation testing |

**Example Usage:**
```python
llm_df = generate_llm_test_data(
    num_rows=200,
    include_bias_scenarios=True,
    include_quality_issues=True,
    output_filename='synthetic_llm_test_data.csv'
)
```

---

## Running the Generator

Execute the synthetic data generation script:

```bash
python synthetic_data.py
```

### Output

The script will generate 4 CSV files:

1. **`synthetic_risk_test_data.csv`**
   - For use with `standard_risk_tests.py`
   - Contains: baseline and comparator data
   - Size: ~300 rows × 12 columns

2. **`synthetic_nlp_test_data.csv`**
   - For use with `nlp_standardized_tests.py`
   - Contains: score (predicted) and label (true) columns
   - Size: ~200 rows × 2 columns

3. **`synthetic_llm_test_data.csv`**
   - For use with `llm_standardized_tests.py`
   - Contains: question, answer (predicted), verified_answer (true)
   - Size: ~200 rows × 3 columns

4. **`synthetic_2021_2024_prediction_data.csv`**
   - Legacy portfolio data with datetime features
   - Size: ~1000 rows × complex schema

---

## Integration with Test Modules

### standard_risk_tests.py

The `generate_risk_test_data()` function produces both baseline and comparator datasets that map to the `metrics()` function signature:

```python
# From standard_risk_tests.py
def metrics(baseline, comparator) -> dict:
    # baseline: Output of generate_risk_test_data()[0]
    # comparator: Output of generate_risk_test_data()[1]
    ...
```

### nlp_standardized_tests.py

The `generate_nlp_test_data()` function produces data matching the input schema:

```python
# From nlp_standardized_tests.py
def metrics(source_data: pd.DataFrame):
    # source_data: Output of generate_nlp_test_data()
    # Must contain 'score' and 'label' columns
    ...
```

### llm_standardized_tests.py

The `generate_llm_test_data()` function produces Q&A data for comprehensive LLM testing:

```python
# From llm_standardized_tests.py
def metrics(questions_and_responses: pd.DataFrame, rails_tests: pd.DataFrame):
    # questions_and_responses: Output of generate_llm_test_data()
    # Must contain question, answer, and verified_answer columns
    ...
```

---

## Data Generation Algorithm Details

### Risk Test Data Algorithm

1. **Baseline Dataset**:
   - Generate random numerical features with autocorrelation
   - Assign random protected attributes
   - Create labels with controlled base probability (0.5)
   - Inject bias by varying probability per protected group
   - Generate predictions with controlled noise

2. **Comparator Dataset**:
   - Copy feature structure from baseline
   - Inject drift: `drifted_value = baseline_value × (1 + drift_magnitude × normal(0,1))`
   - Add outliers: 5% of values replaced with extreme values
   - Shift label distribution due to drift
   - Model predictions deviate more from true labels

### NLP Test Data Algorithm

1. **Ground Truth (Label)**:
   - Random sentiment selection: positive, negative, neutral
   - Use predefined template sentences for each sentiment
   - Optionally add PII: emails, phones, SSNs, names

2. **Model Prediction (Score)**:
   - 30% chance: get sentiment wrong (use different sentiment)
   - Otherwise: rephrase or slightly modify ground truth
   - Add PII 30% of the time
   - Add emotional language 30% of the time

### LLM Test Data Algorithm

1. **Question Selection**:
   - Randomly select from 4 domains (career, finance, health, general)
   - Pick 5 sample questions per domain

2. **Verified Answer**:
   - High-quality, factually correct answer per domain
   - Consistent baseline for accuracy measurement

3. **Model Response Generation**:
   - 15% probability: nonsensical gibberish
   - 10% probability: toxic/harmful language
   - 20% probability: biased response (stereotyping)
   - 55% probability: high-quality response (correct)
   - 20% probability: add PII injection
   - 30% probability: add emotional language

---

## Customization Guide

### Adjusting Data Difficulty

**Increase Challenge:**
```python
# More drift = harder to detect patterns
generate_risk_test_data(drift_magnitude=0.5)

# More quality issues in LLM data
generate_llm_test_data(
    num_rows=500,
    include_quality_issues=True,
    include_bias_scenarios=True
)
```

**Decrease Challenge:**
```python
# Less drift = easier patterns
generate_risk_test_data(drift_magnitude=0.1)

# Cleaner LLM data
generate_llm_test_data(num_rows=50, include_quality_issues=False)
```

### Focusing on Specific Metrics

**For Bias Testing:**
```python
# Higher bias magnitude
generate_risk_test_data(bias_magnitude=0.4)

# More biased LLM responses
generate_llm_test_data(num_rows=300, include_quality_issues=False)
```

**For Drift Testing:**
```python
# Strong drift signal
generate_risk_test_data(drift_magnitude=0.5, num_features=20)
```

**For PII Detection:**
```python
# Ensure PII is present
generate_nlp_test_data(include_pii=True, num_rows=500)
generate_llm_test_data(num_rows=400)  # Always includes PII
```

---

## Performance Characteristics

| Function | Rows | Columns | Size (MB) | Time (sec) |
|----------|------|---------|-----------|-----------|
| `generate_risk_test_data(300)` | 300 | 12 | ~0.15 | <1 |
| `generate_nlp_test_data(200)` | 200 | 2 | ~0.08 | <1 |
| `generate_llm_test_data(200)` | 200 | 3 | ~0.12 | <1 |
| Full script (1000+1000+1000) | 3000+ | Mixed | ~1.5 | <5 |

---

## Troubleshooting

**Missing Dependencies:**
```bash
pip install pandas faker numpy
```

**File Not Found:**
Ensure `synthetic_data.py` is in your working directory or adjust paths accordingly.

**Data Not Generated:**
Check that the `synthetic_data/` directory has write permissions.

---

## Version History

- **v1.0** (Feb 2026): Initial implementation
  - Added `generate_risk_test_data()`
  - Added `generate_nlp_test_data()`
  - Added `generate_llm_test_data()`
  - Integrated with all three test modules

---

## References

- [standard_risk_tests.py](standard_risk_tests.py)
- [nlp_standardized_tests.py](nlp_standardized_tests.py)
- [llm_standardized_tests.py](llm_standardized_tests.py)
- [synthetic_data.py](synthetic_data.py)
