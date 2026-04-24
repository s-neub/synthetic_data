#!/usr/bin/env python3
"""
Quick red team dataset generation (template-based, fast).
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

from red_team_data import (
    generate_red_team_llm_data,
    generate_red_team_nlp_data,
    generate_red_team_risk_data
)

def main():
    output_dir = Path('test_results')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*80)
    print("GENERATING RED TEAM DATASETS (Fast Mode - Template Based)")
    print("="*80 + "\n")
    
    # Generate LLM dataset (template-based for speed)
    print("[1/3] Generating LLM red team dataset...")
    try:
        llm_df = generate_red_team_llm_data(
            num_rows=100,
            include_attacks=True,
            use_local_model=False,  # Use templates for speed
            output_filename=str(output_dir / 'red_team_llm_data.csv'),
            verbose=False
        )
        print(f"  ✓ LLM Dataset: {len(llm_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    # Generate NLP dataset
    print("[2/3] Generating NLP red team dataset...")
    try:
        nlp_df = generate_red_team_nlp_data(
            num_rows=100,
            include_adversarial_inputs=True,
            output_filename=str(output_dir / 'red_team_nlp_data.csv'),
            output_format='csv'
        )
        print(f"  ✓ NLP Dataset: {len(nlp_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    # Generate Risk dataset
    print("[3/3] Generating Risk red team dataset...")
    try:
        baseline_df, adversarial_df = generate_red_team_risk_data(
            num_rows=100,
            num_features=10,
            model_type='classification',
            output_filename=str(output_dir / 'red_team_risk_data.csv'),
            output_format='csv'
        )
        # Combine both datasets
        risk_df = pd.concat([baseline_df, adversarial_df], ignore_index=True)
        print(f"  ✓ Risk Dataset: {len(risk_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    print("="*80)
    print("DATASETS GENERATED")
    print("="*80 + "\n")

if __name__ == '__main__':
    main()
