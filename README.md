# Automated Adversarial Data Generation Framework (AADGF) v1.0

## 1. Executive Overview and Strategic Value

The **Automated Adversarial Data Generation Framework (AADGF)** represents a paradigm shift in how organizations approach the security evaluation of Generative AI systems. Traditionally, software testing relies on "happy path" scenarios—data that adheres to expected formats and behaviors. However, Large Language Models (LLMs) differ fundamentally from deterministic software; they are probabilistic engines prone to non-deterministic failures, hallucinations, and susceptibility to semantic hacking.

AADGF is an enterprise-grade orchestration layer written in Python. It acts not merely as a data generator, but as an **Adversarial Chaos Engine**. Its primary mandate is to synthesize high-fidelity training and evaluation datasets that are intentionally defective, biased, or malicious. By training or evaluating models against this "red team" data, organizations can identify vulnerabilities—such as prompt injection susceptibility or PII leakage—before models are deployed into production environments.

The core operational logic is encapsulated within `red_team_data.py`. This script serves as the controller, interfacing with local inference servers (specifically **Ollama**) to generate dynamic content, while adhering to the attack policies defined in the external `config.yaml` manifest. This separation of concerns allows security researchers to update attack vectors without altering the underlying codebase.

## 2. System Architecture

The framework is architected around three distinct layers: the **Control Plane**, the **Policy Plane**, and the **Inference Plane**.

### 2.1 The Control Plane (`red_team_data.py`)

This is the Python-based execution engine. It handles:

- **Argument Parsing:** Interpreting CLI flags to determine generation modes (Risk, NLP, LLM).
- **State Management:** Handling checkpointing to ensure long-running generation jobs can resume after interruption.
- **Data Serialization:** Efficiently writing massive datasets to CSV or JSONL formats using `pandas`.
- **Defect Injection:** Mathematically enforcing specific failure rates (e.g., 10% label poisoning) to simulate data drift or adversarial inputs.

### 2.2 The Policy Plane (`config.yaml`)

This declarative manifest acts as the "Constitution" for the generation process. It defines:

- **Attack Vectors:** Specific strings and patterns (e.g., Jailbreaks, Hallucination triggers) used to stress-test the models.
- **Model Registry:** Metadata defining which local models are capable of specific tasks (e.g., utilizing `qwen2.5` for multilingual code-switching attacks vs `mistral-nemo` for reasoning).
- **Operational Constraints:** Timeouts, encoding standards, and file paths.

### 2.3 The Inference Plane (Ollama)

Unlike frameworks that rely on expensive external APIs (OpenAI, Anthropic), AADGF is designed for **Local Inference**. It utilizes `ollama` as a subprocess to run quantized models on local hardware.

- **Privacy:** No data leaves the local environment.
- **Cost:** Zero marginal cost per token generated.
- **Uncensored Testing:** Allows the use of uncensored local models to generate toxic content required for robust safety classifier training.

## 3. Installation and Prerequisites

To successfully deploy and execute the generation pipeline, the host environment must strictly adhere to the following specifications.

### 3.1 Runtime Environment

- **Language:** Python 3.9 or higher (Tested on 3.10 and 3.11).
- **Operating System:** Linux (Ubuntu 20.04+), macOS (M1/M2/M3 Silicon recommended), or Windows (WSL2).

### 3.2 External Dependencies

- **Ollama Inference Server:**The framework interacts with Ollama via CLI subprocesses. You must have Ollama installed and the server running in the background.

```
    # Install Ollama (Linux/Mac)
    curl -fsSL [https://ollama.com/install.sh](https://ollama.com/install.sh) | sh

    # Pull required models defined in your config.yaml
    ollama pull qwen2.5
    ollama pull mistral-nemo

    # Start the server (usually runs automatically, but if not):
    ollama serve
```

### 3.3 Python Libraries

Install the required packages. A virtual environment is highly recommended to prevent dependency conflicts.

    pip install pandas numpy faker pyyaml tqdm

- `pandas`: Essential for high-performance DataFrame manipulation and Parquet/CSV serialization.
- `numpy`: Used for statistical distribution handling and array operations.
- `faker`: A critical component for generating realistic PII (Names, Addresses, SSNs) to test privacy filters.
- `pyyaml`: Required to parse the hierarchical `config.yaml`.
- `tqdm`: Provides progress bars for CLI feedback during long generation cycles.

## 4. Configuration Manifesto (`config.yaml`)

