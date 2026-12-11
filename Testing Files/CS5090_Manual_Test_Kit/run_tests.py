#!/usr/bin/env python3
"""CS5090 manual CoDocBench maintenance evaluator.

Usage (from this folder):
    py -3.10 run_tests.py --validate
    py -3.10 run_tests.py                         # auto-find submissions
    py -3.10 run_tests.py --file submissions/P01__GPT__human.txt
    py -3.10 run_tests.py --file response.txt --program P01 --model GPT --docs human

The generated code is executed in pytest subprocesses, NOT a security sandbox.
Run only on a disposable offline VM/container without sensitive data.
"""
import argparse
import ast
import csv
import hashlib
import os
import re
import subprocess
import sys
import textwrap
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
SUBMISSIONS = ROOT / 'submissions'
RESULTS = ROOT / 'results'
EXTRACTED = RESULTS / 'extracted_code'
PROGRAMS = {
    'P01': ('count_frames', 'TestCountFrames', 'TestCountFramesFeature'),
    'P03': ('info', 'TestInfo', 'TestInfoFeature'),
    'P04': ('lab2xyz', 'TestLab2Xyz', 'TestLab2XyzFeature'),
    'P05': ('overlay', 'TestAudioOverlay', 'TestAudioOverlayFeature'),
    'P06': ('patch_vary_headers', 'TestPatchVary', 'TestPatchVaryFeature'),
    'P07': ('rotate (skimage)', 'TestRotate', 'TestRotateFeature'),
    'P08': ('scheduler.run', 'TestScheduler', 'TestSchedulerFeature'),
    'P09': ('move', 'TestMove', 'TestMoveFeature'),
    'P10': ('iri_to_uri', 'TestIriToUri', 'TestIriToUriFeature'),
    'P11': ('urlencode', 'TestUrlencode', 'TestUrlencodeFeature'),
}
FUNCTION_NAMES = {
    'P01': 'count_frames', 'P03': 'info', 'P04': 'lab2xyz',
    'P05': 'overlay', 'P06': 'patch_vary_headers', 'P07': 'rotate',
    'P08': 'run', 'P09': 'move', 'P10': 'iri_to_uri', 'P11': 'urlencode',
}
ALLOWED_MODELS = {'gpt', 'qwen', 'claude'}
ALLOWED_DOCS = {'none', 'human', 'gpt', 'qwen', 'claude'}
SUMMARY_FIELDS = [
    'trial_id', 'program_id', 'function_name', 'modifying_model',
    'documentation_condition', 'source_file', 'raw_sha256', 'code_sha256',
    'original_passed', 'original_total', 'original_percent',
    'feature_passed', 'feature_total', 'feature_percent',
    'overall_passed', 'overall_total', 'success', 'status', 'timestamp_utc',
]
DETAIL_FIELDS = ['trial_id', 'program_id', 'modifying_model',
                 'documentation_condition', 'test_group', 'test_name',
                 'passed', 'duration_seconds', 'error']


