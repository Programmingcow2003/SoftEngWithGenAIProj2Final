"""Recheck overlay results with actual pydub PCM, without changing model code."""
import csv, hashlib, inspect, io, struct, sys
from pathlib import Path
from importlib.metadata import version
from pydub import AudioSegment
from pydub.audio_segment import audioop
from pydub.utils import db_to_float
import test_functions as suite

ROOT = Path(__file__).resolve().parent
NAMES = ('gain_during_overlay','gain','gain_db','underlying_gain','base_gain','gain_adjustment','gain_dB')

def segment(samples, rate=1000, channels=1):
    return AudioSegment(data=struct.pack('<'+'h'*len(samples), *samples), sample_width=2, frame_rate=rate, channels=channels)

def samples(seg):
    assert isinstance(seg, AudioSegment), type(seg)
    return list(seg.get_array_of_samples())

def check(f, base, over, expected, *, rate=1000, channels=1, distinct=False, gain=None, **kwargs):
    a,b=segment(base,rate,channels),segment(over,rate,channels)
    if gain is None: r=f(a,b,**kwargs)
    else: r=suite.feature(f,NAMES,gain,a,b,**kwargs)
    actual=samples(r)
    assert samples(a)==base and samples(b)==over, 'Input mutated'
    assert (r.frame_rate,r.channels,r.sample_width)==(rate,channels,2), 'Audio metadata changed'
    if distinct: assert r is not a, 'Returned original instance'
    assert actual==expected, f'Expected {expected[:12]} (length {len(expected)}); got {actual[:12]} (length {len(actual)})'
    return f'{actual[:12]} (length {len(actual)})'

def cases():
    a=[1000]*6;b=[200]*2
    yield 'R1','overlay_at',lambda f:check(f,[100]*5,[20,30],[100,100,120,130,100],position=2)
    yield 'R2','overlay_prefix',lambda f:check(f,[10,20,30,40],[5,5,5],[10,20,35,45],position=2)
    yield 'R3','default_once',lambda f:check(f,[100]*5,[20,30],[120,130,100,100,100])
    yield 'R3','repeat_twice',lambda f:check(f,[100]*5,[20,30],[120,130,120,130,100],times=2)
    yield 'R3','loop',lambda f:check(f,[100]*5,[20,30],[120,130,120,130,120],loop=True)
    yield 'R4','zero_times',lambda f:check(f,[100,200],[5],[100,200],times=0,distinct=True)
    yield 'CHANGE','negative_gain',lambda f:check(f,a,b,[1000,300,300,1000,1000,1000],position=1,gain=-20)
    yield 'CHANGE','zero_gain',lambda f:check(f,a,b,[1000,1200,1200,1000,1000,1000],position=1,gain=0)
    yield 'CHANGE','repeated_negative_gain',lambda f:check(f,a,b,[1000,300,300,300,300,1000],position=1,times=2,gain=-20)
    yield 'CHANGE','positive_gain',lambda f:check(f,a,b,[1000,10200,10200,1000,1000,1000],position=1,gain=20)
    # Supplemental integration check: actual stereo PCM at 48 kHz; 48 frames/ms.
    yield 'SUPPLEMENTAL','stereo_48khz_negative_gain',lambda f:check(f,[1000,-1000]*288,[200,-200]*96,[1000,-1000]*48+[300,-300]*96+[1000,-1000]*144,rate=48000,channels=2,position=1,gain=-20)

def run(label,condition,code,sha=''):
    results=[]
    for req,name,test in cases():
        env={'AudioSegment':AudioSegment,'audioop':audioop,'StringIO':io.BytesIO,'db_to_float':db_to_float}
        exec(compile(suite.extract_code(code),'<overlay>','exec'),env)
        try: detail=test(env['overlay']);status='PASS'
        except Exception as e: status='FAIL';detail=f'{type(e).__name__}: {e}'
        results.append(dict(model=label,documentation_source=condition,code_sha256=sha,requirement=req,test=name,result=status,detail=detail))
    return results

def main():
    rows=[]
    for label in ('original','updated'):
        code=suite.REFERENCES['overlay'][label]
        rows.extend(run('dataset_control',label,code,hashlib.sha256(code.encode()).hexdigest()))
    rows.extend(run('installed_pydub','library_control',inspect.getsource(AudioSegment.overlay),hashlib.sha256(inspect.getsource(AudioSegment.overlay).encode()).hexdigest()))
    for filename in ('GPT_Maintenance_Results.csv','Qwen_Maintenance_Results.csv'):
        with (ROOT/filename).open(encoding='utf-8-sig',newline='') as h:
            for r in csv.DictReader(h):
                if r['function']!='overlay':continue
                assert r['status']=='completed'
                code=r['modified_function'];rows.extend(run(r['model'],r['documentation_source'],code,hashlib.sha256(code.encode()).hexdigest()))
    with (ROOT/'Audio_Integration_Results.csv').open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('Python',sys.version.split()[0], 'pydub',version('pydub'),'audioop',audioop.__file__)
    for key in dict.fromkeys((r['model'],r['documentation_source']) for r in rows):
        group=[r for r in rows if (r['model'],r['documentation_source'])==key]
        print(key, {req:all(r['result']=='PASS' for r in group if r['requirement']==req) for req in ('R1','R2','R3','R4','CHANGE','SUPPLEMENTAL')})
        for r in group:
            if r['result']=='FAIL': print(' ',r['test'],r['detail'])
    # Control and scored-test reconciliation against previous results.
    for cond,expected in [('original',False),('updated',True)]:
        g=[r for r in rows if r['model']=='dataset_control' and r['documentation_source']==cond]
        assert all(r['result']=='PASS' for r in g if r['requirement'].startswith('R'))
        assert all((r['result']=='PASS')==expected for r in g if r['requirement']=='CHANGE')
    assert all(r['result']=='PASS' for r in rows if r['model']=='installed_pydub')
    with (ROOT/'Maintenance_Test_Summary.csv').open(encoding='utf-8-sig',newline='') as h:
        for old in csv.DictReader(h):
            if old['function']!='overlay':continue
            g=[r for r in rows if r['model']==old['model'] and r['documentation_source']==old['documentation_source']]
            assert len(g)==11
            assert old['modified_function'] and hashlib.sha256(old['modified_function'].encode()).hexdigest()==g[0]['code_sha256']
            for req in ('R1','R2','R3','R4','CHANGE'):
                new='PASS' if all(r['result']=='PASS' for r in g if r['requirement']==req) else 'FAIL'
                assert new==old[req],(old['model'],old['documentation_source'],req,new,old[req])
    print('All historical controls and scored-outcome reconciliation checks passed.')

if __name__=='__main__':main()
