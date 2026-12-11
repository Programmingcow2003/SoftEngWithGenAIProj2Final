#!/usr/bin/env python3
"""Evaluate historical human updates and model outputs with the same behavioral tests.
Run only reviewed code. Subprocess isolation is not a security sandbox.
"""
import argparse, ast, csv, hashlib, json, os, subprocess, sys, tempfile, inspect, multiprocessing
from contextlib import contextmanager
import types
from pathlib import Path
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import test_functions as t
import run_maintenance_audit as adapter
import audio_integration_check as audio
import real_django
ROOT=Path(__file__).resolve().parent
KEYS=('R1','R2','R3','R4','CHANGE')
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(path,rows):
    if rows:t.write_csv(path,rows,list(dict.fromkeys(k for row in rows for k in row)))
def verify_inputs(paths,dataset):
    raw=read(dataset);items=[];audit=[];groups=[]
    for name,r in t.REFERENCES.items():
        matches=[(i,x) for i,x in enumerate(raw,1) if x['new_code']==r['updated']];assert len(matches)==1,name
        i,x=matches[0];assert ast.dump(ast.parse(x['original_code']))==ast.dump(ast.parse(r['original'])),name
        for role,col,model in [('historical_original','original_code','Historical original'),('human_modified','new_code','Human developer')]:
            items.append(dict(candidate_id=f'{role}:{name}',kind=role,model=model,function=name,documentation_source='not applicable',source_file=dataset.name,csv_row=i+1,workbook_row='',prompt_sha256='',code=x[col]))
        audit.append(dict(check='historical source',function=name,source=dataset.name,result='PASS',detail=f'Row {i+1}: exact historical update; original AST equivalent to embedded reference'))
    availability=[];seen_models=set()
    for path in paths:
        prompts={};seen=set();models=set()
        for i,r in enumerate(read(path),2):
            name=t.normalize(r['function']);condition=r['documentation_source'];key=(name,condition)
            assert name in t.REFERENCES and key not in seen,(path,key)
            seen.add(key);models.add(r['model'])
            code=r['modified_function'];prompt=r['prompt'];assert digest(prompt)==r['prompt_sha256'],(path,i,'prompt hash')
            q=json.loads(r['request_json'])
            request_text=q['messages'][0]['content'] if 'messages' in q else ''.join(p['text'] for p in q['contents'][0]['parts'])
            assert request_text==prompt,(path,i,'request prompt')
            marker='Python Function\n______________________________\n';assert marker in prompt
            assert ast.dump(ast.parse(t.extract_code(prompt.split(marker,1)[1])))==ast.dump(ast.parse(t.REFERENCES[name]['original'])),key
            prompts[key]=prompt
            availability.append(dict(model=r['model'],function=name,documentation_source=condition,status=r['status'],source_file=path.name,csv_row=i,error=r.get('error','')))
            if r.get('status')!='completed':
                audit.append(dict(check='uncompleted request',function=name,source=path.name,result='NOT TESTED',detail=f'Row {i}: {r.get("error","")}'))
                continue
            j=json.loads(r['response_json'])
            if 'choices' in j: actual=j['choices'][0]['message']['content']
            elif 'message' in j: actual=j['message']['content']
            else: actual=''.join(p.get('text','') for p in j['candidates'][0]['content']['parts'] if not p.get('thought'))
            assert actual==code,(path,i,'response mismatch')
            items.append(dict(candidate_id=f'{r["model"]}:{name}:{condition}',kind='model_modified',model=r['model'],function=name,documentation_source=condition,source_file=path.name,csv_row=i,workbook_row=r['workbook_row'],prompt_sha256=r['prompt_sha256'],code=code))
            audit.append(dict(check='model source and prompt integrity',function=name,source=path.name,result='PASS',detail=f'Row {i}: prompt SHA-256, request prompt, raw response and original code AST verified'))
        assert len(models)==1 and not models & seen_models,(path,models)
        seen_models.update(models);model=next(iter(models));groups.append((model,prompts))
        for name in t.REFERENCES:
            for condition in ('N/A','Human','ChatGPT','Qwen','Gemini'):
                if (name,condition) not in seen:availability.append(dict(model=model,function=name,documentation_source=condition,status='missing',source_file=path.name,csv_row='',error='No row in supplied file'))
    for i,(a,pa) in enumerate(groups):
        for b,pb in groups[i+1:]:
            shared=pa.keys() & pb.keys()
            assert all(pa[k]==pb[k] for k in shared),f'Model prompts differ: {a} / {b}'
            audit.append(dict(check='cross-model prompt equality',function='all',source=f'{a} / {b}',result='PASS',detail=f'{len(shared)} exact matched request prompts'))
    return items,audit,availability

def evaluate_audio(code):
    results=[]
    for req,name,test in audio.cases():
        try:f,_,_=adapter.import_adapter('overlay',code,real_audio=True);detail=test(f);status='PASS'
        except (ImportError,ModuleNotFoundError) as e:status='ERROR';detail=f'{type(e).__name__}: {e}'
        except Exception as e:status='FAIL';detail=f'{type(e).__name__}: {e}'
        results.append(dict(requirement=req,test=name,result=status,detail=detail))
    return results

