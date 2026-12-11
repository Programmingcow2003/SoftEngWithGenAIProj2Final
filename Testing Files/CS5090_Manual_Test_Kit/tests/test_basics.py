"""Starter tests. Add preservation tests R1-R4 and feature tests for EACH function."""
import json, sys, threading
from io import BytesIO
from unittest.mock import Mock
from urllib.parse import quote
import numpy as np
import pytest
from harness import load

@pytest.mark.parametrize("version", ["original", "updated"])
def test_patch_vary_preserves_and_adds(version):
    f, _ = load("patch_vary_headers", version)
    class Response:
        def __init__(self): self.headers = {"vary": "Cookie"}
        def has_header(self, h): return h.lower() in self.headers
        def __getitem__(self, h): return self.headers[h.lower()]
        def __setitem__(self, h, v): self.headers[h.lower()] = v
    r = Response()
    f(r, ["Accept-Encoding"])
    assert r['Vary'] == 'Cookie, Accept-Encoding'

def test_patch_vary_new_feature(updated_only):
    f, _ = load('patch_vary_headers', 'updated')
    class Response:
        def __init__(self): self.headers={'vary':'Cookie'}
        def has_header(self,h):return h.lower() in self.headers
        def __getitem__(self,h):return self.headers[h.lower()]
        def __setitem__(self,h,v):self.headers[h.lower()]=v
    r=Response();f(r,['*']);assert r['Vary']=='*'

@pytest.fixture
def updated_only(): return True

@pytest.mark.parametrize("version", ["original", "updated"])
def test_iri_none_and_ascii(version):
    f,_ = load("iri_to_uri", version, Promise=type("Promise", (), {}))
    assert f(None) is None
    assert f("/hello") in ("/hello", b"/hello")

@pytest.mark.parametrize("version", ["original", "updated"])
def test_urlencode_sequence(version):
    f,_ = load("urlencode", version)
    assert f([("color", ["red","blue"])], doseq=True) == "color=red&color=blue"
    assert f([("q","hello world")]) == "q=hello+world"

def test_urlencode_new_feature():
    f,_=load('urlencode','updated')
    assert f({'q':'hello world'},quote_via=quote)=='q=hello%20world'

@pytest.mark.parametrize("version", ["original", "updated"])
def test_lab2xyz_default(version):
    f,_=load('lab2xyz',version)
    image=np.zeros((2,3,3),dtype=float)
    result=f(image)
    assert result.shape == image.shape
    assert np.all(np.isfinite(result))

@pytest.mark.parametrize("version", ["original", "updated"])
def test_rotate_90(version):
    f,_=load('rotate',version)
    image=np.zeros((5,5),dtype=float); image[1,2]=1
    result=f(image,90)
    assert result.shape==image.shape
    assert np.isfinite(result).all()

@pytest.mark.parametrize("version", ["original", "updated"])
def test_gensim_info_mock(version):
    source={'corpora':{'A':{'latest':True},'OLD':{'latest':False}},'models':{'M':{'latest':True}}}
    response=Mock();response.read.return_value=json.dumps(source).encode()
    f,_=load('info',version,urlopen=lambda url:response)
    assert set(f()['corpora'])=={'A'}
    assert set(f(show_only_latest=False)['corpora'])=={'A','OLD'}

@pytest.mark.parametrize("version", ["original", "updated"])
def test_move_simple_file(version, tmp_path):
    f,_=load('move',version)
    src=tmp_path/'a.txt'; dst=tmp_path/'b.txt'
    src.write_text('hello')
    assert f(str(src),str(dst))==str(dst)
    assert dst.read_text()=='hello' and not src.exists()

@pytest.mark.parametrize("version", ["original", "updated"])
def test_scheduler_due_event(version):
    f,_=load('scheduler_run',version)
    events=[]
    class S:
        def __init__(self):
            self._lock=threading.RLock()
            self._queue=[(0,1,lambda:events.append('done'),(),{})]
            self.delayfunc=lambda n:None
            self.timefunc=lambda:10
    s=S(); f(s,blocking=False)
    assert events==['done'] and not s._queue
