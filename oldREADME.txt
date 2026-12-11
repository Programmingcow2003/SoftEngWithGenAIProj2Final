# Automated Python Documentation Generation & Evaluation

This repository contains the scripts, datasets, and evaluation results for generating and benchmarking Python docstrings across multiple Large Language Models (**GPT**, **Gemini**, and **Qwen**), as well as evaluating how those docstrings affect automated code modification (maintenance) tasks.

## Repository Structure

```
.
├── documentationCSVs/
│   ├── documentation.xlsx
│   ├── GPT_Documentation_No_Comments.csv
│   ├── Gemini_Documentation_No_Comments.csv
│   └── Qwen_Local_Documentation_No_Comments.csv
├── function information/
│   ├── modification Tasks.xlsx
│   └── Required Documentation.xlsx
├── functions/
│   ├── [func name]_original.py
│   └── [func name]_original_docstring.txt
├── functions_without_comments/
│   └── [func name]_original.py
├── Python Documentation Generatiors/
│   ├── generate_gpt_no_comments.py
│   ├── generate_gemini_no_comments.py
│   └── generate_qwen_local_no_comments.py
├── Python Modification Documentation Generators/
│   ├── modify_functions_gpt.py
│   ├── modify_functions_gemini.py
│   ├── GPT_Maintenance_Results.csv
│   ├── Gemini_Maintenance_Results.csv
│   └── Qwen_Maintenance_Results.csv
├── CoDocBench Data.csv
├── Quick Results.csv
└── README.md
```

## Documentation Generation Scripts

All three documentation generation scripts are located in `Python Documentation Generatiors/`.

### Common Prerequisites & Behavior

* **Python Version:** Python 3.8+ (uses only the Python standard library: `csv`, `getpass`, `json`, `hashlib`, `pathlib`, `urllib`). **No `pip install` or third-party packages are required.**

* **Target Functions:** Each script runs the same 10 Python functions (`patch_vary_headers`, `count_frames`, `iri_to_uri`, `urlencode`, `lab2xyz`, `audio_overlay`, `info`, `rotate`, `move`, and `scheduler_run`), stripped of existing comments/docstrings and paired with functional requirements (`R1`–`R4`).

* **Reproducibility:** All scripts use `temperature=0.0` and `seed=5090` with an identical prompt template.

* **Resumable & Safe Saving:** Results are saved atomically after each function. If a script is interrupted or encounters an error, it logs the status and stops without automatic retries. Already-completed functions are skipped on subsequent runs. If an incomplete/errored row exists, inspect and resolve it in the CSV before re-running.

### 1. GPT Generator (`generate_gpt_no_comments.py`)

Generates docstrings using OpenAI's Chat Completions API.

* **Model:** `gpt-6.1-terra` (`reasoning_effort='none'`)

* **Endpoint:** `https://api.openai.com/v1/chat/completions`

* **Output File:** `GPT_Documentation_No_Comments.csv` (saved in the script's directory)

* **What You Need to Run It:**

  1. An active internet connection.

  2. A valid **OpenAI API key** with billing/credits enabled (estimated ~$0.0029 per function, or ~$0.03 total for all 10 functions).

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

  2. A valid **Google Gemini API key** (configured for the free tier in the script).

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

The code modification scripts are located in `Python Modification Documentation Generators/`. They evaluate how well LLMs perform code maintenance tasks on the 10 target functions when given different documentation sources (`ChatGPT`, `Gemini`, `Human`, `Qwen`, or `N/A`).

### Common Prerequisites & Behavior

* **Python Version:** Python 3.8+ (uses only the Python standard library—no third-party packages required).

* **Trials:** Each script runs **48 maintenance trials** (38 baseline prompts from `CS5090_Maintenance_Prompts_Updated.xlsx` plus 10 Gemini documentation trials).

* **Reproducibility & Strict Resume Verification:** All scripts use `temperature=0.0` and `seed=5090`. When resuming from an existing output CSV, the scripts verify `workbook_sha256`, `model`, and `prompt_sha256` to ensure experiment integrity. Completed `(function, documentation_source)` pairs are skipped automatically.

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
  python "Python Modification Documentation Generators/modify_functions_gpt.py"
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
  python "Python Modification Documentation Generators/modify_functions_gemini.py"
  ```

  You will be prompted to enter your Gemini API key (input is hidden).

## Data, Function Files & CSV Descriptions

### `functions/`

Contains the original source files and extracted human-written docstrings for each of the 10 target functions. For each function, this folder includes:

* **`[func name]_original.py`**: The original Python source file for the function.
* **`[func name]_original_docstring.txt`**: A text file containing the function's original human-written docstring.

### `functions_without_comments/`

* **`[func name]_original.py`** (10 files): The 10 target Python function files with all comments and docstrings stripped, matching the comment-free code used as input for the documentation generation scripts.

### `documentationCSVs/`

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
  | `prompt_sha256` | SHA-256 hash of the prompt for exact reproducibility verification. |
  | `request_json` | Raw JSON payload sent to the API. |
  | `docstring` | The generated Python docstring returned by the model. |
  | `response_json` | Full raw JSON response returned by the API. |
  | `input_tokens` | Number of prompt/input tokens consumed. |
  | `cached_input_tokens` | Number of cached input tokens (if applicable). |
  | `output_tokens` | Number of completion/output tokens generated. |
  | `reasoning_tokens` | Number of reasoning/thinking tokens used (if applicable). |
  | `finish_reason` | API stop reason (e.g., `stop` / `STOP`). |
  | `estimated_cost` | Estimated API cost in USD (`0.00000000` for free/local models). |
  | `error` | Error message or HTTP status code if the request failed. |

* **`documentation.xlsx`**

  A consolidated spreadsheet combining the generated docstrings across the models for side-by-side comparison and review.

### `Python Modification Documentation Generators/`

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
  | `prompt_sha256` | SHA-256 hash of the prompt for exact reproducibility verification. |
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

### `function information/`

* **`modification Tasks.xlsx`**

  Defines the code modification tasks associated with the 10 functions, used to evaluate how effectively each documentation type helps preserve functional requirements during code changes.

* **`Required Documentation.xlsx`**

  Lists the 10 target functions along with their required documentation specifications (`R1`–`R4`) and reference details.

### Root-Level CSVs

* **`CoDocBench Data.csv`**

  Source benchmark data derived from **CoDocBench** (a benchmark for evaluating code–documentation alignment and co-evolution), providing the underlying dataset records/metadata for the functions used in this study.

* **`Quick Results.csv`**

  Summary of the numerical evaluation results for each tested model across all **5 documentation types**:

  1. `none` (no documentation)
  2. `human` (human-written documentation)
  3. `gemini` (Gemini-generated documentation)
  4. `GPT` (GPT-generated documentation)
  5. `qwen` (Qwen-generated documentation)
