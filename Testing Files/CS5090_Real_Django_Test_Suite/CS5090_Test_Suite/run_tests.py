#!/usr/bin/env python3
"""Reproduce both complete test passes and export Excel-compatible results.
Run only reviewed code. Subprocess isolation is NOT a security sandbox.
"""
import argparse, csv, hashlib, json, os, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
from portable_workbook import write_workbook
import test_functions as t
import real_django
ROOT=Path(__file__).resolve().parent
KEYS=('R1','R2','R3','R4','CHANGE')
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def score(rs):
    # Independently derive group scores from individual outcomes (not suite.summarize).
    groups={}
    for key in KEYS:
        statuses={r['result'] for r in rs if r['requirement']==key}
        groups[key]='ERROR' if not statuses or 'ERROR' in statuses else ('FAIL' if 'FAIL' in statuses else 'PASS')
    return groups

def verify(first,second,inputs,partial=False):
    out=[]
    def check(label,expected,actual):out.append({'check':label,'expected':str(expected),'observed':str(actual),'result':'PASS' if expected==actual else 'FAIL'})
    def index(rows,keys):
        d={tuple(r[k] for k in keys):r for r in rows}
        if len(d)!=len(rows):raise ValueError('Duplicate verification key: '+str(keys))
        return d
    a=read(first/'Combined_Test_Summary.csv');b=read(second/'Combined_Test_Summary.csv')
    ai=index(a,['candidate_id']);bi=index(b,['candidate_id']);check('Same candidate IDs in both passes',set(ai)==set(bi),True)
    d1=read(first/'Combined_Test_Details.csv');d2=read(second/'Combined_Test_Details.csv');di1=index(d1,['candidate_id','requirement','test']);di2=index(d2,['candidate_id','requirement','test'])
    check('Identical named primary test keys',set(di1)==set(di2),True)
    check('Identical individual primary outcomes',len(di1),sum(k in di2 and r['result']==di2[k]['result'] for k,r in di1.items()))
    for filename,keys in [('Validation_Results.csv',['candidate_id']),('Audio_Integration_Results.csv',['candidate_id','requirement','test'])]:
        x=index(read(first/filename),keys);y=index(read(second/filename),keys)
        check(filename+' same keys',set(x)==set(y),True)
        check(filename+' identical outcomes',len(x),sum(k in y and r['result']==y[k]['result'] for k,r in x.items()))
    groups=defaultdict(list)
    for r in d1:groups[r['candidate_id']].append(r)
    source={}
    for p in inputs:
        for r in read(p):
            if r['status']=='completed':source[f'{r["model"]}:{t.normalize(r["function"])}:{r["documentation_source"]}']=r
    for key,r in ai.items():
        cid=key[0];scores=score(groups[cid]);same=key in bi and all(r[k]==bi[key][k] for k in (*KEYS,'code_sha256','requirements_passed','all_passed'))
        exact=sha(r['modified_function'])==r['code_sha256']
        if r['kind']=='model_modified':exact=exact and r['modified_function']==source[cid]['modified_function'] and r['prompt_sha256']==source[cid]['prompt_sha256']
        count=sum(scores[k]=='PASS' for k in KEYS[:4]);full='YES' if all(scores[k]=='PASS' for k in KEYS) else ('ERROR' if 'ERROR' in scores.values() else 'NO')
        check(cid+' repeat, raw source and independent scoring',True,same and exact and all(scores[k]==r[k] for k in KEYS) and count==int(r['requirements_passed']) and full==r['all_passed'])
    reqs=read(ROOT/'inputs/codocbench_original_requirements.csv');seen=set()
    for r in reqs:
        n=t.normalize(r['function'].split(' — ')[-1]);k=r['requirement_id'];seen.add((n,k))
        check(n+' '+k+' requirement text and test mapping',True,t.REFERENCES[n]['requirements'][int(k[1])-1]==k+': '+r['original_requirement'] and bool(t.CASES[n][k]))
    check('Requirement specification coverage',40,len(seen))
    expected_functions=set(t.REFERENCES)-({'iri_to_uri'} if partial else set())
    check('Executed function coverage',sorted(expected_functions),sorted({r['function'] for r in a}))
    for cid,r in source.items():
        if t.normalize(r['function']) in expected_functions:
            check(cid+' included in primary results',True,(cid,) in ai)
    check('Django mode consistent across passes',True,all(json.loads((d/'environment.json').read_text())['partial_without_django']==partial for d in (first,second)))
    check('Change coverage',10,sum(bool(t.CASES[n]['CHANGE']) for n in t.REFERENCES))
    check('Primary fixture/infrastructure errors',0,sum(r['result']=='ERROR' for r in d1))
    check('Historical and mutation validation failures',0,sum(r['result']!='PASS' for r in read(first/'Validation_Results.csv')))
    check('Audio primary vs real PCM mismatches',0,sum(r['result']!='PASS' for r in read(first/'Input_Audit.csv') if r['check']=='real PCM audio agreement'))
    return out