def sha256(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def extract_python(raw):
    """Extract a single full Python code block without changing its code."""
    m = re.search(r'<CODE>\s*(.*?)\s*</CODE>', raw, flags=re.S | re.I)
    if m:
        raw = m.group(1)
    else:
        fenced = re.findall(r'```(?:python|py)?[ \t]*\n(.*?)\n```', raw,
                            flags=re.I | re.S)
        if len(fenced) == 1:
            raw = fenced[0]
        elif len(fenced) > 1:
            raise ValueError('Several code blocks found. Save the complete response; select one full function without editing it.')
    source = raw.strip() + '\n'
    tree = ast.parse(source)
    return source, tree


def metadata_from_filename(file):
    """P01__GPT__human.txt, or the simpler P01_GPT_human.py."""
    stem = file.stem
    if '__' in stem:
        pieces = stem.split('__')
    else:
        pieces = stem.split('_', 2)
    if len(pieces) < 3:
        return None
    program, model, docs = pieces[:3]
    if (program.upper() not in PROGRAMS or
            model.lower() not in ALLOWED_MODELS or
            docs.lower() not in ALLOWED_DOCS):
        return None
    return program.upper(), model.lower(), docs.lower()


def parse_junit(xml_file):
    if not xml_file.exists():
        return []
    parsed = ElementTree.parse(xml_file)
    out = []
    for t in parsed.iter('testcase'):
        name = t.get('name', '')
        group = 'preservation' if name.startswith('test_R') else 'new_feature'
        failure = t.find('failure')
        error = t.find('error')
        skipped = t.find('skipped')
        problem = failure if failure is not None else error
        if skipped is not None:
            msg = 'SKIPPED: ' + (skipped.get('message') or '')
        elif problem is not None:
            msg = (problem.get('message') or (problem.text or '')).strip()
        else:
            msg = ''
        out.append({'test_group': group, 'test_name': name,
                    'passed': problem is None and skipped is None,
                    'duration_seconds': t.get('time', ''),
                    'error': msg[:1500]})
    return out


def pytest_run(xml_name, selections=None, env_extra=None, timeout=90, test_files=None):
    RESULTS.mkdir(exist_ok=True)
    xml_file = RESULTS / xml_name
    if xml_file.exists():
        xml_file.unlink()
    env = os.environ.copy()
    for key in ('CS5090_CANDIDATE_PATH', 'CS5090_PROGRAM', 'CS5090_FEATURE_NEGATIVE'):
        env.pop(key, None)
    if env_extra:
        env.update(env_extra)
    command = [sys.executable, '-m', 'pytest', '-q', '--disable-warnings',
               '--tb=short', '--junitxml=' + str(xml_file)]
    if selections:
        # Only include the function's class from each test file.
        command += ['-k', ' or '.join(selections)]
    command += test_files or ['tests/test_preservation.py', 'tests/test_features.py']
    try:
        done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                              text=True, timeout=timeout)
        text_output = (done.stdout + '\n' + done.stderr).strip()
        rows = parse_junit(xml_file)
        return done.returncode, rows, text_output, False
    except subprocess.TimeoutExpired:
        return 124, [], 'TIMEOUT after %d seconds' % timeout, True


def run_validation(timeout):
    """Reference validation includes positive and negative controls."""
    print('Validating preserved requirements on original + updated references...')
    ret_p, rows_p, output_p, timed_p = pytest_run('validation_preservation.xml',
                      test_files=['tests/test_preservation.py'], timeout=timeout)
    print('  Preservation:', sum(r['passed'] for r in rows_p), '/', len(rows_p))
    print('Validating new features on historical updated references...')
    ret_f, rows_f, output_f, timed_f = pytest_run('validation_features_updated.xml',
                      test_files=['tests/test_features.py'], timeout=timeout)
    print('  Updated feature:', sum(r['passed'] for r in rows_f), '/', len(rows_f))
    print('Checking that historical originals do NOT satisfy the new feature...')
    ret_n, rows_n, output_n, timed_n = pytest_run('validation_features_original.xml',
                       test_files=['tests/test_features.py'],
                       env_extra={'CS5090_FEATURE_NEGATIVE': '1'}, timeout=timeout)
    negative_by_program = defaultdict(list)
    for row in rows_n:
        classname = row['test_name']
        for pid, (_, _, feature_class) in PROGRAMS.items():
            if feature_class in classname:
                negative_by_program[pid].append(row)
    # Junit test_name lacks classname; derive mapping from test record below if needed.
    # Match by class from JUnit XML directly.
    negative_by_program = defaultdict(list)
    xml = RESULTS / 'validation_features_original.xml'
    if xml.exists():
        for t in ElementTree.parse(xml).iter('testcase'):
            cl = t.get('classname', '')
            for pid, (_, _, feature_class) in PROGRAMS.items():
                if cl.endswith(feature_class):
                    negative_by_program[pid].append(t.find('failure') is not None or t.find('error') is not None)
    undetected = [pid for pid in PROGRAMS if not any(negative_by_program[pid])]
    count_positive = sum(r['passed'] for r in rows_n)
    print('  Original feature:', count_positive, '/', len(rows_n), 'pass (failures are EXPECTED here)')
    print('  Original has at least one missing-feature failure:', 10-len(undetected), '/ 10 programs')
    valid = (ret_p == 0 and len(rows_p) == 80 and
             ret_f == 0 and len(rows_f) == 50 and
             len(rows_n) == 50 and not undetected and
             not timed_p and not timed_f and not timed_n)
    if not valid:
        print('\nVALIDATION FAILED. Review the output before scoring generated code.')
        if ret_p or len(rows_p) != 80:
            print('\nPreservation test errors:\n', output_p[-3200:])
        if ret_f or len(rows_f) != 50:
            print('\nHistorical updated-feature test errors:\n', output_f[-3200:])
        if undetected:
            print('Original code unexpectedly passed all feature tests:', ', '.join(undetected))
    else:
        print('\nPASS: 80/80 reference preservation checks and 50/50 historical updated-feature checks.')
        print('Negative control distinguishes the historical original from the updated version for all ten programs.')
    return 0 if valid else 1