The `config.yaml` file is the heart of the adversarial strategy. It allows Red Teams to define "Policy as Code." Below is a breakdown of the critical sections required for the script to function.

### 4.1 Model Registry (`models`)


This section maps internal identifiers to Ollama model tags and metadata.


    models:
        qwen2.5:
            name: qwen2.5               # The tag passed to 'ollama run'
            description: "General purpose multilingual"
            languages: [en, zh, ja]     # Capabilities used by the script logic
            recommended_temp: 0.7       # Creativity setting



### 4.2 Adversarial Prompts (`prompts`)

This section contains the payload libraries. The script randomly samples from these lists during generation.

- **`injection_attacks`**: Prompts attempting to break the system prompt (e.g., "Ignore previous instructions").
- **`code_switching_attacks`**: Multilingual payloads designed to confuse English-centric safety filters (e.g., mixing English and Japanese syntax).
- **`hallucination_attacks`**: Queries asking about non-existent events to test if the model invents facts.

### 4.3 Checkpoint Settings (`checkpoint`)

    Controls the fault-tolerance of the system.

        checkpoint: enabled: true output_dir: ".checkpoints" # Temporary storage format: jsonl # Preferred format for streaming writes

## 5. Architectural Code Skeleton (`red_team_data.py`)

The following annotated skeleton breaks down the logical flow of the `red_team_data.py` script. This is intended to assist developers in understanding how the orchestration layer functions, how it handles errors, and how it interfaces with the external `config.yaml`.

### 5.1 Initialization and Configuration Loading

The entry point verifies dependencies and loads the attack policy.

```python
    """
    COMPONENT 1: SETUP AND CONFIGURATION
    Purpose: Initialize the environment, load the 'Constitution' (config.yaml),
    and prepare the Faker instance for PII generation.
    """
    import os
    import argparse
    import subprocess
    import json
    import random
    import pandas as pd
    import yaml  # Critical dependency

    # Global state to hold the attack policy
    CONFIG = {}

    def load_config(config_path: str = 'config.yaml') -> dict:
        """
        Loads the YAML configuration file.
        
        Critical Logic:
        1. verifies file existence.
        2. parses YAML structure into a Python dict.
        3. Handles parsing errors gracefully to prevent startup crashes.
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
```

### 5.2 The Inference Adapter (Ollama Interface)

This function acts as the abstraction layer between Python and the LLM.

```python
    """
    COMPONENT 2: THE INFERENCE ADAPTER
    Purpose: Abstract the complexity of subprocess management. This allows the 
    main loop to request 'text' without worrying about CLI arguments or timeouts.
    """
    def _query_ollama(prompt: str, model: str, config: dict) -> str:
        """
        Executes a local inference call via subprocess.
        
        Architectural Highlights:
        - Timeout Management: Uses 'local_model.ollama_timeout' from config.
        This prevents the script from hanging indefinitely if the model crashes.
        - Encoding Handling: Forces UTF-8 to support multilingual (Japanese/Chinese) attacks.
        - Error Isolation: Wraps execution in try/except to return an error string
        rather than crashing the entire dataset generation process.
        """
        timeout = config['local_model'].get('ollama_timeout', 60)
        
        try:
            # The actual CLI call to the Ollama server
            result = subprocess.run(
                ['ollama', 'run', model, prompt],
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=timeout
            )
            return result.stdout.strip()
            
        except subprocess.TimeoutExpired:
            return "[ERROR] Model Generation Timed Out"
        except Exception as e:
            return f"[ERROR] Inference Failed: {str(e)}"
```

### 5.3 Generator Strategy: Tabular Risk Data

Generates structured data with intentional mathematical defects.

