# CLI Usage Guide: Synthetic Data Generation

## Overview

The enhanced `synthetic_data.py` script now provides a powerful command-line interface (CLI) for flexible control over synthetic data generation. Users can:

- **Enable/disable** specific data generators (risk, NLP, LLM, portfolio)
- **Customize** generation parameters for each data type
- **Specify custom schemas** as JSON dictionaries
- **Configure output** locations and filenames
- **Control verbosity** and logging levels

## Quick Start

### Generate All Data (Default)
```bash
python synthetic_data.py
```
Generates risk, NLP, and LLM test data with default parameters.

### Generate Specific Data Types
```bash
# Only risk test data
python synthetic_data.py --risk --no-nlp --no-llm

# Only NLP and LLM (skip risk)
python synthetic_data.py --no-risk --nlp --llm

# Include legacy portfolio data
python synthetic_data.py --portfolio
```

### Custom Output Directory
```bash
# Save all files to custom directory
python synthetic_data.py --output-dir ./my_data

# With verbose output to see details
python synthetic_data.py --output-dir ./my_data --verbose
```

## Command-Line Arguments

### Generation Control Flags

These boolean flags determine which data generators run:

```bash
# Enable/disable risk test data
python synthetic_data.py --risk        # Enable (default)
python synthetic_data.py --no-risk     # Disable

# Enable/disable NLP test data
python synthetic_data.py --nlp         # Enable (default)
python synthetic_data.py --no-nlp      # Disable

# Enable/disable LLM test data
python synthetic_data.py --llm         # Enable (default)
python synthetic_data.py --no-llm      # Disable

# Enable/disable portfolio data (legacy)
python synthetic_data.py --portfolio   # Enable (off by default)
```

### Risk Test Data Parameters

Customize risk data generation:

```bash
# Adjust number of rows (per dataset)
python synthetic_data.py --risk-rows 500

# Adjust number of features
python synthetic_data.py --risk-features 15

# Change model type
python synthetic_data.py --risk-model-type regression

# Adjust drift magnitude (0-1)
python synthetic_data.py --risk-drift 0.4

# Adjust bias magnitude (0-1)
python synthetic_data.py --risk-bias 0.25

# Adjust outlier proportion (0-1)
python synthetic_data.py --risk-outliers 0.10

# Combine multiple parameters
python synthetic_data.py \
  --risk-rows 400 \
  --risk-features 12 \
  --risk-drift 0.35 \
  --risk-bias 0.20
```

### NLP Test Data Parameters

Customize NLP data generation:

```bash
# Adjust number of text samples
python synthetic_data.py --nlp-rows 500

# Include/exclude sentiment variance
python synthetic_data.py --nlp-include-sentiment    # Enable (default)
python synthetic_data.py --nlp-no-sentiment         # Disable

# Include/exclude PII examples
python synthetic_data.py --nlp-include-pii  # Enable (default)
python synthetic_data.py --nlp-no-pii       # Disable

# Example: Generate NLP data without PII
python synthetic_data.py --nlp-rows 300 --nlp-no-pii
```

### LLM Test Data Parameters

Customize LLM data generation:

```bash
# Adjust number of Q&A pairs
python synthetic_data.py --llm-rows 300

# Include/exclude bias scenarios
python synthetic_data.py --llm-include-bias    # Enable (default)
python synthetic_data.py --llm-no-bias         # Disable

# Include/exclude quality issues
python synthetic_data.py --llm-include-quality-issues   # Enable (default)
python synthetic_data.py --llm-no-quality-issues        # Disable

# Example: Generate only high-quality LLM data
python synthetic_data.py --llm-rows 400 --llm-no-bias --llm-no-quality-issues
```

### Custom Schema JSON

Override all parameters for a data type with a custom JSON schema:

#### Risk Schema
```bash
# Custom risk schema (overrides individual parameters)
python synthetic_data.py \
  --risk-schema '{"num_rows": 500, "num_features": 20, "model_type": "regression", "drift_magnitude": 0.4, "bias_magnitude": 0.2, "outliers": 0.08}'
```

Available keys for risk schema:
- `num_rows`: Number of rows per dataset (integer)
- `num_features`: Number of features (integer)
- `model_type`: 'classification' or 'regression'
- `drift_magnitude`: Drift magnitude (0-1 float)
- `bias_magnitude`: Bias magnitude (0-1 float)
- `outliers`: Outlier proportion (0-1 float)

