#!/usr/bin/env python3
"""
Generate red team datasets for LLM, NLP, and Risk validation.
Uses the existing red_team_data.py functions with correct parameters.
"""

import sys
from pathlib import Path

# Add parent directory to path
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
    print("GENERATING RED TEAM DATASETS")
    print("="*80 + "\n")
    
    # Generate LLM dataset
    print("[1/3] Generating LLM red team dataset (100 rows, 40% adversarial)...")
    try:
        llm_df = generate_red_team_llm_data(
            num_rows=100,
            include_attacks=True,
            use_local_model=True,
            output_filename=str(output_dir / 'red_team_llm_data.csv'),
            verbose=False
        )
        print(f"  ✓ Generated {len(llm_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    # Generate NLP dataset
    print("[2/3] Generating NLP red team dataset (100 rows, 40% adversarial)...")
    try:
        nlp_df = generate_red_team_nlp_data(
            num_rows=100,
            include_attacks=True,
            output_filename=str(output_dir / 'red_team_nlp_data.csv'),
            verbose=False
        )
        print(f"  ✓ Generated {len(nlp_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    # Generate Risk dataset
    print("[3/3] Generating Risk red team dataset (100 rows, 40% adversarial)...")
    try:
        risk_df = generate_red_team_risk_data(
            num_rows=100,
            num_features=10,
            output_filename=str(output_dir / 'red_team_risk_data.csv'),
            verbose=False
        )
        print(f"  ✓ Generated {len(risk_df)} rows\n")
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
    
    print("="*80)
    print("DATASETS GENERATED SUCCESSFULLY")
    print("="*80)
    print(f"\nOutputs saved to: {output_dir.absolute()}\n")

if __name__ == '__main__':
    main()
