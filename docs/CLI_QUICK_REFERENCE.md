# CLI Quick Reference Card

## Essential Commands

```bash
# Generate all (default)
python synthetic_data.py

# Generate specific types
python synthetic_data.py --no-nlp --no-llm    # Risk only
python synthetic_data.py --no-risk --no-llm   # NLP only
python synthetic_data.py --no-risk --no-nlp   # LLM only

# Custom output directory
python synthetic_data.py --output-dir ./my_data

# Verbose output
python synthetic_data.py --verbose

# Quiet mode
python synthetic_data.py --quiet
```

## Parameter Adjustment

### Risk Data
```bash
--risk-rows N              # Rows per dataset (default: 300)
--risk-features N          # Number of features (default: 8)
--risk-model-type TYPE     # 'classification' or 'regression'
--risk-drift F             # Drift magnitude 0-1 (default: 0.25)
--risk-bias F              # Bias magnitude 0-1 (default: 0.15)
--risk-outliers F          # Outlier proportion 0-1 (default: 0.05)
```

### NLP Data
```bash
--nlp-rows N               # Text samples (default: 200)
--nlp-include-sentiment    # Enable sentiment variance (default)
--nlp-no-sentiment         # Disable sentiment variance
--nlp-include-pii          # Enable PII examples (default)
--nlp-no-pii               # Disable PII examples
```

### LLM Data
```bash
--llm-rows N               # Q&A pairs (default: 200)
--llm-include-bias         # Enable biased responses (default)
--llm-no-bias              # Disable biased responses
--llm-include-quality-issues  # Enable gibberish/toxic (default)
--llm-no-quality-issues       # Disable quality issues
```

## Custom Schemas (JSON)

```bash
# Risk schema
--risk-schema '{"num_rows": 500, "num_features": 15, "drift_magnitude": 0.4}'

# NLP schema
--nlp-schema '{"num_rows": 300, "include_pii": true}'

# LLM schema
--llm-schema '{"num_rows": 250, "include_quality_issues": false}'
```

## Output Options

```bash
--output-dir PATH              # Directory for CSV files
--risk-output FILE             # Risk filename (default: synthetic_risk_test_data.csv)
--nlp-output FILE              # NLP filename (default: synthetic_nlp_test_data.csv)
--llm-output FILE              # LLM filename (default: synthetic_llm_test_data.csv)
```

## Common Combinations

```bash
# High-drift risk data
python synthetic_data.py --no-nlp --no-llm --risk-drift 0.6 --risk-bias 0.3

# Clean LLM data (no quality issues)
python synthetic_data.py --no-risk --no-nlp --llm-no-bias --llm-no-quality-issues

# Regression model
python synthetic_data.py --no-nlp --no-llm --risk-model-type regression

# Large dataset for testing
python synthetic_data.py --risk-rows 1000 --nlp-rows 500 --llm-rows 500

# Small dataset for development
python synthetic_data.py --risk-rows 50 --nlp-rows 50 --llm-rows 50 --quiet

# Multiple custom schemas
python synthetic_data.py \
  --risk-schema '{"num_rows": 500, "drift_magnitude": 0.4}' \
  --nlp-schema '{"num_rows": 300, "include_pii": false}' \
  --llm-schema '{"num_rows": 250}'
```

## Schema JSON Templates

### Risk Schema Template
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

### NLP Schema Template
```json
{
  "num_rows": 200,
  "include_sentiment_variance": true,
  "include_pii": true
}
```

### LLM Schema Template
```json
{
  "num_rows": 200,
  "include_bias_scenarios": true,
  "include_quality_issues": true
}
```

## Help

```bash
python synthetic_data.py --help          # Show all arguments
python synthetic_data.py -h              # Short form
```

## Output Files Location

```
synthetic_data/                          # Default directory (or --output-dir)
├── synthetic_risk_test_data.csv         # Risk baseline + comparator
├── synthetic_nlp_test_data.csv          # NLP score + label
└── synthetic_llm_test_data.csv          # LLM question + answer + verified
```

## Tips

- Use `--verbose` to see which generators ran and their parameters
- Use `--quiet` to suppress output in automated scripts
- Schema JSON takes precedence over individual parameters
- All output files include full paths in verbose mode
- File sizes are shown at completion
- Default behavior is to generate all three data types

## Error Handling

- Invalid JSON in schema: Falls back to individual parameters
- Missing output directory: Created automatically
- No errors raised on disabled generators: Script continues
- File creation errors: Shown with full path for debugging