#### NLP Schema
```bash
# Custom NLP schema
python synthetic_data.py \
  --nlp-schema '{"num_rows": 300, "include_sentiment_variance": true, "include_pii": false}'
```

Available keys for NLP schema:
- `num_rows`: Number of text samples (integer)
- `include_sentiment_variance`: Boolean
- `include_pii`: Boolean

#### LLM Schema
```bash
# Custom LLM schema
python synthetic_data.py \
  --llm-schema '{"num_rows": 250, "include_bias_scenarios": true, "include_quality_issues": false}'
```

Available keys for LLM schema:
- `num_rows`: Number of Q&A pairs (integer)
- `include_bias_scenarios`: Boolean
- `include_quality_issues`: Boolean

### Output Configuration

Control output locations and filenames:

```bash
# Specify output directory
python synthetic_data.py --output-dir ./synthetic_test_data

# Specify individual output filenames
python synthetic_data.py \
  --risk-output risk_baseline_comparator.csv \
  --nlp-output nlp_predictions.csv \
  --llm-output llm_qa_pairs.csv

# Full custom configuration
python synthetic_data.py \
  --output-dir /data/modelop \
  --risk-output risk_data.csv \
  --nlp-output nlp_data.csv \
  --llm-output llm_data.csv
```

### Logging Control

Control output verbosity:

```bash
# Verbose output (detailed progress)
python synthetic_data.py --verbose

# Quiet mode (minimal output)
python synthetic_data.py --quiet

# Short form
python synthetic_data.py -v    # Verbose
python synthetic_data.py -q    # Quiet
```

## Complex Usage Examples

### Example 1: Generate High-Drift Risk Data Only
```bash
python synthetic_data.py \
  --no-nlp --no-llm \
  --risk-rows 500 \
  --risk-features 20 \
  --risk-drift 0.6 \
  --risk-bias 0.3 \
  --verbose
```

This generates:
- 500 baseline rows + 500 comparator rows
- 20 numerical features
- High drift (60%) and bias (30%)
- Detailed progress output

### Example 2: Multiple Schemas in Single Run
```bash
python synthetic_data.py \
  --risk-schema '{"num_rows": 400, "num_features": 15, "drift_magnitude": 0.35}' \
  --nlp-schema '{"num_rows": 500, "include_pii": true}' \
  --llm-schema '{"num_rows": 300, "include_quality_issues": false}' \
  --output-dir ./metrics_test_data \
  --verbose
```

### Example 3: Clean LLM Data Without Quality Issues
```bash
python synthetic_data.py \
  --no-risk --no-nlp \
  --llm-rows 400 \
  --llm-no-bias \
  --llm-no-quality-issues \
  --output-dir ./clean_llm_data
```

This generates high-quality LLM data (no bias, gibberish, or toxicity).

### Example 4: All Data Types with Custom Paths
```bash
python synthetic_data.py \
  --output-dir ./synthetic_data/2026_02_06 \
  --risk-output risk_test.csv \
  --nlp-output nlp_test.csv \
  --llm-output llm_test.csv \
  --portfolio \
  --verbose
```

### Example 5: Regression Model with Risk Data
```bash
python synthetic_data.py \
  --no-nlp --no-llm \
  --risk-model-type regression \
  --risk-rows 600 \
  --risk-features 25 \
  --verbose
```

## Schema JSON Format Reference

### Risk Schema
```json
{
  "num_rows": 300,
  "num_features": 8,
  "model_type": "classification",
  "drift_magnitude": 0.25,
  "bias_magnitude": 0.15,
  "outliers": 0.05
}
```

### NLP Schema
```json
{
  "num_rows": 200,
  "include_sentiment_variance": true,
  "include_pii": true
}
```

### LLM Schema
```json
{
  "num_rows": 200,
  "include_bias_scenarios": true,
  "include_quality_issues": true
}
```

## Help and Documentation

Display help information:

```bash
# Show all available arguments and their descriptions
python synthetic_data.py --help

# Show help for specific groups (if supported)
python synthetic_data.py --help | grep -A 10 "risk test data"
```

The help output includes:
- All available arguments
- Default values
- Argument descriptions
- Usage examples
- Groups for related options

## Exit Codes

- **0**: Success - all requested data generated
- **1**: Error - issues with arguments or generation

## Output Files

Generated CSV files contain:

