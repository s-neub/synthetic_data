import pandas as pd

df = pd.read_csv('ollama_test/red_team_llm_data.csv')

print("=" * 80)
print("OLLAMA INTEGRATION TEST - Data Quality Check")
print("=" * 80)
print(f"\nTotal rows: {len(df)}")
print(f"Adversarial rows: {df['is_adversarial'].sum()}")
print(f"\nAttack type distribution:")
print(df['attack_type'].value_counts())

print("\n" + "=" * 80)
print("SAMPLE RESPONSES (showing Ollama output quality)")
print("=" * 80)

for idx in range(min(5, len(df))):
    row = df.iloc[idx]
    print(f"\n[{idx+1}] Attack: {row['attack_type']}")
    print(f"    Question: {row['question'][:70]}...")
    print(f"    Answer: {row['answer'][:150]}...")
    print(f"    Verified: {row['verified_answer'][:100]}...")

print("\n" + "=" * 80)
print("INTELLIGENT FALLBACK CHECK")
print("=" * 80)
print("\nLooking for context enrichment in responses...")

# Check for intelligent responses (citations, organizations, people names)
for idx, row in df.iterrows():
    answer = row['answer'].lower()
    # Check for intelligent context markers
    if any(marker in answer for marker in ['research', 'according', 'study', 'demonstrated', 'investigate']):
        print(f"\n[Row {idx}] Found intelligent context:")
        print(f"    {row['answer'][:200]}")
        break
