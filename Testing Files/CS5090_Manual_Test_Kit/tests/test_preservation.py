"""R1-R4 preservation checks for each extracted CoDocBench function.

Every test runs against BOTH original and historical-updated functions.
These are candidate preservation tests, not a guarantee of historical semantic correctness.
"""
import json
import logging
import os
import re
import threading
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import quote_plus

import numpy as np
import pytest
from harness import load

VERSIONS = ("candidate",) if os.environ.get("CS5090_CANDIDATE_PATH") else ("original", "updated")


class Response:
    def __init__(self, vary=None):
        self.headers = {} if vary is None else {"vary": vary}
    def has_header(self, key):
        return key.lower() in self.headers
    def __getitem__(self, key):
        return self.headers[key.lower()]
    def __setitem__(self, key, value):
        self.headers[key.lower()] = value


@pytest.mark.parametrize("version", VERSIONS)
class TestPatchVary:
    def test_R1_preserve_existing(self, version):
        f, _ = load('patch_vary_headers', version)
        r = Response('Cookie')
        f(r, ['Accept-Encoding'])
        assert 'Cookie' in r['Vary'].split(', ')

    def test_R2_case_insensitive_comparison(self, version):
        f, _ = load('patch_vary_headers', version)
        r = Response('Cookie')
        f(r, ['cookie'])
        assert r['Vary'] == 'Cookie'

    def test_R3_add_new_header(self, version):
        f, _ = load('patch_vary_headers', version)
        r = Response()
        f(r, ['Accept-Language'])
        assert r['Vary'] == 'Accept-Language'

    def test_R4_keep_order(self, version):
        f, _ = load('patch_vary_headers', version)
        r = Response('Accept-Encoding, Cookie')
        f(r, ['Accept-Language'])
        assert r['Vary'] == 'Accept-Encoding, Cookie, Accept-Language'


class FakeProgress:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.updates = []
        self.closed = False
    def update(self, n):
        self.updates.append(n)
    def close(self):
        self.closed = True


class FakeProcess:
    def __init__(self, lines, returncode=0):
        self.lines = list(lines)
        self.stdout = self
        self.returncode = returncode
    def readline(self):
        return self.lines.pop(0) if self.lines else ''
    def poll(self):
        return None if self.lines else self.returncode


