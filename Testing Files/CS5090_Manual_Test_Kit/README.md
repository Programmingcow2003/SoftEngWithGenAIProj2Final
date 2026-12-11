# CS5090: One-command manual maintenance experiment test kit

## Start here (Windows, Python 3.10)

**First time:** Double-click `INSTALL.bat` to install the test dependencies.

**Before testing model answers:** Double-click `VALIDATE.bat`.

**To score all model answers:** Double-click `RUN_ALL.bat`.

Prefer PowerShell? The equivalent commands, run from this folder, are:

```powershell
py -3.10 -m pip install -r requirements.txt
py -3.10 run_tests.py --validate
py -3.10 run_tests.py
```

The last command automatically tests every correctly named `.py` or `.txt` answer in the `submissions` folder. It never edits an AI response or fixes its mistakes.

**Security:** AI-generated Python is executable code. The runner uses separate Python processes with a 90-second timeout, **not a sandbox**. Run the kit inside a disposable VM/container with no network, credentials, or sensitive files, particularly when scoring unknown model outputs. Do not assume the timeout makes it safe.

**The download contains no pre-filled AI trial responses or fabricated AI scores.** Historical updated functions appear only in `functions/` as reference controls, not as generated submissions.

## Put a new ChatGPT/Qwen answer into the test suite

1. In a new, unpersonalized chat, give the modifying model your standardized prompt, **the original function**, **one maintenance task**, and **only the selected documentation**. Do not give it tests, original requirement checklists, or historical updated code.
2. Copy the **first complete response** without corrections. Save it as UTF-8 text in `submissions/`, e.g. `P01__GPT__human.txt`. You can also save a `.py` file.
3. Run `RUN_ALL.bat` or `py -3.10 run_tests.py`.
4. Open `results/summary.csv` (one row per trial), `results/test_details.csv` (individual tests), and `results/summary_by_condition.csv` (aggregate model/documentation comparisons).

**Naming pattern:** `P##_MODIFYINGMODEL_DOCUMENTATIONSOURCE.txt`, with **two underscores between fields**:

- `P01__GPT__none.txt` — GPT modifies `count_frames`, no docs.
- `P01__GPT__human.txt` — GPT modifies `count_frames`, original historical documentation.
- `P01__GPT__gpt.txt` — GPT modifies `count_frames`, GPT docs.
- `P01__Qwen__gpt.txt` — Qwen modifies `count_frames`, GPT docs.
- `P06__Qwen__qwen.py` — Qwen modifies `patch_vary_headers`, Qwen docs.

Allowed modifying models: `GPT`, `Qwen`, `Claude`. Allowed documentation sources: `none`, `human`, `gpt`, `qwen`, `claude` (case-insensitive).

The runner accepts bare Python code, one fenced ` ```python ` block, or `<CODE>...</CODE>` delimiters. It saves the extracted code separately in `results/extracted_code/`, checks its syntax and expected function name, then runs the **same tests** for every condition. **Raw response is never overwritten**. Parsing errors count as failed trials. Multiple code blocks are rejected rather than cherry-picked.

For a single file with a custom filename:

```powershell
py -3.10 run_tests.py --file "C:\my_folder\answer.txt" --program P01 --model gpt --docs human
```

To see IDs: `py -3.10 run_tests.py --list`.

## What the scores mean

Each function has **four original-behavior tests (R1-R4)** and **five new-feature tests (F1-F5)**.

- **Preservation**: number of original tests passed, out of 4.
- **New feature**: number of maintenance-feature tests passed, out of 5.
- **Full success**: all **9/9** tests passed in that trial.
- **Study's primary outcome**: percentage of full-success trials in each model/documentation condition.

The original and historical updated references are kept under `functions/` **for research validation, not for model prompts**. `VALIDATE.bat` checks 80 original-behavior instances (4 requirements × 10 functions × 2 versions) and 50 updated-feature checks (5 × 10). The old functions should fail at least one feature test for every program. On the build environment the references passed 80/80 preservation and 50/50 updated-feature tests; 38/50 original-feature checks failed as expected. Re-run `VALIDATE.bat` on your machine before interpreting scores.

The tests use mocked FFmpeg, mocked model catalog downloads, synthetic audio/image data, and temporary filesystem paths. They do **not** prove full integration compatibility with each historical project. Some tests check a method signature, and others exercise observable behavior; examine failures before making strong claims. Short maintenance tasks are interpreted behaviorally (e.g. either FFmpeg `-c copy` or `-c:v copy` meets the stream-copy requirement), not compared literally with the historical diff.

## Your ten program IDs

| ID | Original function | Maintenance feature |
| --- | --- | --- |
| P01 | `count_frames` | Optional faster FFmpeg stream-copy mode |
| P03 | `info` | Optional names-only catalog listing |
| P04 | `lab2xyz` | Optional illuminant and observer |
| P05 | `overlay` | Optional background gain while overlaying |
| P06 | `patch_vary_headers` | Wildcard `*` handling |
| P07 | `rotate` (scikit-image) | Optional custom rotation center |
| P08 | `run` (scheduler) | Nonblocking mode returns remaining delay |
| P09 | `move` | Optional custom copy function |
| P10 | `iri_to_uri` | Django lazy Promise input |
| P11 | `urlencode` | Optional custom quoting function |

**P02** is the extra `vpype.rotate` and is **excluded**, per your intended ten-function design. Keep IDs unchanged.

## Research protocol and limitations

- Use **one fresh chat/session per trial**, one uncorrected first attempt, and the **same prompt/task/code** when comparing documentation conditions. Use original source snippets without embedded original docstrings; historical documentation is passed separately only in the human condition.
- Keep your historical human baseline from `expierement_functions.csv → original_documentation`, not the expanded `human_documentation` entries. Do not alter those originals.
- Keep tests and requirements secret from modifying models; don't paste the `tests/` or `functions/*_updated.py` contents into prompts. Model outputs may contain docstrings; do not strip or edit them before scoring.
- The uploaded requirements sheet had **nine named functions**, with `overlay` missing and `iri_to_uri` R4 blank. We included the previously discussed `overlay` requirements and a fourth URI output requirement. See `requirements_map.csv` and confirm those interpretations before freezing the test suite.
- The full proposal specifies **three modifying models × five documentation conditions × ten functions = 150 trials**. If you use only GPT/Qwen with none/human/GPT/Qwen documentation, that's **80 trials**, a reduction you must explicitly document. `trial_plan_80.csv` and `trial_plan_150.csv` are included.
- The formal proposal also requires a **manual accuracy review of generated documentation**, scoring every R1-R4 as *correct*, *incorrect*, or *missing*. Use `documentation_review_template.csv`; this automated suite measures **code**, not documentation accuracy.
- Record the exact model version, prompt, date, original documentation file, and model settings in your research log; filenames only identify the family and documentation condition. Don't use test outcomes to iteratively revise only some responses.

Test suite baseline validation is independent of model performance. Passing the tests indicates success **under these selected fixtures**, not proof of correctness for all possible inputs.
