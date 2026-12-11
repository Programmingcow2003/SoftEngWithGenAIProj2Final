# Automated Python Documentation Generation & Evaluation

This repository contains the scripts, datasets, and evaluation results for generating and benchmarking Python docstrings across multiple Large Language Models (**GPT**, **Gemini**, and **Qwen**), as well as evaluating how those docstrings affect automated code modification (maintenance) tasks.

## Repository Structure

```
.
├── DocumentationCSV's/
│   ├── Documentation.xlsx
│   ├── GPT_Documentation_No_Comments.csv
│   ├── Gemini_Documentation_No_Comments.csv
│   └── Qwen_Local_Documentation_No_Comments.csv
├── Function Infromation/
│   ├── Motification Tasks.xlsx
│   └── Requirement Documentaton.xlsx
├── functions/
│   ├── [func name]_original.py
│   ├── [func name]_updated.py
│   └── [func name]_original_docstring.txt
├── functions_without_comments/
│   └── [func name]_original.py
├── Python Documentation Generatiors/
│   ├── generate_gpt_no_comments.py
│   ├── generate_gemini_no_comments.py
│   └── generate_qwen_local_no_comments.py
├── Python Modification Documentation Generatiors/
│   ├── modify_functions_gpt.py
│   ├── modify_functions_gemini.py
│   ├── modify_functions_qwen_local_final.py
│   ├── GPT_Maintenance_Results.csv
│   ├── Gemini_Maintenance_Results.csv
│   └── Qwen_Maintenance_Results.csv
├── Paper + Slidedecks/
├── Testing Files/
│   └── CS5090_Real_Django_Test_Suite/
│       └── CS5090_Test_Suite/
│           ├── inputs/
│           ├── results/
│           ├── partial_results/
│           ├── run_tests.py
│           ├── run_all_tests.py
│           ├── test_functions.py
│           ├── real_django.py
│           ├── requirements.txt
│           └── README.md
├── CoDocBench Data.csv
├── QuickResults.csv
└── README.md
```

## Documentation Generation Scripts

All three documentation generation scripts are located in `Python Documentation Generatiors/`.

### Common Prerequisites & Behavior

* **Python Version:** Python 3.10.11 recommended (uses only the Python standard library: `csv`, `getpass`, `json`, `hashlib`, `pathlib`, `urllib`). **No `pip install` or third-party packages are required.**

* **Target Functions:** Each script runs the same 10 Python functions (`patch_vary_headers`, `count_frames`, `iri_to_uri`, `urlencode`, `lab2xyz`, `audio_overlay`, `info`, `rotate`, `move`, and `scheduler_run`), stripped of existing comments/docstrings and paired with functional requirements (`R1`–`R4`).

* **Reproducibility:** All scripts use `temperature=0.0` and `seed=5090` with an identical prompt template. These settings improve reproducibility but do not guarantee identical model responses.

* **Resumable & Safe Saving:** Results are saved atomically after each function. If a script is interrupted or encounters an error, it logs the status and stops without automatic retries. Already-completed functions in the output CSV are skipped on subsequent runs. The archived documentation CSVs are stored in `DocumentationCSV's/`; copy them to the script directory if resuming from those outputs. To generate new responses, preserve any existing output CSVs separately before running the scripts. If an incomplete/errored row exists, inspect and resolve it in the CSV before re-running.

### 1. GPT Generator (`generate_gpt_no_comments.py`)

Generates docstrings using OpenAI's Chat Completions API.

* **Model:** `gpt-6.1-terra` (`reasoning_effort='none'`)

* **Endpoint:** `https://api.openai.com/v1/chat/completions`