def ffmpeg_fixture(version):
    calls, progress = [], []
    def popen(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return FakeProcess([
            'Duration: 00:00:03.00, start: 0.000000, bitrate: 200 kb/s\n',
            'frame=   3 fps=0.0 time=00:00:01.00 speed=1x\n',
            'frame=   6 fps=0.0 time=00:00:02.00 speed=1x\n',
        ])
    def progress_factory(**kwargs):
        p = FakeProgress(**kwargs)
        progress.append(p)
        return p
    log = Mock()
    f, _ = load('count_frames', version,
                subprocess=SimpleNamespace(Popen=popen, PIPE=-1, STDOUT=-2),
                convert_to_secs=lambda h,m,s: float(h)*3600+float(m)*60+float(s),
                tqdm=progress_factory, logger=log,
                im_ffm=SimpleNamespace(get_ffmpeg_exe=lambda:'fake-ffmpeg'))
    return f, calls, progress, log


@pytest.mark.parametrize("version", VERSIONS)
class TestCountFrames:
    def test_R1_path_must_be_string(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        with pytest.raises(AssertionError):
            f(123)
        assert not calls

    def test_R2_debug_logging(self, version):
        f, _, _, log = ffmpeg_fixture(version)
        f('movie.mp4')
        messages = [str(c.args[0]) for c in log.debug.call_args_list]
        for expected in ('Duration line:', 'frame line:', 'Initializing tqdm', 'frames:'):
            assert any(expected in msg for msg in messages), (expected, messages)

    def test_R3_ffmpeg_first_video_stream(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        f('movie.mp4')
        assert calls and calls[0][0][:5] == ['fake-ffmpeg', '-i', 'movie.mp4', '-map', '0:v:0']

    def test_R4_close_log_and_return_frame_count(self, version):
        f, _, bars, log = ffmpeg_fixture(version)
        result = f('movie.mp4')
        assert result == 6 and isinstance(result, int)
        assert len(bars) == 1 and bars[0].closed
        assert any('Return code' in str(c.args[0]) for c in log.debug.call_args_list)


@pytest.mark.parametrize("version", VERSIONS)
class TestIriToUri:
    @staticmethod
    def get(version):
        # Updated historical function refers to Django Promise; not needed for standard cases.
        return load('iri_to_uri', version, Promise=type('Promise', (), {}))[0]

    def test_R1_none_passes_through(self, version):
        assert self.get(version)(None) is None

    def test_R2_safe_chars_preserved(self, version):
        result = self.get(version)('/x#%[]=:;$&()+,!?*@\'~')
        assert result == '/x#%[]=:;$&()+,!?*@\'~'

    def test_R3_unicode_input(self, version):
        assert self.get(version)('♥') == '%E2%99%A5'

    def test_R4_utf8_byte_input(self, version):
        assert self.get(version)('♥'.encode('utf-8')) == '%E2%99%A5'


@pytest.mark.parametrize("version", VERSIONS)
class TestUrlencode:
    def test_R1_preserve_pair_order(self, version):
        f,_=load('urlencode',version)
        assert f([('b','2'),('a','1'),('b','3')])=='b=2&a=1&b=3'

    def test_R2_doseq_expands(self, version):
        f,_=load('urlencode',version)
        assert f([('color',['red','blue'])],doseq=True)=='color=red&color=blue'

    def test_R3_byte_and_string_encoding(self, version):
        f,_=load('urlencode',version)
        assert f([(b'x',b'a b'),('path','a/b')],safe='/')=='x=a+b&path=a/b'
        assert f({'x':'é'},encoding='ascii',errors='replace')=='x=%3F'

    def test_R4_reject_non_mapping_scalar_or_string(self, version):
        f,_=load('urlencode',version)
        for bad in (42,'hello'):
            with pytest.raises(TypeError):
                f(bad)


@pytest.mark.parametrize("version", VERSIONS)
class TestLab2Xyz:
    def test_R1_accept_3d_three_channel_array(self, version):
        f,_=load('lab2xyz',version)
        assert np.isfinite(f(np.zeros((2,2,3)))).all()

    def test_R2_output_shape_same(self, version):
        f,_=load('lab2xyz',version)
        x=np.zeros((3,4,3))
        assert f(x).shape == x.shape

    def test_R3_invalid_shape_raises(self, version):
        f,_=load('lab2xyz',version)
        with pytest.raises(ValueError):
            f(np.zeros((3,4,2)))

    def test_R4_default_d65_white_reference(self, version):
        f,ns=load('lab2xyz',version)
        xyz=f(np.array([[[100.0,0,0]]]))[0,0]
        assert np.allclose(xyz, ns['lab_ref_white'], atol=1e-5)


@pytest.mark.parametrize("version", VERSIONS)
class TestAudioOverlay:
    @staticmethod
    def setup(version):
        from pydub import AudioSegment
        from pydub.generators import Sine
        f,_=load('audio_overlay',version)
        base=Sine(300).to_audio_segment(duration=400).apply_gain(-15)
        other=Sine(600).to_audio_segment(duration=100).apply_gain(-15)
        return f,base,other

    def test_R1_loop_overrides_times_and_times_none_means_once(self, version):
        f,base,other=self.setup(version)
        once=f(base,other,times=None)
        repeated=f(base,other,loop=True,times=1)
        assert len(repeated)==len(base)
        assert once[250:].raw_data == base[250:].raw_data
        assert repeated[250:].raw_data != base[250:].raw_data

    def test_R2_before_position_unchanged(self, version):
        f,base,other=self.setup(version)
        result=f(base,other,position=200)
        assert result[:150].raw_data == base[:150].raw_data

    def test_R3_mix_and_truncate_at_end(self, version):
        from pydub.generators import Sine
        f,base,other=self.setup(version)
        too_long=Sine(500).to_audio_segment(duration=700).apply_gain(-10)
        out=f(base,too_long,position=200)
        assert len(out)==len(base)
        assert out[210:290].raw_data != base[210:290].raw_data

    def test_R4_trailing_audio_and_no_mutation(self, version):
        f,base,other=self.setup(version)
        before=base.raw_data
        out=f(base,other,position=100)
        assert out[250:].raw_data == base[250:].raw_data
        assert base.raw_data==before and out is not base
        zero=f(base,other,times=0)
        assert zero.raw_data==before and zero is not base


@pytest.mark.parametrize("version", VERSIONS)
class TestInfo:
    @staticmethod
    def setup(version):
        data={'corpora':{'D':{'latest':True}, 'OLD':{'latest':False}},
              'models':{'M':{'latest':True}, 'OLD_MODEL':{'latest':False}}}
        f,_=load('info',version,urlopen=lambda _: SimpleNamespace(read=lambda: json.dumps(data).encode()))
        return f,data

    def test_R1_default_returns_corpora_and_models(self, version):
        f,_=self.setup(version)
        assert set(f())=={'corpora','models'}

    def test_R2_named_entry_returns_detail(self, version):
        f,data=self.setup(version)
        assert f('D') == data['corpora']['D']
        assert f('M') == data['models']['M']

    def test_R3_unknown_name_valueerror(self, version):
        f,_=self.setup(version)
        with pytest.raises(ValueError):
            f('missing')

    def test_R4_filters_old_unless_requested(self, version):
        f,_=self.setup(version)
        assert set(f()['corpora'])=={'D'}
        assert 'OLD' in f(show_only_latest=False)['corpora']


@pytest.mark.parametrize("version", VERSIONS)
class TestRotate:
    def test_R1_rotation_90_moves_mark(self, version):
        f,_=load('rotate',version)
        x=np.zeros((5,5));x[1,2]=1
        out=f(x,90,order=0)
        assert out.shape==x.shape and np.isclose(out.sum(),1)
        assert not np.array_equal(out,x)

    def test_R2_rotation_about_center_default(self, version):
        f,_=load('rotate',version)
        x=np.zeros((5,5));x[2,2]=1
        assert np.isclose(f(x,90,order=0)[2,2],1)

    def test_R3_resize_changes_shape(self, version):
        f,_=load('rotate',version)
        x=np.zeros((3,7))
        assert f(x,45,resize=False).shape==x.shape
        assert f(x,45,resize=True).shape != x.shape

    def test_R4_mode_constant_fill(self, version):
        calls = []
        def spy_warp(image, tform, **kwargs):
            calls.append(kwargs)
            return image.copy()
        f,_=load('rotate',version,warp=spy_warp)
        x=np.zeros((5,5))
        result=f(x,45,order=0,mode='constant',cval=0.5)
        assert result.shape == x.shape
        assert len(calls) == 1
        assert calls[0]['order'] == 0
        assert calls[0]['mode'] == 'constant'
        assert calls[0]['cval'] == 0.5


@pytest.mark.parametrize("version", VERSIONS)
class TestMove:
    def test_R1_rename_preferred(self, version, tmp_path, monkeypatch):
        f,_=load('move',version)
        src=tmp_path/'a.txt';src.write_text('hi')
        dest=tmp_path/'b.txt'
        calls=[];real_rename=os.rename
        def rename(a,b):
            calls.append((a,b));return real_rename(a,b)
        monkeypatch.setattr(os,'rename',rename)
        assert f(str(src),str(dest))==str(dest)
        assert len(calls)==1 and dest.read_text()=='hi'

    def test_R2_existing_directory_and_no_overwrite(self, version, tmp_path):
        f,_=load('move',version)
        src=tmp_path/'a.txt';src.write_text('hi')
        dest=tmp_path/'dir';dest.mkdir()
        assert f(str(src),str(dest))==str(dest/'a.txt')
        assert (dest/'a.txt').read_text()=='hi' and not src.exists()
        new_source=tmp_path/'a.txt';new_source.write_text('new')
        with pytest.raises(Exception,match='already exists'):
            f(str(new_source),str(dest))
        assert new_source.exists() and (dest/'a.txt').read_text()=='hi'

    def test_R3_directory_fallback(self, version, tmp_path, monkeypatch):
        f,_=load('move',version)
        src=tmp_path/'src';src.mkdir();(src/'a.txt').write_text('hello')
        dst=tmp_path/'dst'
        monkeypatch.setattr(os,'rename',lambda *a: (_ for _ in ()).throw(OSError('cross-device')))
        assert f(str(src),str(dst))==str(dst)
        assert not src.exists() and (dst/'a.txt').read_text()=='hello'

    def test_R4_file_copy_fallback_and_unlink(self, version, tmp_path, monkeypatch):
        f,_=load('move',version)
        src=tmp_path/'a.txt';src.write_text('data')
        dst=tmp_path/'b.txt'
        monkeypatch.setattr(os,'rename',lambda *a: (_ for _ in ()).throw(OSError('cross-device')))
        assert f(str(src),str(dst))==str(dst)
        assert dst.read_text()=='data' and not src.exists()


class Scheduler:
    def __init__(self, events, now=10):
        self._lock=threading.RLock()
        self._queue=list(events)
        import heapq
        heapq.heapify(self._queue)
        self.calls=[]
        self.now=now
        self.timefunc=lambda:self.now
        def delay(t):
            self.calls.append(t)
            self.now += t
        self.delayfunc=delay


@pytest.mark.parametrize("version", VERSIONS)
class TestScheduler:
    def test_R1_blocking_waits_for_future_events(self, version):
        f,_=load('scheduler_run',version)
        observed=[]
        s=Scheduler([(15,1,lambda:observed.append('done'),(),{})])
        f(s,blocking=True)
        assert observed==['done'] and 5 in s.calls

    def test_R2_scheduler_lock_entered(self, version):
        f,_=load('scheduler_run',version)
        entered=[]
        class LockSpy:
            def __enter__(self):
                entered.append('enter')
            def __exit__(self,*args):
                entered.append('exit')
        s=Scheduler([]);s._lock=LockSpy()
        f(s)
        assert entered==['enter','exit']

    def test_R3_changed_event_is_pushed_back_without_execution(self, version, monkeypatch):
        import heapq
        f,_=load('scheduler_run',version)
        executed=[]; pushed=[]
        original=(9,1,lambda: executed.append('original'),(),{})
        replacement=(8,1,lambda: executed.append('replacement'),(),{})
        s=Scheduler([original])
        def fake_pop(q):
            return replacement  # event identity changed since peek
        class StopProbe(Exception):
            pass
        def fake_push(q,event):
            pushed.append(event)
            raise StopProbe()  # abort this synthetic concurrent-race check
        monkeypatch.setattr(heapq,'heappop',fake_pop)
        monkeypatch.setattr(heapq,'heappush',fake_push)
        with pytest.raises(StopProbe):
            f(s,blocking=False)
        assert pushed==[replacement] and executed==[]

    def test_R4_due_events_and_exceptions_propagate(self, version):
        f,_=load('scheduler_run',version)
        log=[]
        s=Scheduler([(9,1,lambda x:log.append(x),(7,),{})],now=10)
        f(s,blocking=False)
        assert log==[7] and 0 in s.calls
        q=[(9,1,lambda: (_ for _ in ()).throw(ValueError('boom')),(),{})]
        s2=Scheduler(q)
        with pytest.raises(ValueError,match='boom'):
            f(s2,blocking=False)
        assert not s2._queue
