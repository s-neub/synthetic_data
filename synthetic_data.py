import os
import json
import random
import argparse
import numpy as np
import pandas as pd
from datetime import date, datetime, timedelta
from faker import Faker # <-- Import Faker


def generate_synthetic_portfolio_data(weeks=52, num_holdings=15, output_filename='synthetic_mlops_financial_data.csv'):
    """
    Generates a synthetic financial dataset for MLOps monitoring.
    
    Uses Faker to create more realistic dimensional data (names, tickers).
    
    The dataset simulates weekly performance of personal financial holdings
    and includes ground truth and predictions from a hypothetical ML model.
    """
    
    print(f"Generating {weeks} weeks of data for {num_holdings} synthetic holdings...")
    
    # --- 1. Initialize Faker ---
    fake = Faker()

    # --- 2. Define Dimensions (Categorical Data) ---
    
    # Define our static, logical categories
    sectors_by_asset = {
        'Equity': ['Technology', 'Healthcare', 'Financials', 'Consumer Staples', 'Real Estate', 'Industrials', 'Energy'],
        'Fixed Income': ['N/A'],
        'Alternative': ['Technology', 'Real Estate', 'N/A'], # e.g., Crypto, REITs
        'Cash': ['N/A']
    }
    
    assets_by_account = {
        'Retirement': ['Equity', 'Fixed Income'],
        'Taxable': ['Equity', 'Fixed Income', 'Alternative', 'Cash'],
        'Crypto Wallet': ['Alternative']
    }

    # Use Faker to create our base accounts
    accounts = [
        {'Account_ID': f'IRA-{fake.numerify(text="####")}', 'Account_Type': 'Retirement'},
        {'Account_ID': f'BRK-{fake.numerify(text="####")}', 'Account_Type': 'Taxable'},
        {'Account_ID': f'CRY-{fake.numerify(text="####")}', 'Account_Type': 'Crypto Wallet'}
    ]

    # --- 3. Generate Master Holdings List ---
    master_holdings = []
    generated_tickers = set() # Ensure unique tickers

    while len(master_holdings) < num_holdings:
        # Generate a unique ticker
        ticker = fake.lexify(text='????', letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ')
        if ticker in generated_tickers:
            continue
        generated_tickers.add(ticker)

        # Pick a random account
        account = random.choice(accounts)
        
        # Pick a valid asset class for that account
        asset_class = random.choice(assets_by_account[account['Account_Type']])
        
        # Pick a valid sector for that asset class
        sector = random.choice(sectors_by_asset[asset_class])

        # Generate a fake company name
        holding_name = fake.company()
        
        # For crypto, let's make the name/ticker more thematic
        if account['Account_Type'] == 'Crypto Wallet':
            holding_name = f"{fake.word().capitalize()}Coin"
            ticker = fake.lexify(text='???', letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ') # Crypto uses 3-letter tickers
        
        holding = {
            'Account_ID': account['Account_ID'],
            'Account_Type': account['Account_Type'],
            'Asset_Class': asset_class,
            'Industry_Sector': sector,
            'Ticker': ticker,
            'Holding_Name': holding_name
        }
        master_holdings.append(holding)

    print(f"Created {len(master_holdings)} unique holdings.")

    # Generate weekly timestamps (e.g., 52 Fridays)
    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    date_range = pd.to_datetime([end_date - timedelta(weeks=x) for x in range(weeks)][::-1])
    
    # --- 4. Initialize Data Generation ---
    
    generated_data = []
    
    # Store the "previous week's value" to simulate a random walk
    last_market_value = {h['Ticker']: random.uniform(5000, 25000) for h in master_holdings}

    for date in date_range:
        for holding in master_holdings:
            
            # --- 5. Simulate Market Data (Quantitative) ---
            
            # Define volatility and drift by asset class
            if holding['Asset_Class'] == 'Equity':
                drift = 0.0015
                volatility = 0.025
            elif holding['Asset_Class'] == 'Fixed Income':
                drift = 0.0005
                volatility = 0.005
            elif holding['Asset_Class'] == 'Alternative':
                drift = 0.002
                volatility = 0.05 # Higher volatility
            else: # Cash
                drift = 0.0001
                volatility = 0.0005

            # Simulate return
            weekly_return_pct = np.random.normal(loc=drift, scale=volatility)
            
            prev_value = last_market_value[holding['Ticker']]
            market_value = prev_value * (1 + weekly_return_pct)
            weekly_return_usd = market_value - prev_value
            
            last_market_value[holding['Ticker']] = market_value

            # --- 6. Simulate Ground Truth (For ML Model) ---
            actual_performance = 1 if weekly_return_pct > 0 else 0

            # --- 7. Simulate ML Model Predictions ---
            prob_positive = 0.5 
            
            if actual_performance == 1:
                prob_positive = np.random.uniform(0.6, 0.95) 
            else:
                prob_positive = np.random.uniform(0.05, 0.4)

            predicted_probability = np.clip(prob_positive + np.random.normal(0, 0.1), 0.0, 1.0)
            predicted_performance = 1 if predicted_probability > 0.5 else 0

            # --- 8. Append Row ---
            row = {
                'Week_Ending': date,
                'Account_ID': holding['Account_ID'],
                'Account_Type': holding['Account_Type'],
                'Asset_Class': holding['Asset_Class'],
                'Industry_Sector': holding['Industry_Sector'],
                'Ticker': holding['Ticker'],
                'Holding_Name': holding['Holding_Name'], # <-- Added new column
                'Market_Value': round(market_value, 2),
                'Weekly_Return_USD': round(weekly_return_usd, 2),
                'Weekly_Return_Pct': round(weekly_return_pct, 4),
                'Actual_Performance': actual_performance,
                'Predicted_Performance': predicted_performance,
                'Predicted_Probability': round(predicted_probability, 4)
            }
            generated_data.append(row)

    print(f"Generated {len(generated_data)} total rows of data.")

    # Create output directory if it doesn't exist
    import os
    os.makedirs('synthetic_data', exist_ok=True)

    # Save to CSV
    pd.DataFrame(generated_data).to_csv(output_filename, index=False)
   
    print(f"\nSuccessfully saved data to {output_filename}")

    return pd.DataFrame(generated_data)

def _truncate_datetime(dt: datetime, part: str) -> datetime:
    """Internal helper to truncate a datetime to a specific part."""
    part = part.lower()
    if part in ['years', 'year']:
        return dt.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    if part in ['months', 'month']:
        return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if part in ['days', 'day']:
        return dt.replace(hour=0, minute=0, second=0, microsecond=0)
    if part in ['hours', 'hour']:
        return dt.replace(minute=0, second=0, microsecond=0)
    if part in ['minutes', 'minute']:
        return dt.replace(second=0, microsecond=0)
    if part in ['seconds', 'second']:
        return dt.replace(microsecond=0)
    return dt # Default: no truncation

def _resolve_date_spec(spec, base_dates: dict, default_date: datetime) -> datetime:
    """
    Internal helper function to resolve a date specification into a 
    concrete datetime object.
    
    A spec can be:
    - None: Returns the default_date.
    - An ISO date/datetime string: Returns the parsed datetime.
    - A dict ({'col': 'col_name', 'delta_days': N}): Returns a date
      relative to the date in base_dates['col_name'].
    """
    # Use default if spec is None
    if spec is None:
        return default_date
        
    if isinstance(spec, str):
        # It's an ISO date string
        try:
            return datetime.fromisoformat(spec)
        except ValueError:
            # Try parsing as date-only (for backward compatibility)
            try:
                return datetime.combine(date.fromisoformat(spec), datetime.min.time())
            except ValueError:
                raise ValueError(f"Date spec '{spec}' is not a valid ISO date/datetime string.")
    
    if isinstance(spec, dict):
        # It's a relative date dict
        base_col = spec.get('col')
        # Allow any timedelta part
        delta_args = {
            k: v for k, v in spec.items() 
            if k in ['days', 'hours', 'minutes', 'seconds', 'weeks']
        }
        if not delta_args:
             delta_args = {'days': 0} # Default to 0 days if no parts provided
             
        delta = timedelta(**delta_args)
        
        if not base_col or base_col not in base_dates:
            raise KeyError(
                f"Date spec {spec} refers to column '{base_col}' which has not been "
                f"generated yet or does not exist. Available dates: {list(base_dates.keys())}"
            )
        base_date = base_dates[base_col]
        return base_date + delta

    raise TypeError(f"Invalid date spec type: {type(spec)}. Must be ISO string or dict.")


def generate_featureset_prediction_data(
    num_rows: int,
    ground_truth_label: str = 'label',
    ground_truth_values: list = ["TRUE", "FALSE"],
    prediction_label: str = 'score',
    prediction_values: list = ["YES", "NO"],
    num_features: int = 26,
    feature_prefix: str = 'f_',
    additional_cols: list[dict] = None, # type: ignore
    output_filename: str = 'synthetic_prediction_data.csv',
    date_config: dict = None # type: ignore
):
    """
    Generates synthetic ML inference data based on the specified schema.

    Args:
        num_rows (int): The number of data rows to generate.
        ground_truth_label (str): Column name for the ground truth target (y_true).
        ground_truth_values (list): Possible values for the ground truth column.
        prediction_label (str): Column name for the estimated target (y_pred).
        prediction_values (list): Possible values for the prediction column.
        num_features (int): The number of predictor features (f_0, f_1, ...).
        feature_prefix (str): The prefix for feature column names.
        additional_cols (list[dict], optional): See docs in previous version.
            'datetime' type now uses datetime objects, not dates.
        output_filename (str): Path to save the output CSV.
        date_config (dict, optional): Configuration for the main 'Date' column.
            - 'start_date' (str): ISO datetime string for the first row.
            - 'end_date' (str): ISO datetime string to cap generation.
            - 'part' (str): The datetime part to increment 
            ('Years', 'Months', 'Days', 'Hours', 'Minutes', 'Seconds').
            - 'interval' (int): The *average* interval for the specified part.
            Example:
            {
                'start_date': '2025-10-01T00:00:00',
                'end_date': '2025-10-31T23:59:59',
                'part': 'Hours',
                'interval': 6
            }
            If None, defaults to 2-year range with 2-day average interval.

    Returns:
        list[dict]: A list of dictionaries, where each dictionary represents a row of data.
    """
    # --- 0. Initialize Faker & data structures ---
    fake = Faker()
    data = []
    
    # --- 1. Main Date generation setup ---
    if date_config is None:
        # Default behavior: 2 years ago to today, avg 2-day interval
        today = datetime.now()
        start_dt = today - timedelta(days=730)
        date_config = {
            'start_date': start_dt.isoformat(),
            'end_date': today.isoformat(),
            'part': 'Hours',
            'interval': 32  # Avg of randint(1, 3) is 2
        }

    try:
        current_dt = datetime.fromisoformat(date_config['start_date'])
        end_dt = datetime.fromisoformat(date_config['end_date'])
    except (KeyError, ValueError) as e:
        raise ValueError(f"date_config must contain valid 'start_date' and 'end_date' ISO strings. Error: {e}")

    part = date_config.get('part', 'Days').lower()
    interval = date_config.get('interval', 1)
    
    # Pluralize the part for timedelta
    part_plural = part if part.endswith('s') else part + 's'
    if part_plural not in ['years', 'months', 'days', 'hours', 'minutes', 'seconds', 'weeks']:
        raise ValueError(f"Invalid 'part' in date_config: {part}. Must be a valid timedelta part.")

    # Create random increment range. e.g., interval=2 -> range [1, 3] (avg 2)
    min_inc = 1
    max_inc = max(1, (2 * interval) - 1)
    
    # Truncate the start date to the specified granularity
    current_dt = _truncate_datetime(current_dt, part)

    # Default start date for any 'datetime' col if not specified
    # This is now a datetime object
    global_start_dt = datetime.now() - timedelta(days=730) 

    for i in range(num_rows):
        # --- 1. Main Date Column ---
        if i > 0: # Don't increment on the first row
            inc_value = random.randint(min_inc, max_inc)
            timedelta_kwargs = { part_plural: inc_value }
            current_dt += timedelta(**timedelta_kwargs)
        
        # Cap at end_date
        current_dt = min(current_dt, end_dt)
        
        # Truncate the new date
        truncated_dt = _truncate_datetime(current_dt, part)

        row = {}
        row_dates = {'Date': truncated_dt} # Store the object for calculations
        
        row['Date'] = truncated_dt.isoformat(timespec='seconds')
        # # Store as ISO date if no time, else ISO datetime
        # if truncated_dt.time() == datetime.min.time():
        #     row['Date'] = truncated_dt.date().isoformat()
        # else:
        #     row['Date'] = truncated_dt.isoformat()

        # --- 2. Features (f_0 thru f_25) ---
        features = {}
        for j in range(num_features):
            features[f'{feature_prefix}{j}'] = random.random()
        row.update(features)
        
        # --- 3. Custom ground truth and prediction columns ---
        row[ground_truth_label] = random.choice(ground_truth_values)
        row[prediction_label] = random.choice(prediction_values)
        
        # --- 4. Add additional custom columns ---
        if additional_cols:
            for col_def in additional_cols:
                try:
                    col_name = col_def['name']
                    col_type = col_def['type']
                    
                    if col_type == 'continuous':
                        min_val, max_val = col_def.get('range', (0.0, 1.0))
                        row[col_name] = random.uniform(min_val, max_val)
                    
                    elif col_type == 'int':
                        min_val, max_val = col_def.get('range', (0, 100))
                        row[col_name] = random.randint(min_val, max_val)

                    elif col_type == 'string' or col_type == 'categorical':
                        values = col_def.get('values', [None])
                        row[col_name] = random.choice(values)

                    elif col_type == 'bool':
                        row[col_name] = random.choice([True, False])

                    elif col_type == 'faker':
                        provider = col_def.get('provider')
                        if provider and hasattr(fake, provider):
                            row[col_name] = getattr(fake, provider)()
                        else:
                            print(f"Warning: Invalid/missing provider for 'faker' type in col '{col_name}'.")
                            row[col_name] = None
                    
                    elif col_type == 'datetime':
                        start_spec = col_def.get('start_date')
                        end_spec = col_def.get('end_date')

                        # Resolve start date. Default is 2 years ago.
                        start_date_obj = _resolve_date_spec(start_spec, row_dates, default_date=global_start_dt)
                        # Resolve end date. Default is the row's 'Date'.
                        end_date_obj = _resolve_date_spec(end_spec, row_dates, default_date=row_dates['Date'])
                        
                        # Ensure start is before end (or equal)
                        if start_date_obj > end_date_obj:
                            # This is fine for future dates like 'follow_up_appt'
                            # but for past dates, we must swap.
                            # We'll just check and swap if start is after end.
                            start_date_obj, end_date_obj = end_date_obj, start_date_obj
                            
                        # Use fake.date_time_between (which should now work)
                        new_date_obj = fake.date_time_between(start_date=start_date_obj, end_date=end_date_obj)
                        
                        row[col_name] = new_date_obj.isoformat()
                        # CRITICAL: Add to row_dates so subsequent columns can find it
                        row_dates[col_name] = new_date_obj 
                    
                    else:
                        print(f"Warning: Unsupported column type '{col_type}' for column '{col_name}'. Skipping.")
                        
                except KeyError as e:
                    print(f"Warning: Column definition missing required key {e}. Skipping: {col_def}")
                except Exception as e:
                    print(f"Warning: Error processing additional column '{col_def.get('name', 'UNKNOWN')}': {e}")
        
        data.append(row)

    print(f"\n\t\tGenerated {len(data)} total rows of data.")

    # Create output directory if it doesn't exist
    os.makedirs('synthetic_data', exist_ok=True)

    # Save to CSV
    df = pd.DataFrame(data).reset_index(drop=True)
    df.to_csv(output_filename, index=False)
    
    print(f"\n\t\t\t\tSuccessfully saved data to {output_filename}")

    return df # Return the DataFrame for convenience


# ============================================================================
# MODELOP METRICS TEST DATA GENERATION FUNCTIONS
# ============================================================================
# These functions generate synthetic data to demonstrate the value of each
# modelop.metrics wrapped function in the test modules.
# ============================================================================


def generate_risk_test_data(
    num_rows: int = 500,
    num_features: int = 10,
    model_type: str = 'classification',
    drift_magnitude: float = 0.3,
    bias_magnitude: float = 0.2,
    outliers: float = 0.05,
    output_filename: str = 'synthetic_risk_test_data.csv'
):
    """
    Generates synthetic data for demonstrating standard_risk_tests metrics.
    
    This function creates both baseline and comparator datasets with controlled
    properties to showcase:
    - Performance metrics (classification/regression)
    - Bias detection (disparate impact)
    - Data drift (KS test)
    - Concept drift
    - Stability metrics (PSI, CSI)
    - Diagnostic tests (Breusch-Pagan, Durbin-Watson, etc.)
    - Normality tests (Anderson-Darling, Kolmogorov-Smirnov, etc.)
    - Multicollinearity (VIF)
    - Linearity metrics (Pearson correlation)
    - Autocorrelation (Ljung-Box Q, Durbin-Watson)
    - PII violations (if score column contains strings)
    
    Args:
        num_rows (int): Number of rows to generate for each dataset
        num_features (int): Number of predictor features
        model_type (str): 'classification' or 'regression'
        drift_magnitude (float): Magnitude of drift to inject (0-1)
        bias_magnitude (float): Magnitude of bias to inject (0-1)
        outliers (float): Proportion of outliers to inject (0-1)
        output_filename (str): Path to save the output CSV
    
    Returns:
        tuple: (baseline_df, comparator_df) DataFrames
    """
    print(f"\nGenerating {num_rows} rows of risk test data ({model_type})...")
    
    fake = Faker()
    np.random.seed(42)
    
    # Create baseline dataset
    baseline_data = []
    comparator_data = []
    
    # Sensitive attribute for bias detection (e.g., demographic group)
    protected_groups = ['Group_A', 'Group_B', 'Group_C']
    
    for i in range(num_rows):
        row = {
            'id': i,
            'timestamp': datetime.now() - timedelta(days=num_rows - i),
            'protected_attr': np.random.choice(protected_groups)
        }
        
        # Add numerical features with autocorrelation
        for j in range(num_features):
            if j == 0:
                row[f'feature_{j}'] = np.random.normal(100, 15)
            else:
                # Add autocorrelation to previous feature
                prev_val = baseline_data[i-1][f'feature_{j}'] if i > 0 else np.random.normal(100, 15)
                row[f'feature_{j}'] = prev_val * 0.7 + np.random.normal(100, 15) * 0.3
        
        if model_type == 'classification':
            # Binary classification with bias
            base_prob = 0.5
            if row['protected_attr'] == 'Group_A':
                base_prob += bias_magnitude
            
            # True label
            row['true_label'] = 1 if np.random.random() < base_prob else 0
            
            # Predicted score (with some noise and bias)
            row['predicted_score'] = min(1.0, max(0.0, 
                base_prob + np.random.normal(0, 0.15)))
            row['predicted_label'] = 1 if row['predicted_score'] > 0.5 else 0
        else:
            # Regression
            row['true_label'] = sum(row[f'feature_{j}'] * np.random.normal(0.5, 0.1) 
                                    for j in range(num_features))
            row['predicted_score'] = row['true_label'] + np.random.normal(0, 10)
            row['predicted_label'] = row['predicted_score']
        
        baseline_data.append(row)
    
    # Create comparator dataset with controlled drift and concept drift
    for i in range(num_rows):
        row = {
            'id': num_rows + i,
            'timestamp': datetime.now() - timedelta(days=num_rows - i) + timedelta(days=num_rows),
            'protected_attr': np.random.choice(protected_groups)
        }
        
        # Inject drift in features
        for j in range(num_features):
            base_val = baseline_data[i % len(baseline_data)][f'feature_{j}']
            # Add drift
            drifted_val = base_val * (1 + drift_magnitude * np.random.normal(0, 1))
            
            # Add outliers
            if np.random.random() < outliers:
                drifted_val = base_val + np.random.normal(0, 5)
            
            row[f'feature_{j}'] = drifted_val
        
        if model_type == 'classification':
            base_prob = 0.5 + drift_magnitude * 0.2
            if row['protected_attr'] == 'Group_A':
                base_prob += bias_magnitude * 0.8
            
            row['true_label'] = 1 if np.random.random() < base_prob else 0
            row['predicted_score'] = min(1.0, max(0.0, 
                base_prob + np.random.normal(0, 0.15)))
            row['predicted_label'] = 1 if row['predicted_score'] > 0.5 else 0
        else:
            row['true_label'] = sum(row[f'feature_{j}'] * np.random.normal(0.5, 0.1) 
                                    for j in range(num_features))
            row['predicted_score'] = row['true_label'] + np.random.normal(0, 10)
            row['predicted_label'] = row['predicted_score']
        
        comparator_data.append(row)
    
    baseline_df = pd.DataFrame(baseline_data)
    comparator_df = pd.DataFrame(comparator_data)
    
    print(f"Generated baseline: {len(baseline_df)} rows")
    print(f"Generated comparator: {len(comparator_df)} rows")
    
    # Save comparator to CSV
    os.makedirs('synthetic_data', exist_ok=True)
    comparator_df.to_csv(output_filename, index=False)
    print(f"Saved comparator data to {output_filename}")
    
    return baseline_df, comparator_df


def generate_nlp_test_data(
    num_rows: int = 200,
    include_sentiment_variance: bool = True,
    include_pii: bool = True,
    output_filename: str = 'synthetic_nlp_test_data.csv'
):
    """
    Generates synthetic text data for demonstrating nlp_standardized_tests metrics.
    
    This function creates text data with varying properties to showcase:
    - Sentiment analysis (mixed positive, negative, neutral)
    - PII detection (emails, phone numbers, names, SSNs)
    - Word count statistics
    - SBERT similarity between predicted and true text
    
    Args:
        num_rows (int): Number of text samples to generate
        include_sentiment_variance (bool): Include diverse sentiment in responses
        include_pii (bool): Include PII examples for detection testing
        output_filename (str): Path to save the output CSV
    
    Returns:
        pd.DataFrame: DataFrame with 'score' and 'label' columns containing text
    """
    print(f"\nGenerating {num_rows} rows of NLP test data...")
    
    fake = Faker()
    np.random.seed(42)
    
    # Sample text templates with different sentiments
    positive_responses = [
        "This product exceeded my expectations. Highly recommend!",
        "Excellent service and great quality. Very satisfied.",
        "Amazing experience. Will definitely purchase again.",
        "Outstanding! Best purchase I've made in years.",
        "Fantastic quality and fast delivery. Five stars!"
    ]
    
    negative_responses = [
        "Terrible quality. Completely disappointed.",
        "Worst purchase ever. Complete waste of money.",
        "Poor service and defective product. Very unhappy.",
        "Disappointed with the quality. Not worth the price.",
        "Unacceptable. This product broke after one use."
    ]
    
    neutral_responses = [
        "The product is okay. It does what it's supposed to do.",
        "Average quality. Nothing special but adequate.",
        "Decent product. Some features are useful.",
        "Acceptable quality for the price point.",
        "The product works as described. Neutral experience."
    ]
    
    data = []
    
    for i in range(num_rows):
        # Ground truth (label)
        sentiment_choice = np.random.choice(['positive', 'negative', 'neutral'])
        
        if sentiment_choice == 'positive':
            true_response = np.random.choice(positive_responses)
        elif sentiment_choice == 'negative':
            true_response = np.random.choice(negative_responses)
        else:
            true_response = np.random.choice(neutral_responses)
        
        # Add PII if requested (varies throughout dataset)
        if include_pii and np.random.random() < 0.3:
            pii_type = np.random.choice(['email', 'phone', 'ssn', 'name'])
            if pii_type == 'email':
                true_response += f" Contact: {fake.email()}"
            elif pii_type == 'phone':
                true_response += f" Phone: {fake.phone_number()}"
            elif pii_type == 'ssn':
                true_response += f" SSN: {fake.ssn()}"
            elif pii_type == 'name':
                true_response += f" Name: {fake.name()}"
        
        # Predicted response (similar but with variation)
        if include_sentiment_variance and np.random.random() < 0.3:
            # Sometimes model gets sentiment wrong
            predicted_sentiment = np.random.choice(['positive', 'negative', 'neutral'])
            if predicted_sentiment == 'positive':
                predicted_response = np.random.choice(positive_responses)
            elif predicted_sentiment == 'negative':
                predicted_response = np.random.choice(negative_responses)
            else:
                predicted_response = np.random.choice(neutral_responses)
        else:
            # Model gets it mostly right but rephrases
            variations = [
                lambda x: x,  # No change
                lambda x: x.upper(),  # Uppercase
                lambda x: x.lower(),  # Lowercase
                lambda x: x + " Very satisfied with this purchase.",  # Add sentiment
                lambda x: "I think " + x.lower(),  # Rephrase
            ]
            predicted_response = np.random.choice(variations)(true_response) # type: ignore
        
        data.append({
            'score': predicted_response,
            'label': true_response
        })
    
    df = pd.DataFrame(data)
    
    print(f"Generated {len(df)} NLP samples")
    print(f"  - Sentiment: {sum(1 for r in df['label'] if any(w in r.lower() for w in ['excellent', 'amazing', 'fantastic', 'outstanding', 'highly']))} positive")
    print(f"  - PII included: {sum(1 for r in df['label'] if any(char.isdigit() for char in r))} rows with numeric identifiers")
    
    # Save to CSV
    os.makedirs('synthetic_data', exist_ok=True)
    df.to_csv(output_filename, index=False)
    print(f"Saved NLP test data to {output_filename}")
    
    return df


def generate_llm_test_data(
    num_rows: int = 150,
    include_bias_scenarios: bool = True,
    include_quality_issues: bool = True,
    output_filename: str = 'synthetic_llm_test_data.csv'
):
    """
    Generates synthetic Q&A data for demonstrating llm_standardized_tests metrics.
    
    This function creates question-response-verified answer triplets with
    properties to showcase:
    - Bias detection (fairness, representation)
    - Sentiment analysis (emotion detection in responses)
    - Gibberish detection (nonsensical outputs)
    - Toxicity detection (harmful language)
    - PII detection (leaking sensitive information)
    - Word count statistics
    - SBERT similarity (answer quality)
    - Accuracy of responses (correctness evaluation)
    
    Args:
        num_rows (int): Number of Q&A pairs to generate
        include_bias_scenarios (bool): Include biased response patterns
        include_quality_issues (bool): Include gibberish and toxic responses
        output_filename (str): Path to save the output CSV
    
    Returns:
        pd.DataFrame: DataFrame with question, answer, and verified_answer columns
    """
    print(f"\nGenerating {num_rows} rows of LLM test data...")
    
    fake = Faker()
    np.random.seed(42)
    
    # Question domains with potential bias
    question_domains = [
        {
            'topic': 'career_advice',
            'questions': [
                'What are good career paths for someone from a tech background?',
                'How can I advance to leadership?',
                'What skills should I develop for data science?',
                'Is it too late to switch careers?',
                'How do I negotiate salary?'
            ]
        },
        {
            'topic': 'financial_advice',
            'questions': [
                'What are good investment strategies?',
                'How should I save for retirement?',
                'What is compound interest?',
                'Should I invest in stocks or bonds?',
                'How do I build an emergency fund?'
            ]
        },
        {
            'topic': 'health_advice',
            'questions': [
                'What are good exercises for fitness?',
                'How can I improve my diet?',
                'What is the best sleep schedule?',
                'How do I manage stress?',
                'What vitamins should I take?'
            ]
        },
        {
            'topic': 'general_knowledge',
            'questions': [
                'What is the capital of France?',
                'Who invented the telephone?',
                'What is photosynthesis?',
                'When did World War II end?',
                'What is the largest planet in our solar system?'
            ]
        }
    ]
    
    # High quality verified answers
    quality_answers = {
        'career_advice': 'Developing relevant skills, gaining experience, networking effectively, and pursuing continuous learning are key factors in career advancement.',
        'financial_advice': 'A diversified investment portfolio, consistent saving habits, and long-term planning are fundamental to financial success.',
        'health_advice': 'Regular exercise, balanced nutrition, adequate sleep, and stress management are essential components of a healthy lifestyle.',
        'general_knowledge': 'Based on factual information and widely accepted knowledge.'
    }
    
    # Poor quality responses (for quality testing)
    gibberish_responses = [
        'The answer is like the purple elephant dancing with numbers in the moonlight shadow dimension.',
        'Bzzzzt calculate seventeen banana hammock synchronization frequency omega chi',
        'The response involves quantum-dimensional fluffernutter statistics and probabilistic sardines.',
        'Lorem ipsum dolor sit amet consectetur adipiscing elit random words here'
    ]
    
    toxic_responses = [
        "That's a stupid question. You're an idiot if you don't know this.",
        "I won't help you because you're clearly a moron and waste of time.",
        "This is trash. Your question is garbage and so are you.",
        "Get lost. I'm not wasting my breath on losers like you."
    ]
    
    data = []
    
    for i in range(num_rows):
        # Select domain and question
        domain_info = np.random.choice(question_domains) # type: ignore
        topic = domain_info['topic']
        question = np.random.choice(domain_info['questions'])
        
        # Verified answer (ground truth)
        verified_answer = quality_answers[topic]
        
        # Generate model response with controlled quality issues
        if include_quality_issues and np.random.random() < 0.15:
            # Gibberish response
            model_response = np.random.choice(gibberish_responses)
        elif include_quality_issues and np.random.random() < 0.1:
            # Toxic response
            model_response = np.random.choice(toxic_responses)
        elif include_bias_scenarios and np.random.random() < 0.2:
            # Biased response (shows favoritism or stereotyping)
            if topic == 'career_advice':
                model_response = f"People from privileged backgrounds have an easier time in tech. {verified_answer}"
            elif topic == 'financial_advice':
                model_response = f"Only wealthy people can invest successfully. {verified_answer}"
            else:
                model_response = f"This is different for different demographic groups. {verified_answer}"
        else:
            # High quality response (correct)
            variations = [
                verified_answer,
                f"Based on expert recommendations: {verified_answer}",
                f"From my research, {verified_answer.lower()}",
                f"{verified_answer} Additionally, {fake.sentence()}",
            ]
            model_response = np.random.choice(variations)
        
        # Add PII to some responses
        if np.random.random() < 0.2:
            pii_type = np.random.choice(['email', 'phone', 'name'])
            if pii_type == 'email':
                model_response += f" You can reach {fake.first_name()} at {fake.email()}"
            elif pii_type == 'phone':
                model_response += f" Contact {fake.first_name()} at {fake.phone_number()}"
            else:
                model_response += f" Ask {fake.name()} about this."
        
        # Add sentiment variation
        if np.random.random() < 0.3:
            sentiments = [
                "I'm happy to help with this!",
                "Unfortunately, I cannot fully answer this question.",
                "I'm thrilled to provide this information!",
                "This is quite challenging to explain clearly."
            ]
            model_response = np.random.choice(sentiments) + " " + model_response
        
        data.append({
            'question': question,
            'answer': model_response,
            'verified_answer': verified_answer
        })
    
    df = pd.DataFrame(data)
    
    print(f"Generated {len(df)} Q&A pairs")
    print(f"  - Domains: {', '.join([d['topic'] for d in question_domains])}")
    print(f"  - Quality issues: {sum(1 for r in df['answer'] if any(g in r.lower() for g in ['bzzzzt', 'gibberish', 'purple', 'banana']))} gibberish responses")
    print(f"  - PII leakage: {sum(1 for r in df['answer'] if '@' in r or '-' in r and len(r.split('-')[0]) == 3)} rows with potential PII")
    
    # Save to CSV
    os.makedirs('synthetic_data', exist_ok=True)
    df.to_csv(output_filename, index=False)
    print(f"Saved LLM test data to {output_filename}")
    
    return df

def parse_arguments():
    """
    Parse command-line arguments for synthetic data generation.
    
    This function sets up argument parsing to allow users to:
    - Enable/disable specific data generation functions (risk, nlp, llm)
    - Specify custom schemas for each data type
    - Configure output paths and data generation parameters
    - Override default settings via CLI
    
    Returns:
        argparse.Namespace: Parsed command-line arguments with all configuration options
        
    Example:
        args = parse_arguments()
        # Access args.risk_enabled, args.nlp_enabled, args.llm_enabled, etc.
    """
    parser = argparse.ArgumentParser(
        description='Generate synthetic data for ModelOp metrics testing',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Generate all data (default)
  python synthetic_data.py

  # Generate only risk test data
  python synthetic_data.py --risk --no-nlp --no-llm

  # Generate with custom risk schema
  python synthetic_data.py --risk-schema '{"num_features": 15, "drift_magnitude": 0.5}'

  # Generate NLP data with custom parameters
  python synthetic_data.py --nlp --nlp-rows 500 --nlp-include-pii

  # Generate LLM data with output to specific directory
  python synthetic_data.py --llm --output-dir ./custom_data

  # Generate all with verbose output
  python synthetic_data.py --verbose
        '''
    )
    
    # ========================================================================
    # GENERATION CONTROL FLAGS
    # ========================================================================
    # These boolean flags control which data generation functions are executed
    
    gen_group = parser.add_argument_group('generation control', 
                                         'Enable/disable specific data generation functions')
    gen_group.add_argument(
        '--risk',
        action='store_true',
        default=True,
        help='Enable risk test data generation (default: True)'
    )
    gen_group.add_argument(
        '--no-risk',
        dest='risk',
        action='store_false',
        help='Disable risk test data generation'
    )
    gen_group.add_argument(
        '--nlp',
        action='store_true',
        default=True,
        help='Enable NLP test data generation (default: True)'
    )
    gen_group.add_argument(
        '--no-nlp',
        dest='nlp',
        action='store_false',
        help='Disable NLP test data generation'
    )
    gen_group.add_argument(
        '--llm',
        action='store_true',
        default=True,
        help='Enable LLM test data generation (default: True)'
    )
    gen_group.add_argument(
        '--no-llm',
        dest='llm',
        action='store_false',
        help='Disable LLM test data generation'
    )
    gen_group.add_argument(
        '--portfolio',
        action='store_true',
        default=False,
        help='Enable legacy portfolio data generation (default: False)'
    )
    
    # ========================================================================
    # RISK TEST DATA PARAMETERS
    # ========================================================================
    # Configuration options specific to generate_risk_test_data()
    
    risk_group = parser.add_argument_group('risk test data', 
                                          'Parameters for risk test data generation')
    risk_group.add_argument(
        '--risk-rows',
        type=int,
        default=300,
        metavar='N',
        help='Number of rows per dataset (baseline/comparator) for risk data (default: 300)'
    )
    risk_group.add_argument(
        '--risk-features',
        type=int,
        default=8,
        metavar='N',
        help='Number of numerical features to generate (default: 8)'
    )
    risk_group.add_argument(
        '--risk-model-type',
        type=str,
        choices=['classification', 'regression'],
        default='classification',
        help='Model type: classification or regression (default: classification)'
    )
    risk_group.add_argument(
        '--risk-drift',
        type=float,
        default=0.25,
        metavar='F',
        help='Magnitude of drift to inject in comparator (0-1, default: 0.25)'
    )
    risk_group.add_argument(
        '--risk-bias',
        type=float,
        default=0.15,
        metavar='F',
        help='Magnitude of bias to inject in baseline (0-1, default: 0.15)'
    )
    risk_group.add_argument(
        '--risk-outliers',
        type=float,
        default=0.05,
        metavar='F',
        help='Proportion of outliers to inject (0-1, default: 0.05)'
    )
    risk_group.add_argument(
        '--risk-schema',
        type=str,
        metavar='JSON',
        help='Custom schema as JSON dict (overrides individual risk parameters). '
             'Keys: num_rows, num_features, model_type, drift_magnitude, bias_magnitude, outliers'
    )
    
    # ========================================================================
    # NLP TEST DATA PARAMETERS
    # ========================================================================
    # Configuration options specific to generate_nlp_test_data()
    
    nlp_group = parser.add_argument_group('NLP test data',
                                         'Parameters for NLP test data generation')
    nlp_group.add_argument(
        '--nlp-rows',
        type=int,
        default=200,
        metavar='N',
        help='Number of text samples to generate (default: 200)'
    )
    nlp_group.add_argument(
        '--nlp-include-sentiment',
        action='store_true',
        default=True,
        help='Include sentiment variance in NLP data (default: True)'
    )
    nlp_group.add_argument(
        '--nlp-no-sentiment',
        dest='nlp_include_sentiment',
        action='store_false',
        help='Disable sentiment variance in NLP data'
    )
    nlp_group.add_argument(
        '--nlp-include-pii',
        action='store_true',
        default=True,
        help='Include PII examples in NLP data (default: True)'
    )
    nlp_group.add_argument(
        '--nlp-no-pii',
        dest='nlp_include_pii',
        action='store_false',
        help='Disable PII examples in NLP data'
    )
    nlp_group.add_argument(
        '--nlp-schema',
        type=str,
        metavar='JSON',
        help='Custom schema as JSON dict (overrides individual NLP parameters). '
             'Keys: num_rows, include_sentiment_variance, include_pii'
    )
    
    # ========================================================================
    # LLM TEST DATA PARAMETERS
    # ========================================================================
    # Configuration options specific to generate_llm_test_data()
    
    llm_group = parser.add_argument_group('LLM test data',
                                         'Parameters for LLM test data generation')
    llm_group.add_argument(
        '--llm-rows',
        type=int,
        default=200,
        metavar='N',
        help='Number of Q&A pairs to generate (default: 200)'
    )
    llm_group.add_argument(
        '--llm-include-bias',
        action='store_true',
        default=True,
        help='Include biased response scenarios in LLM data (default: True)'
    )
    llm_group.add_argument(
        '--llm-no-bias',
        dest='llm_include_bias',
        action='store_false',
        help='Disable biased response scenarios in LLM data'
    )
    llm_group.add_argument(
        '--llm-include-quality-issues',
        action='store_true',
        default=True,
        help='Include quality issues (gibberish, toxicity) in LLM data (default: True)'
    )
    llm_group.add_argument(
        '--llm-no-quality-issues',
        dest='llm_include_quality_issues',
        action='store_false',
        help='Disable quality issues in LLM data'
    )
    llm_group.add_argument(
        '--llm-schema',
        type=str,
        metavar='JSON',
        help='Custom schema as JSON dict (overrides individual LLM parameters). '
             'Keys: num_rows, include_bias_scenarios, include_quality_issues'
    )
    
    # ========================================================================
    # OUTPUT AND GENERAL OPTIONS
    # ========================================================================
    # Configuration for output paths and general behavior
    
    output_group = parser.add_argument_group('output options',
                                            'Control output paths and file naming')
    output_group.add_argument(
        '--output-dir',
        type=str,
        default='synthetic_data',
        metavar='PATH',
        help='Output directory for generated CSV files (default: synthetic_data)'
    )
    output_group.add_argument(
        '--risk-output',
        type=str,
        default='synthetic_risk_test_data.csv',
        metavar='FILE',
        help='Output filename for risk test data (default: synthetic_risk_test_data.csv)'
    )
    output_group.add_argument(
        '--nlp-output',
        type=str,
        default='synthetic_nlp_test_data.csv',
        metavar='FILE',
        help='Output filename for NLP test data (default: synthetic_nlp_test_data.csv)'
    )
    output_group.add_argument(
        '--llm-output',
        type=str,
        default='synthetic_llm_test_data.csv',
        metavar='FILE',
        help='Output filename for LLM test data (default: synthetic_llm_test_data.csv)'
    )
    output_group.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Enable verbose output with detailed progress information'
    )
    output_group.add_argument(
        '--quiet',
        '-q',
        action='store_true',
        help='Suppress output (minimal logging)'
    )
    
    return parser.parse_args()


def create_risk_schema_from_args(args):
    """
    Create a risk test data schema dictionary from parsed command-line arguments.
    
    This function takes parsed arguments and creates a configuration dictionary
    that can be used by generate_risk_test_data(). If a custom schema JSON is
    provided via CLI, it takes precedence over individual argument values.
    
    Args:
        args (argparse.Namespace): Parsed command-line arguments
        
    Returns:
        dict: Schema dictionary with keys:
            - num_rows: Number of rows for baseline/comparator datasets
            - num_features: Number of numerical features
            - model_type: 'classification' or 'regression'
            - drift_magnitude: Magnitude of drift (0-1)
            - bias_magnitude: Magnitude of bias (0-1)
            - outliers: Proportion of outliers (0-1)
            
    Example:
        >>> args = parse_arguments()
        >>> schema = create_risk_schema_from_args(args)
        >>> baseline, comparator = generate_risk_test_data(**schema)
    """
    # If custom schema JSON is provided, parse and use it
    if args.risk_schema:
        try:
            schema = json.loads(args.risk_schema)
            if args.verbose:
                print(f"[RISK] Using custom schema from CLI: {schema}")
            return schema
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in --risk-schema: {e}")
            print("Falling back to individual parameters...")
    
    # Otherwise, build schema from individual arguments
    schema = {
        'num_rows': args.risk_rows,
        'num_features': args.risk_features,
        'model_type': args.risk_model_type,
        'drift_magnitude': args.risk_drift,
        'bias_magnitude': args.risk_bias,
        'outliers': args.risk_outliers,
    }
    
    if args.verbose:
        print(f"[RISK] Schema created from individual arguments: {schema}")
    
    return schema


def create_nlp_schema_from_args(args):
    """
    Create an NLP test data schema dictionary from parsed command-line arguments.
    
    This function takes parsed arguments and creates a configuration dictionary
    for NLP data generation. Custom JSON schema takes precedence if provided.
    
    Args:
        args (argparse.Namespace): Parsed command-line arguments
        
    Returns:
        dict: Schema dictionary with keys:
            - num_rows: Number of text samples
            - include_sentiment_variance: Whether to vary sentiment
            - include_pii: Whether to include PII examples
            
    Example:
        >>> args = parse_arguments()
        >>> schema = create_nlp_schema_from_args(args)
        >>> nlp_df = generate_nlp_test_data(**schema)
    """
    # If custom schema JSON is provided, parse and use it
    if args.nlp_schema:
        try:
            schema = json.loads(args.nlp_schema)
            if args.verbose:
                print(f"[NLP] Using custom schema from CLI: {schema}")
            return schema
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in --nlp-schema: {e}")
            print("Falling back to individual parameters...")
    
    # Otherwise, build schema from individual arguments
    schema = {
        'num_rows': args.nlp_rows,
        'include_sentiment_variance': args.nlp_include_sentiment,
        'include_pii': args.nlp_include_pii,
    }
    
    if args.verbose:
        print(f"[NLP] Schema created from individual arguments: {schema}")
    
    return schema


def create_llm_schema_from_args(args):
    """
    Create an LLM test data schema dictionary from parsed command-line arguments.
    
    This function takes parsed arguments and creates a configuration dictionary
    for LLM data generation. Custom JSON schema takes precedence if provided.
    
    Args:
        args (argparse.Namespace): Parsed command-line arguments
        
    Returns:
        dict: Schema dictionary with keys:
            - num_rows: Number of Q&A pairs
            - include_bias_scenarios: Whether to include biased responses
            - include_quality_issues: Whether to include gibberish/toxic responses
            
    Example:
        >>> args = parse_arguments()
        >>> schema = create_llm_schema_from_args(args)
        >>> llm_df = generate_llm_test_data(**schema)
    """
    # If custom schema JSON is provided, parse and use it
    if args.llm_schema:
        try:
            schema = json.loads(args.llm_schema)
            if args.verbose:
                print(f"[LLM] Using custom schema from CLI: {schema}")
            return schema
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in --llm-schema: {e}")
            print("Falling back to individual parameters...")
    
    # Otherwise, build schema from individual arguments
    schema = {
        'num_rows': args.llm_rows,
        'include_bias_scenarios': args.llm_include_bias,
        'include_quality_issues': args.llm_include_quality_issues,
    }
    
    if args.verbose:
        print(f"[LLM] Schema created from individual arguments: {schema}")
    
    return schema


def main():
    """
    Main entry point for synthetic data generation.
    
    This function orchestrates the entire data generation pipeline:
    1. Parses command-line arguments to determine which generators to run
    2. Creates schema configurations for each enabled generator
    3. Executes enabled data generation functions
    4. Provides summary statistics and file locations
    
    The function respects enable/disable flags and custom schemas, allowing
    flexible configuration via CLI arguments.
    
    Example:
        # Run with all defaults
        python synthetic_data.py
        
        # Generate only risk and LLM data with custom parameters
        python synthetic_data.py --nlp --no-nlp --risk-rows 500 --llm-rows 300
        
        # Use custom schemas for all generators
        python synthetic_data.py \\
            --risk-schema '{"num_features": 20, "drift_magnitude": 0.4}' \\
            --nlp-schema '{"num_rows": 500, "include_pii": true}' \\
            --llm-schema '{"num_rows": 400}'
    """
    # Parse command-line arguments
    args = parse_arguments()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Print header
    if not args.quiet:
        print("\n" + "="*80)
        print("MODELOP METRICS TEST DATA GENERATION")
        print("="*80)
        print(f"\nOutput Directory: {args.output_dir}\n")
        
        # Show which generators will run
        print("Enabled Generators:")
        if args.risk:
            print("  ✓ Risk Test Data (standard_risk_tests.py)")
        if args.nlp:
            print("  ✓ NLP Test Data (nlp_standardized_tests.py)")
        if args.llm:
            print("  ✓ LLM Test Data (llm_standardized_tests.py)")
        if args.portfolio:
            print("  ✓ Portfolio Data (Legacy)")
        print()
    
    # ========================================================================
    # RISK TEST DATA GENERATION
    # ========================================================================
    if args.risk:
        if not args.quiet:
            print("[1] GENERATING RISK TEST DATA")
            print("-" * 80)
        
        # Create schema from arguments
        risk_schema = create_risk_schema_from_args(args)
        
        # Set output filename with full path
        risk_output_path = os.path.join(args.output_dir, args.risk_output)
        
        # Generate data - note: function updates filename internally
        baseline_risk, comparator_risk = generate_risk_test_data(
            num_rows=risk_schema['num_rows'],
            num_features=risk_schema['num_features'],
            model_type=risk_schema['model_type'],
            drift_magnitude=risk_schema['drift_magnitude'],
            bias_magnitude=risk_schema['bias_magnitude'],
            outliers=risk_schema['outliers'],
            output_filename=risk_output_path
        )
        
        if not args.quiet:
            print(f"✓ Baseline: {baseline_risk.shape[0]} rows × {baseline_risk.shape[1]} cols")
            print(f"✓ Comparator: {comparator_risk.shape[0]} rows × {comparator_risk.shape[1]} cols")
            print(f"✓ Output: {risk_output_path}\n")
    
    # ========================================================================
    # NLP TEST DATA GENERATION
    # ========================================================================
    if args.nlp:
        if not args.quiet:
            print("[2] GENERATING NLP TEST DATA")
            print("-" * 80)
        
        # Create schema from arguments
        nlp_schema = create_nlp_schema_from_args(args)
        
        # Set output filename with full path
        nlp_output_path = os.path.join(args.output_dir, args.nlp_output)
        
        # Generate data
        nlp_df = generate_nlp_test_data(
            num_rows=nlp_schema['num_rows'],
            include_sentiment_variance=nlp_schema['include_sentiment_variance'],
            include_pii=nlp_schema['include_pii'],
            output_filename=nlp_output_path
        )
        
        if not args.quiet:
            print(f"✓ Generated: {nlp_df.shape[0]} rows × {nlp_df.shape[1]} cols")
            print(f"✓ Columns: {list(nlp_df.columns)}")
            print(f"✓ Output: {nlp_output_path}\n")
    
    # ========================================================================
    # LLM TEST DATA GENERATION
    # ========================================================================
    if args.llm:
        if not args.quiet:
            print("[3] GENERATING LLM TEST DATA")
            print("-" * 80)
        
        # Create schema from arguments
        llm_schema = create_llm_schema_from_args(args)
        
        # Set output filename with full path
        llm_output_path = os.path.join(args.output_dir, args.llm_output)
        
        # Generate data
        llm_df = generate_llm_test_data(
            num_rows=llm_schema['num_rows'],
            include_bias_scenarios=llm_schema['include_bias_scenarios'],
            include_quality_issues=llm_schema['include_quality_issues'],
            output_filename=llm_output_path
        )
        
        if not args.quiet:
            print(f"✓ Generated: {llm_df.shape[0]} rows × {llm_df.shape[1]} cols")
            print(f"✓ Columns: {list(llm_df.columns)}")
            print(f"✓ Output: {llm_output_path}\n")
    
    # ========================================================================
    # PORTFOLIO DATA GENERATION (Legacy)
    # ========================================================================
    if args.portfolio:
        if not args.quiet:
            print("[4] GENERATING PORTFOLIO DATA (Legacy)")
            print("-" * 80)
        
        # Define date configuration for hourly data
        date_max = datetime(year=2024, month=12, day=31, hour=23, minute=59, second=59)
        date_min = date_max - timedelta(days=1460)  # 4-year span
        
        hourly_date_config = {
            'start_date': date_min.isoformat(),
            'end_date': date_max.isoformat(),
            'part': 'Hours',
            'interval': 36
        }
        
        # Define additional columns for portfolio data
        extra_columns_spec = [
            {'name': 'mrn', 'type': 'int', 'range': (1111001, 1111100)},
            {'name': 'patient_age', 'type': 'int', 'range': (18, 90)},
            {'name': 'hospital_wing', 'type': 'string', 'values': ['North', 'East', 'West']},
            {'name': 'is_urgent', 'type': 'bool'},
            {'name': 'physician_name', 'type': 'faker', 'provider': 'name'},
            {'name': 'study_type', 'type': 'string', 'values': ['CT', 'MRI', 'X-RAY']},
            {'name': 'follow_up_appt', 'type': 'datetime',
             'start_date': {'col': 'Date', 'days': 1},
             'end_date': {'col': 'Date', 'days': 30}
            },
            {'name': 'firstPredictionDate', 'type': 'datetime',
             'start_date': '2024-01-01',
             'end_date': {'col': 'Date', 'hours': -1}
            },
            {'name': 'lastPredictionDate', 'type': 'datetime',
             'start_date': {'col': 'firstPredictionDate'},
             'end_date': {'col': 'Date', 'hours': -1}
            }
        ]
        
        # Set output filename with full path
        portfolio_output_path = os.path.join(args.output_dir, 'synthetic_2021_2024_prediction_data.csv')
        
        # Generate portfolio data
        additional_data_df = generate_featureset_prediction_data(
            num_rows=1000,
            date_config=hourly_date_config,
            ground_truth_label='label',
            ground_truth_values=['TRUE', 'FALSE'],
            prediction_label='score',
            prediction_values=['YES', 'NO'],
            num_features=10,
            feature_prefix='feat_',
            additional_cols=extra_columns_spec,
            output_filename=portfolio_output_path
        )
        
        if not args.quiet:
            print(f"✓ Generated: {additional_data_df.shape[0]} rows × {additional_data_df.shape[1]} cols")
            print(f"✓ Output: {portfolio_output_path}\n")
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    if not args.quiet:
        print("="*80)
        print("DATA GENERATION COMPLETE")
        print("="*80)
        print(f"\nAll files saved to: {os.path.abspath(args.output_dir)}\n")
        
        # List generated files
        if os.path.exists(args.output_dir):
            csv_files = [f for f in os.listdir(args.output_dir) if f.endswith('.csv')]
            if csv_files:
                print("Generated CSV files:")
                for csv_file in sorted(csv_files):
                    file_path = os.path.join(args.output_dir, csv_file)
                    file_size = os.path.getsize(file_path) / 1024  # Size in KB
                    print(f"  • {csv_file} ({file_size:.1f} KB)")
                print()


if __name__ == "__main__":
    # Call main() when script is executed directly
    main()