def candidate_summary(program, model, docs, file, timeout):
    trial_id = '%s__%s__%s' % (program, model, docs)
    original_raw = file.read_text(encoding='utf-8-sig')
    record = dict(trial_id=trial_id, program_id=program,
                  function_name=PROGRAMS[program][0], modifying_model=model,
                  documentation_condition=docs, source_file=str(file.resolve()),
                  raw_sha256=sha256(original_raw), code_sha256='',
                  original_passed=0, original_total=4, original_percent='0.0',
                  feature_passed=0, feature_total=5, feature_percent='0.0',
                  overall_passed=0, overall_total=9, success=False,
                  status='not_run', timestamp_utc=datetime.now(timezone.utc).isoformat())
    details = []
    try:
        code, tree = extract_python(original_raw)
        funcs = [x.name for x in tree.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]
        expected = FUNCTION_NAMES[program]
        if expected not in funcs:
            raise ValueError('Expected top-level function %s, found %s' % (expected, funcs))
    except (ValueError, SyntaxError) as ex:
        record['status'] = 'PARSE_ERROR: %s' % str(ex)
        for group, prefix, n in [('preservation', 'R', 4), ('new_feature', 'F', 5)]:
            for i in range(1,n+1):
                details.append({'trial_id':trial_id, 'program_id':program,
                                'modifying_model':model, 'documentation_condition':docs,
                                'test_group':group, 'test_name':'parse_%s%d' % (prefix,i),
                                'passed':False, 'duration_seconds':0,
                                'error':str(ex)[:1500]})
        return record, details
    record['code_sha256'] = sha256(code)
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    code_path = EXTRACTED / (trial_id + '.py')
    code_path.write_text(code, encoding='utf-8')
    env = {'CS5090_CANDIDATE_PATH': str(code_path.resolve()), 'CS5090_PROGRAM': program}
    _, pytest_rows, output, timed_out = pytest_run(
        trial_id + '.xml',
        selections=[PROGRAMS[program][1], PROGRAMS[program][2]],
        env_extra=env, timeout=timeout)
    for t in pytest_rows:
        details.append({'trial_id':trial_id,'program_id':program,
                        'modifying_model':model,'documentation_condition':docs,
                        **t})
    by_grp = defaultdict(list)
    for r in pytest_rows:
        by_grp[r['test_group']].append(r)
    p = by_grp['preservation']
    f = by_grp['new_feature']
    record.update(original_passed=sum(x['passed'] for x in p),
                  feature_passed=sum(x['passed'] for x in f),
                  original_percent=round(100*sum(x['passed'] for x in p)/4,1),
                  feature_percent=round(100*sum(x['passed'] for x in f)/5,1),
                  overall_passed=sum(x['passed'] for x in pytest_rows))
    if timed_out:
        record['status'] = 'TIMEOUT'
    elif len(p) != 4 or len(f) != 5:
        record['status'] = 'TEST_RUN_ERROR (expected 4+5 tests; got %d+%d). %s' % (len(p),len(f),output[-300:])
    else:
        record['status'] = 'tested'
    record['success'] = (record['status']=='tested' and record['original_passed']==4 and record['feature_passed']==5)
    if timed_out or record['status'].startswith('TEST_RUN_ERROR'):
        print('  Test execution warning:', record['status'])
    return record, details