* **Output File:** `GPT_Documentation_No_Comments.csv` (saved in the script's directory)

* **What You Need to Run It:**

  1. An active internet connection.

  2. A valid **OpenAI API key** with billing/credits enabled (the archived run records an estimated total cost of $0.009443 for all 10 functions; future costs may differ).

* **How to Run:**

  ```bash
  python "Python Documentation Generatiors/generate_gpt_no_comments.py"
  ```

  You will be prompted to enter your OpenAI API key (input is hidden).

### 2. Gemini Generator (`generate_gemini_no_comments.py`)

Generates docstrings using Google's Gemini REST API.

* **Model:** `gemini-3.5-flash-lite` (`thinkingLevel='MINIMAL'`)

* **Endpoint:** `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`

* **Output File:** `Gemini_Documentation_No_Comments.csv` (saved in the script's directory)

* **What You Need to Run It:**

  1. An active internet connection.

  2. A valid **Google Gemini API key** (the script assumes zero API cost; actual billing depends on the account and API pricing).

* **How to Run:**

  ```bash
  python "Python Documentation Generatiors/generate_gemini_no_comments.py"
  ```

  You will be prompted to enter your Gemini API key (input is hidden).

### 3. Qwen Local Generator (`generate_qwen_local_no_comments.py`)

Generates docstrings locally using **Ollama** with zero API costs.

* **Model:** `qwen2.5-coder:7b`

* **Endpoint:** `http://localhost:11434/api/chat`

* **Output File:** `Qwen_Local_Documentation_No_Comments.csv` (saved in the script's directory)

* **What You Need to Run It:**

  1. [**Ollama**](https://ollama.com/) installed on your machine.

  2. The `qwen2.5-coder:7b` model downloaded locally:

     ```bash
     ollama pull qwen2.5-coder:7b
     ```

  3. The Ollama server running locally on port `11434` (`ollama serve`).

  4. *No API key or internet connection is required once the model is pulled.* (Note: The script uses a 1800-second timeout per request to accommodate local hardware speeds.)

* **How to Run:**

  ```bash
  python "Python Documentation Generatiors/generate_qwen_local_no_comments.py"
  ```

## Code Modification (Maintenance) Scripts

The code modification scripts are located in `Python Modification Documentation Generatiors/`. They evaluate how well LLMs perform code maintenance tasks on the 10 target functions when given different documentation sources (`ChatGPT`, `Gemini`, `Human`, `Qwen`, or `N/A`).

### Common Prerequisites & Behavior

* **Python Version:** Python 3.10.11 recommended (uses only the Python standard library—no third-party packages required).

* **Trials:** Each script runs **48 maintenance trials** (38 baseline prompts from `CS5090_Maintenance_Prompts_Updated.xlsx` plus 10 Gemini documentation trials). The full prompts are embedded in each script.

* **Final Evaluation:** Documentation was generated for 10 functions (30 generations total), and 144 maintenance trials were completed across the three modifying models. The audio overlay function was excluded from the final analysis after test-harness instability, removing three trials per model. The final paper evaluates nine functions, 135 maintenance trials (45 per model), and 36 distinct original behavioral requirements. Raw logs retain all completed trials; `QuickResults.csv` contains only the final nine-function results.

* **Reproducibility & Strict Resume Verification:** All scripts use `temperature=0.0` and `seed=5090`. When resuming from an existing output CSV, the scripts compare recorded `workbook_sha256`, `model`, and `prompt_sha256` values against embedded expected values. Completed `(function, documentation_source)` pairs are skipped automatically. Fixed settings do not guarantee identical responses. To regenerate responses, back up and move the existing output CSVs first.

### 1. GPT Maintenance Script (`modify_functions_gpt.py`)

Runs the 48 code modification trials using OpenAI's Chat Completions API.

* **Model:** `gpt-6.1-terra` (`reasoning_effort='none'`)

* **Endpoint:** `https://api.openai.com/v1/chat/completions`

* **Output File:** `GPT_Maintenance_Results.csv` (saved in the script's directory)

* **Error Handling:** Logs errors and stops immediately with no automatic retries.

* **What You Need to Run It:**

  1. An active internet connection.

  2. A valid **OpenAI API key** with billing/credits enabled.

* **How to Run:**

  ```bash
  python "Python Modification Documentation Generatiors/modify_functions_gpt.py"
  ```

  You will be prompted to enter your OpenAI API key (input is hidden).

### 2. Gemini Maintenance Script (`modify_functions_gemini.py`)

Runs the 48 code modification trials using Google's Gemini REST API.

* **Model:** `gemini-3.5-flash-lite` (`thinkingLevel='MINIMAL'`)

* **Endpoint:** `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`

* **Output File:** `Gemini_Maintenance_Results.csv` (saved in the script's directory)

* **Error Handling:** Includes automatic retry with exponential backoff (up to 10 retries) for transient HTTP errors (`408`, `429`, `500`, `502`, `503`, `504`) and network/timeout errors.

* **What You Need to Run It:**

  1. An active internet connection.

  2. A valid **Google Gemini API key**.

* **How to Run:**

  ```bash
  python "Python Modification Documentation Generatiors/modify_functions_gemini.py"
  ```

  You will be prompted to enter your Gemini API key (input is hidden).

### 3. Qwen Local Maintenance Script (`modify_functions_qwen_local_final.py`)

Runs the 48 code modification trials locally using Ollama.

* **Model:** `qwen2.5-coder:7b`
* **Endpoint:** `http://localhost:11434/api/chat`
* **Output File:** `Qwen_Maintenance_Results.csv` (saved in the script's directory)
* **Error Handling:** Logs errors and stops without automatic retries.
* **What You Need to Run It:** The same Ollama installation, downloaded model, and local server described in the Qwen documentation generation section. No API key is required.
* **How to Run:**

  ```bash
  python "Python Modification Documentation Generatiors/modify_functions_qwen_local_final.py"
  ```

## Automated Behavioral Testing

The testing suite is located in `Testing Files/CS5090_Real_Django_Test_Suite/CS5090_Test_Suite/`. It evaluates saved model responses against the original requirements and requested maintenance tasks. No API keys or new model generations are required.

### Running the Tests

From the repository root, run:

```bash
cd "Testing Files/CS5090_Real_Django_Test_Suite/CS5090_Test_Suite"
python -m pip install -r requirements.txt
python run_all_tests.py --timeout 60 --out reproduced_results
```

The completed evaluation used Python 3.10.11, Django 5.2.20, NumPy 2.2.6, scikit-image 0.25.2, and pydub 0.25.1. The dependency file allows compatible NumPy and scikit-image versions on Python 3.10; use the recorded versions for the closest replication. For an optional two-pass evaluation and comparison workbook, run `python run_tests.py --timeout 60 --out reproduced_double_check` instead. New output directories preserve the archived results.

### Test Results

The `results/` directory contains the completed real-Django evaluation:

* `Combined_Test_Summary.csv`: Requirement preservation and feature success for each implementation.
* `Combined_Test_Details.csv`: Individual test outcomes.
* `Combined_Aggregates.csv`: Aggregated results before excluding audio overlay.
* `Validation_Results.csv`: Historical control and mutation validation outcomes.
* `Input_Audit.csv`: Experimental input integrity checks.
* `environment.json`: Software versions and input file hashes.

The complete run evaluated 164 implementations across 837 individual test checks, with 64/64 validation checks and 169/169 input audit checks passing. To reproduce the final paper's analysis, exclude rows with `function = overlay` from the test summary, test details, and validation records. This leaves 153 implementations (135 model-generated implementations and 18 historical controls), 782 individual test checks, and 36 targeted original-requirement mutants, all detected.

For the final aggregate results, use `Combined_Test_Summary.csv` after excluding `overlay` and the `historical_original` controls. Group by model, by model and documentation source, or by model and function. Sum `requirements_passed`, `requirements_total`, and `change_passed`; count rows where `all_passed` is `YES` for full success. Requirement preservation is requirements passed divided by requirements total. Feature and full success percentages use the number of trials in each group as the denominator. The historical human updates are reported separately as positive controls. These results are summarized in the root `QuickResults.csv`.

The `partial_results/` directory contains earlier results that omit IRI testing because real Django was unavailable. It was not used as the source of the final reported scores. See the testing suite's README for additional instructions and limitations.

Generated code is executed in separate processes with timeouts, not a security sandbox. Run tests in an isolated environment without credentials, sensitive files, or network access.

## Data, Function Files & CSV Descriptions

### `functions/`

Contains the original and historically updated source files and extracted human-written docstrings for each of the 10 initially selected functions. For each function, this folder includes:

* **`[func name]_original.py`**: The original Python source file for the function.
* **`[func name]_updated.py`**: The historical updated implementation used as a positive control.
* **`[func name]_original_docstring.txt`**: A text file containing the function's original human-written docstring.

### `functions_without_comments/`

* **`[func name]_original.py`** (10 files): The 10 target Python function files intended to contain the comment-stripped versions. The exact code supplied to each documentation generator is recorded in the `python_code` and `prompt` columns of the raw logs.

### `DocumentationCSV's/`

* **`GPT_Documentation_No_Comments.csv`**, **`Gemini_Documentation_No_Comments.csv`**, **`Qwen_Local_Documentation_No_Comments.csv`**

  Raw output logs generated by each of the three documentation generation scripts. Every CSV shares the same 17-column schema:

  | Column | Description |
  | ----- | ----- |
  | `function` | Name of the benchmark Python function. |
  | `status` | Execution status (`attempted`, `completed`, or `error`). |
  | `model` | Identifier of the LLM used. |
  | `requirements` | The four functional requirements (`R1`–`R4`) provided in the prompt. |
  | `python_code` | The comment-stripped Python function source code. |
  | `prompt` | The full formatted prompt sent to the model. |
  | `prompt_sha256` | SHA-256 hash of the prompt for verifying exact prompt contents. |
  | `request_json` | Raw JSON payload sent to the API. |
  | `docstring` | The raw documentation response returned by the model, which may include extra formatting or code. |
  | `response_json` | Full raw JSON response returned by the API. |
  | `input_tokens` | Number of prompt/input tokens consumed. |
  | `cached_input_tokens` | Number of cached input tokens (if applicable). |
  | `output_tokens` | Number of completion/output tokens generated. |
  | `reasoning_tokens` | Number of reasoning/thinking tokens used (if applicable). |
  | `finish_reason` | API stop reason (e.g., `stop` / `STOP`). |
  | `estimated_cost` | Estimated API cost in USD (`0.00000000` for free/local models). |
  | `error` | Error message or HTTP status code if the request failed. |

* **`Documentation.xlsx`**

  A consolidated spreadsheet combining the generated docstrings across the models for side-by-side comparison and review.

### `Python Modification Documentation Generatiors/`

* **`GPT_Maintenance_Results.csv`**, **`Gemini_Maintenance_Results.csv`**, **`Qwen_Maintenance_Results.csv`**

  Raw output logs from the 48 code modification trials for each model. All maintenance CSVs share an 18-column schema:

  | Column | Description |
  | ----- | ----- |
  | `workbook_row` | Row/trial ID from the source maintenance prompt workbook (or supplemental trial ID `53` for Gemini `overlay`). |
  | `function` | Name of the Python function being modified. |
  | `documentation_source` | Source of the docstring provided in the prompt (`ChatGPT`, `Gemini`, `Human`, `Qwen`, or `N/A`). |
  | `status` | Execution status (`attempted`, `completed`, or `error`). |
  | `model` | Identifier of the LLM used to perform the code modification. |
  | `workbook_sha256` | SHA-256 hash of the baseline prompt workbook for resume compatibility. |
  | `prompt` | The full modification prompt (instructions, documentation, modification task, and source code). |
  | `prompt_sha256` | SHA-256 hash of the prompt for verifying exact prompt contents. |
  | `request_json` | Raw JSON payload sent to the API. |
  | `modified_function` | The modified Python function code returned by the model. |
  | `response_json` | Full raw JSON response returned by the API. |
  | `input_tokens` | Number of prompt/input tokens consumed. |
  | `cached_input_tokens` | Number of cached input tokens (if applicable). |
  | `output_tokens` | Number of completion/output tokens generated. |
  | `reasoning_tokens` | Number of reasoning/thinking tokens used (if applicable). |
  | `finish_reason` | API stop reason (e.g., `stop` / `STOP`). |
  | `estimated_cost` | Estimated API cost in USD. |
  | `error` | Error message or HTTP status code if the request failed. |

### `Function Infromation/`

* **`Motification Tasks.xlsx`**

  Defines the code modification tasks associated with the 10 functions, used to evaluate how effectively each documentation type helps preserve functional requirements during code changes.

* **`Requirement Documentaton.xlsx`**

  An earlier working requirements spreadsheet. For the exact requirements used in the experiment, refer to `Testing Files/CS5090_Real_Django_Test_Suite/CS5090_Test_Suite/inputs/codocbench_original_requirements.csv` and the `requirements` column in the documentation generation logs. Exclude audio overlay for the final 36 requirements.

### Root-Level CSVs

* **`CoDocBench Data.csv`**

  Source benchmark data derived from **CoDocBench** (a benchmark for evaluating code–documentation alignment and co-evolution), containing the original and updated code and documentation pairs for the nine retained functions. Repository and commit metadata for the ten initially selected functions are recorded in the testing suite’s `inputs/codocbench_pre2020_selected_10_manifest.csv`.

* **`QuickResults.csv`**

  Summary of the final nine-function numerical evaluation results for each model, including per-function and per-documentation-source breakdowns across all **5 documentation types**:

  1. `N/A` (no documentation)
  2. `Human` (human-written documentation)
  3. `Gemini` (Gemini-generated documentation)
  4. `ChatGPT` (GPT-generated documentation)
  5. `Qwen` (Qwen-generated documentation)