def worker(inp,out):
    data=json.loads(Path(inp).read_text(encoding='utf-8'));name=data['name'];code=data['code']
    res={'primary':real_django.evaluate(code) if name=='iri_to_uri' else t.evaluate(name,code),'audio':evaluate_audio(code) if name=='overlay' else []}
    Path(out).write_text(json.dumps(res),encoding='utf-8')

def fork_worker(inp,out,cwd,env):
    os.chdir(cwd);os.environ.clear();os.environ.update(env)
    worker(inp,out)

@contextmanager
def execution_pool(jobs):
    # Linux/macOS fork: preload heavy libraries and create fresh child for each
    # candidate; no concurrent threads in parent. Windows uses fresh subprocesses.
    if sys.platform.startswith('linux'):
        import numpy, skimage.transform
        yield types.SimpleNamespace(map=lambda f,items:map(f,items))
    else:
        with ThreadPoolExecutor(max_workers=jobs) as pool:yield pool

def execute(item,timeout):
    name=item['function'];code=item['code']
    with tempfile.TemporaryDirectory(prefix='cs5090_') as tmp:
        inp=Path(tmp)/'input.json';out=Path(tmp)/'output.json';inp.write_text(json.dumps({'name':name,'code':code}),encoding='utf-8')
        env={k:v for k,v in os.environ.items() if not any(word in k.upper() for word in ('API_KEY','TOKEN','SECRET','PASSWORD'))};env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        try:
            if sys.platform.startswith('linux'):
                p=multiprocessing.get_context('fork').Process(target=fork_worker,args=(str(inp),str(out),tmp,env));p.start();p.join(timeout)
                if p.is_alive():p.kill();p.join();raise RuntimeError('Worker timed out')
                if p.exitcode or not out.exists():raise RuntimeError(f'Worker exited {p.exitcode}')
            else:
                p=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(inp),str(out)],cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',timeout=timeout)
                if p.returncode or not out.exists():raise RuntimeError(f'Worker exited {p.returncode}: {p.stderr[-1200:]}')
            return json.loads(out.read_text(encoding='utf-8'))
        except (subprocess.TimeoutExpired,RuntimeError,ValueError) as exc:
            return dict(primary=[dict(requirement=k,test='worker',result='ERROR',detail=str(exc)) for k in KEYS],audio=[])

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--csv',nargs='+',type=Path,default=sorted((ROOT/'inputs').glob('*Maintenance_Results.csv')));parser.add_argument('--dataset',type=Path,default=ROOT/'inputs/expierement_functions.csv');parser.add_argument('--out',type=Path,default=ROOT/'results');parser.add_argument('--jobs',type=int,default=4);parser.add_argument('--timeout',type=int,default=45);parser.add_argument('--without-django',action='store_true',help='Partial validation only: omit iri_to_uri entirely');parser.add_argument('--worker',nargs=2,help=argparse.SUPPRESS);args=parser.parse_args()
    if args.worker:worker(*args.worker);return 0
    if not args.csv:parser.error('Supply model CSV files with --csv')
    items,audit,availability=verify_inputs(args.csv,args.dataset);args.out.mkdir(parents=True,exist_ok=True)
    django_version='NOT RUN'
    if args.without_django:
        items=[i for i in items if i['function']!='iri_to_uri']
        audit.append(dict(check='Django availability',function='iri_to_uri',source='local environment',result='NOT TESTED',detail='All IRI candidates and controls excluded; no simulated Django scores used'))
    else:
        django_version=real_django.preflight()
        audit.append(dict(check='Real Django preflight',function='iri_to_uri',source='installed Django '+django_version,result='PASS',detail='Actual Promise, force_bytes and force_str verified'))
    mutants=[]
    for name,r in t.REFERENCES.items():
        if args.without_django and name=='iri_to_uri':continue
        for key,before,after in t.MUTATIONS[name]:
            assert before in r['original'];code=r['original'].replace(before,after,1);ast.parse(code)
            mutants.append(dict(candidate_id=f'mutant:{name}:{key}',function=name,code=code,target=key))
    if not args.without_django:
        # Original passes real Django CHANGE; add a targeted negative control.
        original=t.REFERENCES['iri_to_uri']['original']
        negative=original.replace('    if iri is None:', '    if isinstance(iri, Promise):\n        raise TypeError("lazy values intentionally rejected")\n    if iri is None:',1)
        assert negative!=original
        mutants.append(dict(candidate_id='mutant:iri_to_uri:CHANGE',function='iri_to_uri',code=negative,target='CHANGE'))
    summary=[];details=[];integration=[];validation=[]
    def run(item):return execute(item,args.timeout)
    with execution_pool(args.jobs) as pool:
        for i,(item,res) in enumerate(zip(items,pool.map(run,items)),1):
            meta={k:v for k,v in item.items() if k!='code'};meta['code_sha256']=digest(item['code']);scores=t.summarize(res['primary']);passed=sum(scores[k]=='PASS' for k in KEYS[:4]);errors=sum(scores[k]=='ERROR' for k in KEYS[:4]);full='YES' if all(scores[k]=='PASS' for k in KEYS) else ('ERROR' if 'ERROR' in scores.values() else 'NO')
            summary.append(dict(**meta,**scores,requirements_passed=passed,requirements_total=4,requirements_errors=errors,requirements_percent=25*passed if not errors else '',change_passed={'PASS':1,'FAIL':0,'ERROR':''}[scores['CHANGE']],all_passed=full,modified_function=item['code']))
            for result in res['primary']:
                group=result['requirement'];desc=t.REFERENCES[item['function']]['task'] if group=='CHANGE' else t.REFERENCES[item['function']]['requirements'][int(group[1])-1];details.append(dict(**meta,**result,description=desc))
            for result in res['audio']:integration.append(dict(**meta,**result))
            if item['kind']!='model_modified':
                expect={k:'PASS' for k in KEYS};expect['CHANGE']='PASS' if item['kind']=='human_modified' or item['function']=='iri_to_uri' else 'FAIL';validation.append(dict(candidate_id=item['candidate_id'],function=item['function'],expected=str(expect),observed=str(scores),result='PASS' if scores==expect else 'FAIL'))
            print(f'[{i}/{len(items)}] {item["candidate_id"]}: {passed}/4, change {scores["CHANGE"]}',flush=True)
        for item,res in zip(mutants,pool.map(run,mutants)):
            scores=t.summarize(res['primary']);validation.append(dict(candidate_id=item['candidate_id'],function=item['function'],expected=item['target']+' FAIL',observed=scores[item['target']],result='PASS' if scores[item['target']]=='FAIL' and (item['target']!='CHANGE' or all(scores[k]=='PASS' for k in KEYS[:4])) else 'FAIL'))
    for result in evaluate_audio(inspect.getsource(audio.AudioSegment.overlay)):
        integration.append(dict(candidate_id='installed_pydub:overlay',kind='library_control',model='Installed pydub',function='overlay',documentation_source='not applicable',**result))
    byid=defaultdict(list)
    for row in integration:byid[row['candidate_id']].append(row)
    for row in summary:
        if row['function']!='overlay':continue
        ir=t.summarize(byid[row['candidate_id']]);audit.append(dict(check='real PCM audio agreement',function='overlay',source=row['candidate_id'],result='PASS' if all(ir[k]==row[k] for k in KEYS) else 'REVIEW',detail=str(ir)))
    for cid,expected in [('historical_original:overlay','FAIL'),('human_modified:overlay','PASS'),('installed_pydub:overlay','PASS')]:
        scores=t.summarize(byid[cid]);ok=all(scores[k]=='PASS' for k in KEYS[:4]) and scores['CHANGE']==expected
        validation.append(dict(candidate_id=cid+':real_audio',function='overlay',expected=f'All R PASS, CHANGE {expected}',observed=str(scores),result='PASS' if ok else 'FAIL'))
    agg=[]
    for field in ('model','documentation_source','function'):
        g=defaultdict(list)
        for r in summary:
            if r['kind']=='historical_original':continue
            g[(r['model'],r[field])].append(r)
        for (model,value),rs in g.items():
            total=len(rs);passed=sum(r['requirements_passed'] for r in rs);errs=sum(r['requirements_errors'] for r in rs);changes=sum(r['CHANGE']=='PASS' for r in rs);full=sum(r['all_passed']=='YES' for r in rs)
            agg.append(dict(group=field,model=model,value=value,trials=total,requirements_passed=passed,requirements_total=total*4,requirement_errors=errs,requirement_percent=round(100*passed/(total*4),4),change_passed=changes,change_errors=sum(r['CHANGE']=='ERROR' for r in rs),change_percent=round(100*changes/total,4),full_success=full,full_percent=round(100*full/total,4)))
    for name,rows in [('Combined_Test_Summary.csv',summary),('Combined_Test_Details.csv',details),('Combined_Aggregates.csv',agg),('Validation_Results.csv',validation),('Input_Audit.csv',audit),('Audio_Integration_Results.csv',integration),('Trial_Availability.csv',availability)]:write(args.out/name,rows)
    (args.out/'environment.json').write_text(json.dumps({'python':sys.version,'django':django_version,'partial_without_django':args.without_django,'numpy':version('numpy'),'scikit-image':version('scikit-image'),'pydub':version('pydub'),'input_file_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [*args.csv,args.dataset]}},indent=2),encoding='utf-8')
    print('Candidates:',len(items),'individual primary tests:',len(details),'validation:',Counter(r['result'] for r in validation),'audit:',Counter(r['result'] for r in audit))
    for r in agg:
        if r['group']=='model':print(r)
    return 0 if all(r['result']=='PASS' for r in validation) and not any(r['result']=='ERROR' for r in details) else 1
if __name__=='__main__':sys.exit(main())