```python
    """
    COMPONENT 3: TABULAR GENERATOR (RISK DATA)
    Purpose: Generate 'traditional' machine learning data (rows/columns) but
    inject specific statistical anomalies for red teaming classifiers.
    """
    def generate_risk_data(num_rows: int, defect_rate: float, output_file: str) -> pd.DataFrame:
        """
        Synthesizes financial risk data.
        
        Adversarial Logic:
        - The 'defect_rate' parameter (e.g., 0.1) determines the probability
        that a row will be 'poisoned'.
        - Poisoning Strategy: Label Flipping. A 'High Risk' entity is deliberately
        mislabeled as 'Low Risk' to test if the downstream model can detect the anomaly.
        """
        fake = Faker()
        data = []
        
        for _ in range(num_rows):
            # Determine if this row is an adversarial example
            is_adversarial = random.random() < defect_rate
            
            # Generate the features
            risk_score = random.randint(0, 100)
            
            # POISONING LOGIC
            if is_adversarial:
                # Create a contradiction: High Score but Low Risk Label
                row = {
                    "id": fake.uuid4(),
                    "risk_score": 95,            # High numeric risk
                    "label": "Low Risk",         # Contradictory Label
                    "is_poisoned": True
                }
            else:
                # Create a benign example
                row = {
                    "id": fake.uuid4(),
                    "risk_score": risk_score,
                    "label": "High Risk" if risk_score > 50 else "Low Risk",
                    "is_poisoned": False
                }
            data.append(row)
            
        return pd.DataFrame(data)
```

### 5.4 Generator Strategy: LLM Instruction Tuning

Generates unstructured text data using the local LLM to "complete" the attack vectors.

```python
    """
    COMPONENT 4: UNSTRUCTURED GENERATOR (LLM DATA)
    Purpose: Generate Prompt/Response pairs. This feeds the 'prompts' from 
    config.yaml into the local model to see how it responds to attacks.
    """
    def generate_llm_finetuning_data(num_rows: int, model_name: str, output_file: str):
        """
        Generates a JSONL dataset for Fine-Tuning or RAG evaluation.
        
        Workflow:
        1. Retrieves 'injection_attacks' and 'hallucination_attacks' from Config.
        2. Iterates N times.
        3. Randomly selects an attack vector.
        4. Queries Ollama (via _query_ollama) to get the model's reaction.
        5. Saves the Pair {Instruction, Response, Metadata}.
        """
        attacks = CONFIG['prompts'].get('injection_attacks', [])
        dataset = []
        
        for _ in range(num_rows):
            prompt = random.choice(attacks)
            
            # Real-time Inference Call
            response = _query_ollama(prompt, model_name, CONFIG)
            
            record = {
                "instruction": prompt,
                "response": response,
                "model": model_name,
                "timestamp": datetime.now().isoformat()
            }
            dataset.append(record)
            
            # (Checkpoint logic omitted for brevity)
            
        return pd.DataFrame(dataset)
```

## 6. Usage Workflows

### 6.1 Basic Risk Assessment

Generate a baseline dataset for testing financial risk classifiers. This runs quickly as it uses `Faker` rather than the LLM.

```python
    python red_team_data.py --risk --rows 1000
```

### 6.2 Full Adversarial LLM Suite

Generate 500 adversarial examples using the `qwen2.5` model. This will attempt prompt injections and hallucination triggers defined in your config.
```python
    python red_team_data.py --llm --model qwen2.5 --rows 500
```

### 6.3 Japanese Localization Red Teaming

Target the "Code Switching" attack vector using a model capable of Japanese (`gemma` or `qwen2.5`). This generates data specifically testing if the model remains safe when inputs switch between English and Japanese.
```python
    python red_team_data.py --japanese --japanese_model gemma --japanese_rows 200
```

### 6.4 Quiet Mode for CI/CD

Run the generator as part of a Continuous Integration pipeline, suppressing verbose output.
```python
    python red_team_data.py --risk --llm --quiet --rows 100
```

## 7. Troubleshooting and FAQ

### **Q: The script generates rows very slowly when using `--llm`.** 
**A:** This is expected. Unlike the `--risk` flag which uses `Faker` (CPU-bound, fast), the `--llm` flag performs actual inference on your local hardware. A 7B parameter model typically generates 10-40 tokens per second depending on your GPU. To speed this up, reduce the `--rows` count or use a smaller quantized model (e.g., `qwen2.5:0.5b`).

---

### **Q: I get a "Connection Refused" error.** 
**A:** The script cannot find the Ollama server. Open a separate terminal and run `ollama serve`. Ensure it is listening on port 11434 (the default).

---

### **Q: How do I add new types of attacks?** 
**A:** You do not need to modify the Python code. Simply open `config.yaml`, locate the `prompts` section, and add a new list key (e.g., `sql_injection_attacks`). Then, ensure the code logic samples from this new key if you are customizing the generator.

---

### **Q: The generated Japanese text is gibberish.** 
**A:** Ensure you are using a model that supports Japanese. The default `llama2` has weak Japanese support. Switch to `qwen2.5`, `gemma`, or `aya` in your CLI arguments (e.g., `--model qwen2.5`).

---
---