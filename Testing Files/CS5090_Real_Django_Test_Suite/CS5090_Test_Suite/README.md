# CS5090 maintenance evaluation — real Django edition

## Quick start (Windows, macOS, Linux)

Extract the entire ZIP, preferably into a folder outside OneDrive. Open a terminal in `CS5090_Test_Suite` (the folder containing `run_tests.py`). Use Python 3.10–3.13. Python 3.10.11 and Django 5.2.20 match the previously reported real-Django test on the user's computer.

```cmd
python -m pip install -r requirements.txt
python run_tests.py
```

On Windows, after installing dependencies, you can double-click `run_tests.bat` instead. Close the output workbook in Excel before rerunning. No API key, GPU, Ollama, database, Django server, or external model calls are needed.

The default run requires Django **5.2.20**, verifies the actual `Promise`, `force_bytes`, and `force_str` behavior, and stops before scoring if the dependency is missing or mismatched. It does NOT silently substitute a simulated Django dependency. `results/Maintenance_Test_Results.xlsx` is the main output; CSVs and two independently executed passes are preserved alongside it. New CSVs may be supplied with `python run_tests.py --csv path1.csv path2.csv path3.csv`. With defaults, the bundled latest inputs are used. Do not run Python with optimization (`-O`), because assertions are used for evaluation.

## Experimental coverage

Bundled inputs: 48 completed GPT, 48 completed Gemini, and 48 completed Qwen trials (144 model responses total). There are 10 original historical implementations and 10 historical human updates. All 164 implementations are evaluated on R1–R4 and the maintenance change. Six planned conditions are absent: GPT/Qwen documentation for overlay under each of three modifying models. The workbook distinguishes completed responses, evaluated responses, missing trials, and any request errors. API failures are not scored as code failures.

Each implementation is loaded afresh for each case, with a separate candidate process and timeout. Two full independent runs compare named test outcomes, code hashes, prompt hashes, and independently recomputed scores. Human-written updates serve as positive reference controls (not blind human participants). The original code is a negative control for nine maintenance tasks, and passes the IRI lazy-string behavior under modern Django. An additional intentionally lazy-rejecting IRI mutation acts as a negative control for the real Django feature. The 40 original requirement mutation controls are retained. The original test_functions.py is byte-for-byte unchanged; real_django.py reuses all four original IRI assertions and replaces only the simulated lazy object with a real Django object. Candidate imports for IRI use installed modules directly. Missing/invalid candidate APIs after dependency preflight are candidate failures, not repaired by the runner. For the remaining nine functions the previous fixture-aware adapter and real PCM supplemental audio tests are retained. Raw candidate code is not edited (one enclosing Markdown code fence may be removed by the original extractor).

## Scoring and report

- Requirement preservation: passed R1–R4 groups / total requirement groups.
- Feature success: maintenance change passes / evaluated trials.
- Full success: all R1–R4 and CHANGE pass / evaluated trials.
- Group passes only if every case in that group passes. Execution/infrastructure errors are distinct from failures, and validation disagreement makes the runner exit unsuccessfully.
- Overview: full real-Django results on a complete run; By documentation and By function: condition/function breakdowns; Matched model trials: common model prompts; Balanced documentation: only functions present for all model/documentation combinations; Sensitivity no IRI: excludes IRI altogether; Django integration: separate real-Django scores; Coverage: missing/unexecuted requests; Trials, Individual tests, Validation, Double checks, Input audit, Requirements and Audio integration: audit trail.
- IRI is included in full behavior scores but is not a discriminating new-feature task in modern Django; use the sensitivity analysis when interpreting maintenance improvement. It is not claimed that this behavior existed in every historical Django release.

## Verification performed before delivery

The current execution environment cannot install Django: the package index is unavailable. Therefore the delivered local results are **partial**, not a new real-Django run. The optional explicit command `python run_tests.py --without-django` omits ALL IRI implementations and IRI mutation controls, never uses simulated Django scores, and saves to `partial_results/` by default. This mode was run twice: 147 implementations per pass (129 model, 9 human, 9 original), 752 individual primary cases per pass, 132 supplemental audio cases per pass, 57 validation controls per pass; all 330 cross-checks passed. All 144 raw responses and their request prompts were verified, including exact cross-model prompts. The default missing-Django preflight correctly exited with status 2. The full real-Django path remains to be executed on a computer with Django installed. The previous 16 user-reported Django results and the code comparison are recorded in `prior_django_evidence.csv`; they are NOT incorporated into the locally executed primary workbook. The new Gemini/Gemini IRI implementation is AST-equivalent to the earlier Gemini/ChatGPT implementation, but still needs its own direct test. This package preserves all inputs and the original test assertions. The optional partial results are a separate sensitivity analysis and must not be confused with the final full run.

## Limitations and safe execution

Passing tests is evidence of the selected behavioral requirements, not proof of all possible behavior. Django is real for IRI only. FFmpeg process outputs, remote catalog requests, scheduler events, and several other dependency interfaces are fixtures; audio supplemental tests use real pydub/PCM. Historical dependency versions may differ. Tests were informed by historical code. The full real-Django run is designed for Windows but the new integrated runner has not been executed on Windows here. Review all model-generated code before execution. Processes and timeouts are NOT a security sandbox; run in an isolated environment without sensitive files or credentials. On Windows, install the pinned dependencies and run the default command rather than using partial mode for final reporting.