def update_reports(results, details):
    summary_file = RESULTS / 'summary.csv'
    details_file = RESULTS / 'test_details.csv'
    existing = {x['trial_id']:x for x in read_csv(summary_file)}
    for row in results:
        existing[row['trial_id']] = row
    write_csv(summary_file, [existing[k] for k in sorted(existing)], SUMMARY_FIELDS)
    old = {(x['trial_id'],x['test_name']):x for x in read_csv(details_file)}
    for row in details:
        old[(row['trial_id'],row['test_name'])] = row
    write_csv(details_file, [old[k] for k in sorted(old)], DETAIL_FIELDS)
    aggregate = defaultdict(list)
    for x in existing.values():
        aggregate[(x['modifying_model'],x['documentation_condition'])].append(x)
    agg_rows = []
    for (model,docs), items in sorted(aggregate.items()):
        successes = sum(str(x['success']).lower()=='true' for x in items)
        agg_rows.append(dict(modifying_model=model, documentation_condition=docs,
                             trials=len(items), all_tests_successful=successes,
                             success_percent=round(100*successes/len(items),1),
                             preservation_percent=round(sum(float(x['original_percent']) for x in items)/len(items),1),
                             new_feature_percent=round(sum(float(x['feature_percent']) for x in items)/len(items),1)))
    write_csv(RESULTS/'summary_by_condition.csv', agg_rows,
              ['modifying_model','documentation_condition','trials','all_tests_successful',
               'success_percent','preservation_percent','new_feature_percent'])


def main():
    parser = argparse.ArgumentParser(description='One-command CS5090 original-behavior and maintenance-feature test suite')
    parser.add_argument('--validate', action='store_true', help='Verify historical original + updated reference implementations first')
    parser.add_argument('--list', action='store_true', help='List the 10 research function IDs')
    parser.add_argument('--file', type=Path, help='Single generated .py or .txt response')
    parser.add_argument('--program', choices=list(PROGRAMS), help='Program ID when --file has a nonstandard name')
    parser.add_argument('--model', choices=sorted(ALLOWED_MODELS), help='Modifying AI model when --file has a nonstandard name')
    parser.add_argument('--docs', choices=sorted(ALLOWED_DOCS), help='Documentation source when --file has a nonstandard name')
    parser.add_argument('--timeout', type=int, default=90, help='Seconds allowed per candidate (default: 90)')
    args = parser.parse_args()
    if args.list:
        for pid,(name,_,_) in PROGRAMS.items():
            print(pid, ' ', name)
        return 0
    if args.validate:
        return run_validation(args.timeout)
    files = [args.file] if args.file is not None else sorted(
        x for x in SUBMISSIONS.iterdir()
        if x.is_file() and x.suffix.lower() in ('.py','.txt','.md')
        and metadata_from_filename(x) is not None)
    if not files:
        print('No submissions found yet. Save your first response as:')
        print('  submissions/P01__GPT__human.txt')
        print('Then run: py -3.10 run_tests.py')
        print('Run the reference check first: py -3.10 run_tests.py --validate')
        return 0
    run_rows=[];test_rows=[];bad=0
    for file in files:
        if not file.exists():
            print('File not found:',file)
            bad+=1;continue
        meta = (args.program,args.model,args.docs) if args.program and args.model and args.docs else metadata_from_filename(file)
        if meta is None or any(x is None for x in meta):
            print('SKIPPED nonstandard filename:',file.name)
            print('  Rename e.g. P01__GPT__human.txt, or use --file FILE --program P01 --model gpt --docs human')
            bad+=1;continue
        pid,model,docs=meta
        print('Testing %-20s  %s  with %s docs' % (file.name,pid,docs))
        try:
            result,details=candidate_summary(pid,model,docs,file,args.timeout)
            print('  Preservation: %d/4   New feature: %d/5   Overall: %d/9   %s' %
                  (result['original_passed'],result['feature_passed'],result['overall_passed'],
                   'PASS' if result['success'] else 'FAIL'))
            if result['status'] != 'tested':
                print('  Status:',result['status'])
                bad+=1
            run_rows.append(result);test_rows.extend(details)
        except Exception as ex:
            print('  ERROR:',str(ex))
            bad+=1
    if run_rows:
        update_reports(run_rows,test_rows)
        print('\nSaved results/summary.csv, results/test_details.csv, results/summary_by_condition.csv')
        print('Preserved candidate code snapshots: results/extracted_code/')
    return 1 if bad else 0


if __name__=='__main__':
    sys.exit(main())