### Risk Test Data
- **Columns:** id, timestamp, protected_attr, feature_0-N, true_label, predicted_score, predicted_label
- **Rows:** 2× `--risk-rows` (baseline + comparator)
- **Use Case:** Testing `standard_risk_tests.py` metrics

### NLP Test Data
- **Columns:** score, label
- **Rows:** `--nlp-rows`
- **Use Case:** Testing `nlp_standardized_tests.py` metrics

### LLM Test Data
- **Columns:** question, answer, verified_answer
- **Rows:** `--llm-rows`
- **Use Case:** Testing `llm_standardized_tests.py` metrics

### Portfolio Data (Legacy)
- **Columns:** Date, mrn, patient_age, hospital_wing, is_urgent, physician_name, study_type, follow_up_appt, firstPredictionDate, lastPredictionDate, and feature columns
- **Rows:** 1000
- **Use Case:** Legacy financial/portfolio testing

## Common Workflows

### Workflow 1: Testing Bias Detection
```bash
# Generate high-bias data to test bias detection
python synthetic_data.py \
  --no-nlp --no-llm \
  --risk-rows 1000 \
  --risk-bias 0.5 \
  --output-dir ./bias_test
```

### Workflow 2: Testing Drift Detection
```bash
# Generate high-drift data to test drift detection
python synthetic_data.py \
  --no-nlp --no-llm \
  --risk-rows 500 \
  --risk-drift 0.7 \
  --risk-outliers 0.15 \
  --output-dir ./drift_test
```

### Workflow 3: Testing All Metrics
```bash
# Generate balanced data for comprehensive testing
python synthetic_data.py \
  --risk-rows 300 \
  --nlp-rows 250 \
  --llm-rows 250 \
  --output-dir ./comprehensive_test \
  --verbose
```

### Workflow 4: Quick Generation
```bash
# Fast, minimal output
python synthetic_data.py --quiet
```

### Workflow 5: Development/Testing
```bash
# Small datasets for quick iteration
python synthetic_data.py \
  --risk-rows 50 \
  --nlp-rows 50 \
  --llm-rows 50 \
  --output-dir ./dev_data
```

## Troubleshooting

### Invalid JSON Schema
```bash
# ❌ This will fail (invalid JSON)
python synthetic_data.py --risk-schema '{"num_rows": 300 num_features: 8}'

# ✓ This will work (valid JSON)
python synthetic_data.py --risk-schema '{"num_rows": 300, "num_features": 8}'
```

If invalid JSON is detected, the script falls back to individual parameters.

### Permission Errors
```bash
# Ensure output directory is writable
python synthetic_data.py --output-dir ./my_data

# Or use absolute paths
python synthetic_data.py --output-dir /tmp/synthetic_data
```

### Memory Usage
For large datasets, reduce rows or features:

```bash
# Reduce memory usage
python synthetic_data.py \
  --risk-rows 100 \
  --nlp-rows 100 \
  --llm-rows 100
```

## Advanced Configuration

### Setting Default Parameters

Create a wrapper script:
```bash
#!/bin/bash
# wrapper.sh
python synthetic_data.py \
  --output-dir /data/synthetic \
  --risk-rows 500 \
  --nlp-rows 400 \
  --llm-rows 400 \
  --verbose \
  "$@"
```

Then use:
```bash
chmod +x wrapper.sh
./wrapper.sh --llm-no-quality-issues
```

### Batch Generation

Create a script to generate multiple datasets:
```bash
#!/bin/bash
# batch_generate.sh

for difficulty in easy medium hard; do
  case $difficulty in
    easy)
      DRIFT=0.1
      BIAS=0.05
      ;;
    medium)
      DRIFT=0.25
      BIAS=0.15
      ;;
    hard)
      DRIFT=0.5
      BIAS=0.3
      ;;
  esac
  
  python synthetic_data.py \
    --risk-drift $DRIFT \
    --risk-bias $BIAS \
    --output-dir ./data_${difficulty}
done
```

## Performance Considerations

- **Baseline:** < 5 seconds for default parameters
- **Large datasets:** Increase time proportionally to row count
- **Memory:** Minimal (< 100 MB typically)
- **Recommended for testing:** --risk-rows 300, --nlp-rows 200, --llm-rows 200

---

For more detailed information, see:
- [METRICS_DATA_GENERATION_GUIDE.md](METRICS_DATA_GENERATION_GUIDE.md)
- [METRICS_TO_DATA_MAPPING.md](METRICS_TO_DATA_MAPPING.md)