def aggregate(rows):
    n=len(rows);rp=sum(int(r['requirements_passed']) for r in rows);cp=sum(r['CHANGE']=='PASS' for r in rows);full=sum(r['all_passed']=='YES' for r in rows);errors=sum(int(r['requirements_errors']) for r in rows);ce=sum(r['CHANGE']=='ERROR' for r in rows)
    return [n,rp,4*n,rp/(4*n) if n else None,cp,cp/n if n else None,full,full/n if n else None,errors,ce]
METRICS=['Trials','Req passed','Req total','Req rate','Change passed','Change rate','Full success','Full rate','Req errors','Change errors']
def report_tables(first,verification):
    rows=read(first/'Combined_Test_Summary.csv');availability=read(first/'Trial_Availability.csv');models=list(dict.fromkeys(r['model'] for r in rows));model_rows=[r for r in rows if r['kind']=='model_modified'];model_names=list(dict.fromkeys(r['model'] for r in model_rows));common=set.intersection(*[{(r['function'],r['documentation_source']) for r in model_rows if r['model']==m} for m in model_names])
    def group(fields,rs):
        g=defaultdict(list)
        for r in rs:g[tuple(r[k] for k in fields)].append(r)
        return [list(k)+aggregate(v) for k,v in g.items()]
    overview=[['Modifying source']+METRICS]+group(['model'],rows)
    coverage=[['Model','Completed responses','Evaluated responses','API error/other','Missing','Planned']]
    for m in model_names:
        c=Counter(r['status'] for r in availability if r['model']==m);coverage.append([m,c['completed'],sum(r['model']==m for r in model_rows),sum(c.values())-c['completed']-c['missing'],c['missing'],sum(c.values())])
    tables={'Overview':overview,'By documentation':[['Model','Documentation']+METRICS]+group(['model','documentation_source'],model_rows),'By function':[['Model','Function']+METRICS]+group(['model','function'],rows),'Matched model trials':[['Model']+METRICS]+group(['model'],[r for r in model_rows if (r['function'],r['documentation_source']) in common]),'Coverage':coverage}
    tables['Sensitivity no IRI']=[['Model']+METRICS]+group(['model'],[r for r in rows if r['function']!='iri_to_uri'])
    common_functions=set.intersection(*[{r['function'] for r in model_rows if r['model']==m and r['documentation_source']==doc} for m in model_names for doc in ('N/A','Human','ChatGPT','Qwen','Gemini')])
    tables['Balanced documentation']=[['Model','Documentation']+METRICS]+group(['model','documentation_source'],[r for r in model_rows if r['function'] in common_functions])
    iri=[r for r in rows if r['function']=='iri_to_uri']
    env=json.loads((first/'environment.json').read_text())
    tables['Django integration']=[['Model','Documentation','R1','R2','R3','R4','CHANGE','Django version']]+[[r['model'],r['documentation_source'],*[r[k] for k in KEYS],env['django']] for r in iri]
    if not iri:tables['Django integration'].append(['NOT RUN','Real Django unavailable',None,None,None,None,None,None])
    def tab(name,rs,drop=()):
        fields=[k for k in rs[0] if k not in drop];tables[name]=[fields]+[[r[k] for k in fields] for r in rs]
    tab('Trials',rows,('modified_function',));tab('Individual tests',read(first/'Combined_Test_Details.csv'));tab('Validation',read(first/'Validation_Results.csv'));tab('Double checks',verification);tab('Trial availability',availability);tab('Audio integration',read(first/'Audio_Integration_Results.csv'));tab('Input audit',read(first/'Input_Audit.csv'));tab('Requirements',read(ROOT/'inputs/codocbench_original_requirements.csv'))
    tables['Read me']=[['Item','Explanation'],['Scoring','PASS only if every case in a group passes. Full success = R1–R4 and CHANGE all PASS.'],['Denominators','Completed responses only; API errors and missing trials reported separately.'],['Matched model trials',f'{len(common)} shared completed function/documentation pairs per model.'],['Human developer','Historical updated code, positive control; not a blind human experiment.'],['Historical original','Should pass R1–R4; CHANGE fails except IRI in real Django (already supported). A lazy-rejection mutation supplies the IRI negative control.'],['Scope','Original assertions retained; IRI CHANGE uses an actual Django lazy object. Real PCM audio supplements; FFmpeg/catalog and other fixtures retained.'],['Repeat','Independent processes per candidate; two complete runs, compare group and case outcomes.'],['Source code','Exact unmodified model responses in input CSVs and Combined_Test_Summary.csv.'],['Limits','Django IRI behavior evaluated against modern pinned version, not exact historical release; FFmpeg/catalog simulated. Unknown helpers not invented.'],['Run mode','PARTIAL: IRI entirely omitted' if env['partial_without_django'] else 'FULL: real Django '+env['django']],['Sensitivity','Exclude IRI because the unmodified historical function already satisfies the tested change under modern Django.'],['Balanced documentation',f'{len(common_functions)} functions shared across all model/documentation conditions: '+', '.join(sorted(common_functions))],['Environment',json.dumps(env,ensure_ascii=False)]]
    return tables

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',nargs='+',type=Path,default=sorted((ROOT/'inputs').glob('*Maintenance_Results.csv')));p.add_argument('--out',type=Path,default=ROOT/'results');p.add_argument('--jobs',type=int,default=4);p.add_argument('--timeout',type=int,default=45);p.add_argument('--without-django',action='store_true',help='Partial validation only; omit all IRI trials and controls');a=p.parse_args();
    if not a.without_django:
        try: real_django.preflight()
        except (ImportError,RuntimeError,AssertionError) as e: p.exit(2,f'Real Django required: {e}\nRun python -m pip install -r requirements.txt\n')
    elif a.out==ROOT/'results':a.out=ROOT/'partial_results'
    a.out=a.out.resolve();inputs=[x.resolve() for x in a.csv];a.out.mkdir(parents=True,exist_ok=True)
    dirs=[a.out/'pass1',a.out/'pass2'];env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    for i,d in enumerate(dirs,1):
        d.mkdir(exist_ok=True);print(f'\n=== INDEPENDENT PASS {i}/2 ===',flush=True)
        cmd=[sys.executable,str(ROOT/'run_all_tests.py'),'--csv',*map(str,inputs),'--out',str(d),'--jobs',str(a.jobs),'--timeout',str(a.timeout)]
        if a.without_django:cmd.append('--without-django')
        rc=subprocess.call(cmd,env=env)
        if rc:raise SystemExit(f'Pass {i} returned {rc}; inspect {d} before using any scores.')
    verification=verify(*dirs,inputs,partial=a.without_django);write(a.out/'Double_Checks.csv',verification)
    tables=report_tables(dirs[0],verification)
    for sheet in ('Overview','By documentation','By function','Matched model trials','Coverage','Sensitivity no IRI','Balanced documentation','Django integration'):
        header,*data=tables[sheet];write(a.out/(sheet.replace(' ','_')+'.csv'),[dict(zip(header,row)) for row in data])
    write_workbook(a.out/'Maintenance_Test_Results.xlsx',tables)
    print('Double-check results:',Counter(r['result'] for r in verification));print('Excel workbook:',a.out/'Maintenance_Test_Results.xlsx')
    if any(r['result']!='PASS' for r in verification):return 1
    return 0
if __name__=='__main__':sys.exit(main())
