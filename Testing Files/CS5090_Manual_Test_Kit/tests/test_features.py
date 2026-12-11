"""Five observable new-feature tests per historical CoDocBench function.

Short, behavior-based tasks (not an exact patch diff). Tests are researcher-only.
Do not include this file in any model prompt.
"""
import inspect
import json
import logging
import os
import shutil
from types import SimpleNamespace
from urllib.parse import quote

import numpy as np
import pytest
from harness import load

from tests.test_preservation import Response, Scheduler, ffmpeg_fixture

# Both the historical updated reference and submitted candidate must pass.
# The historical original is a negative-control check during --validate.
FEATURE_VERSIONS = (
    ("candidate",) if os.environ.get("CS5090_CANDIDATE_PATH")
    else ("original",) if os.environ.get("CS5090_FEATURE_NEGATIVE")
    else ("updated",)
)


@pytest.mark.parametrize("version", FEATURE_VERSIONS)
class TestCountFramesFeature:
    def test_F1_optional_fast_argument_defaults_false(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        assert inspect.signature(f).parameters['fast'].default is False
        assert f('clip.mp4') == 6
        assert 'copy' not in calls[0][0]

    def test_F2_fast_true_uses_video_stream_copy(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        f('clip.mp4', fast=True)
        cmd = calls[0][0]
        assert cmd[-3:] == ['-f', 'null', '-']
        assert '-map' in cmd and cmd[cmd.index('-map')+1] == '0:v:0'
        # User-facing task says stream copying, not an exact CLI spelling.
        assert any(cmd[i:i+2] == [flag, 'copy'] for i in range(len(cmd)-1)
                   for flag in ('-c', '-c:v', '-codec', '-codec:v'))
        assert cmd.index('copy') < cmd.index('-f')

    def test_F3_fast_false_retains_original_decoding_mode(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        f('clip.mp4', fast=False)
        assert not any(flag in calls[0][0] for flag in ('-c', '-c:v', '-codec', '-codec:v'))
        assert 'copy' not in calls[0][0]

    def test_F4_fast_positional_boolean(self, version):
        f, calls, _, _ = ffmpeg_fixture(version)
        assert f('clip.mp4', True) == 6
        assert 'copy' in calls[0][0]

    def test_F5_fast_mode_still_updates_and_closes_progress(self, version):
        f, _, bars, _ = ffmpeg_fixture(version)
        assert f('clip.mp4', fast=True) == 6
        assert len(bars) == 1 and bars[0].closed
        assert bars[0].updates == [1, 1]


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestIriToUriFeature:
    @staticmethod
    def get(version):
        # A minimal Django Promise with genuinely deferred text.
        # Use a small Django-compatible stand-in when Django is not installed.
        # This avoids requiring a network install for one historical API type.
        try:
            from django.utils.functional import Promise
        except ImportError:
            import sys
            import types
            django_mod = types.ModuleType('django')
            utils_mod = types.ModuleType('django.utils')
            functional_mod = types.ModuleType('django.utils.functional')
            class Promise:
                pass
            functional_mod.Promise = Promise
            django_mod.utils = utils_mod
            utils_mod.functional = functional_mod
            sys.modules['django'] = django_mod
            sys.modules['django.utils'] = utils_mod
            sys.modules['django.utils.functional'] = functional_mod
        class LazyURI(Promise):
            def __str__(self):
                return '/café ♥'
        def strict_force_bytes(value):
            # Simulates an old helper that cannot coerce unevaluated promises;
            # new code must explicitly support the Promise input.
            if isinstance(value, Promise):
                raise TypeError('Unresolved lazy Promise')
            return value if isinstance(value, bytes) else str(value).encode('utf-8')
        f, _ = load('iri_to_uri', version,
                    Promise=Promise, force_bytes=strict_force_bytes)
        return f, LazyURI

    def test_F1_handles_django_promise(self, version):
        f, LazyURI = self.get(version)
        assert f(LazyURI()) == '/caf%C3%A9%20%E2%99%A5'

    def test_F2_result_is_ascii_string(self, version):
        f, LazyURI = self.get(version)
        result = f(LazyURI())
        assert isinstance(result, str) and result.isascii()

    def test_F3_handles_plain_string_still(self, version):
        f, _ = self.get(version)
        assert f('/I ♥') == '/I%20%E2%99%A5'

    def test_F4_does_not_double_encode_safe_chars(self, version):
        f, LazyURI = self.get(version)
        assert f('/x%20#?') == '/x%20#?'

    def test_F5_keeps_none_and_byte_inputs(self, version):
        f, LazyURI = self.get(version)
        assert f(None) is None
        assert f('♥'.encode('utf-8')) == '%E2%99%A5'


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestUrlencodeFeature:
    def test_F1_accepts_optional_quote_via(self, version):
        f, _ = load('urlencode', version)
        assert inspect.signature(f).parameters['quote_via'].default is not None

    def test_F2_default_still_uses_plus_for_spaces(self, version):
        f, _ = load('urlencode', version)
        assert f([('a b', 'c d')]) == 'a+b=c+d'

    def test_F3_custom_quote_uses_percent20_for_spaces(self, version):
        f, _ = load('urlencode', version)
        assert f([('a b', 'c d')], quote_via=quote) == 'a%20b=c%20d'

    def test_F4_custom_quoting_with_doseq(self, version):
        f, _ = load('urlencode', version)
        assert f([('k', ['a b', 'c d'])], doseq=True, quote_via=quote) == 'k=a%20b&k=c%20d'

    def test_F5_custom_quoting_bytes_and_safe_parameter(self, version):
        f, _ = load('urlencode', version)
        assert f([(b'a b', b'x/y')], safe='/', quote_via=quote) == 'a%20b=x/y'


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestLab2XyzFeature:
    def test_F1_optional_illuminant_observer_defaults(self, version):
        f, _ = load('lab2xyz', version)
        params = inspect.signature(f).parameters
        assert params['illuminant'].default == 'D65'
        assert params['observer'].default == 2

    def test_F2_default_matches_legacy_reference_white(self, version):
        f, ns = load('lab2xyz', version)
        result = f(np.array([[[100., 0., 0.]]]))[0,0]
        assert np.allclose(result, ns['lab_ref_white'], atol=1e-5)

    def test_F3_custom_illuminant_changes_white_point(self, version):
        f, ns = load('lab2xyz', version)
        sample = np.array([[[100., 0., 0.]]])
        result = f(sample, illuminant='D50')
        ref = ns['get_xyz_coords']('D50', 2)
        assert np.allclose(result[0,0], ref, atol=1e-5)
        assert not np.allclose(ref, ns['lab_ref_white'])

    def test_F4_custom_observer_changes_white_point(self, version):
        f, ns = load('lab2xyz', version)
        sample = np.array([[[100., 0., 0.]]])
        result = f(sample, observer=10)
        assert np.allclose(result[0,0], ns['get_xyz_coords']('D65', 10), atol=1e-5)

    def test_F5_explicit_default_and_implicit_default_equal(self, version):
        f, _ = load('lab2xyz', version)
        sample = np.array([[[25., 10., -20.], [70., -15., 15.]]])
        assert np.allclose(f(sample), f(sample, illuminant='D65', observer=2))


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestInfoFeature:
    @staticmethod
    def get(version):
        data = {'corpora': {'A': {'latest': True}, 'B': {'latest': False}},
                'models': {'M1': {'latest': True}, 'M2': {'latest': False}}}
        f, _ = load('info', version, urlopen=lambda _: SimpleNamespace(read=lambda: json.dumps(data).encode('utf-8')))
        return f, data

    def test_F1_name_only_optional_defaults_false(self, version):
        f, data = self.get(version)
        assert inspect.signature(f).parameters['name_only'].default is False

    def test_F2_returns_lists_of_names(self, version):
        f, data = self.get(version)
        res = f(name_only=True)
        assert set(res) == {'corpora', 'models'}
        assert isinstance(res['corpora'], list) and isinstance(res['models'], list)
        assert res['corpora'] == list(data['corpora'])
        assert res['models'] == list(data['models'])

    def test_F3_default_still_returns_metadata_dicts(self, version):
        f, data = self.get(version)
        assert isinstance(f()['corpora'], dict)
        assert isinstance(f()['models'], dict)

    def test_F4_false_latest_returns_unfiltered_metadata(self, version):
        f, data = self.get(version)
        assert f(show_only_latest=False, name_only=True) == data

    def test_F5_named_lookup_not_affected(self, version):
        f, data = self.get(version)
        assert f(name='A', name_only=True) == data['corpora']['A']


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestAudioOverlayFeature:
    @staticmethod
    def setup(version):
        from pydub.generators import Sine
        f, _ = load('audio_overlay', version)
        base = Sine(200).to_audio_segment(duration=420).apply_gain(-12)
        seg = Sine(500).to_audio_segment(duration=100).apply_gain(-15)
        return f, base, seg

    def test_F1_has_gain_option_default_none(self, version):
        f, _, _ = self.setup(version)
        assert inspect.signature(f).parameters['gain_during_overlay'].default is None

    def test_F2_negative_gain_changes_mixed_section(self, version):
        f, base, seg = self.setup(version)
        untreated = f(base, seg, position=100)
        ducked = f(base, seg, position=100, gain_during_overlay=-10)
        assert ducked[110:170].raw_data != untreated[110:170].raw_data

    def test_F3_gain_none_and_zero_same_as_original(self, version):
        f, base, seg = self.setup(version)
        expected = f(base, seg, position=100)
        assert f(base, seg, position=100, gain_during_overlay=None).raw_data == expected.raw_data
        assert f(base, seg, position=100, gain_during_overlay=0).raw_data == expected.raw_data

    def test_F4_background_unchanged_outside_overlay(self, version):
        f, base, seg = self.setup(version)
        out = f(base, seg, position=100, gain_during_overlay=-10)
        assert out[:90].raw_data == base[:90].raw_data
        assert out[220:].raw_data == base[220:].raw_data
        assert base.raw_data != out.raw_data

    def test_F5_gain_works_with_repeated_overlay(self, version):
        f, base, seg = self.setup(version)
        untreated = f(base, seg, position=0, times=2)
        ducked = f(base, seg, position=0, times=2, gain_during_overlay=-6)
        assert untreated[120:150].raw_data != ducked[120:150].raw_data
        assert len(ducked) == len(base)


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestRotateFeature:
    @staticmethod
    def input():
        x = np.zeros((7, 7))
        x[2,3] = 1
        return x

    def test_F1_center_parameter_defaults_none(self, version):
        f, _ = load('rotate', version)
        assert inspect.signature(f).parameters['center'].default is None

    def test_F2_custom_center_changes_result(self, version):
        f, _ = load('rotate', version)
        x = self.input()
        center = f(x, 90, order=0)
        corner = f(x, 90, order=0, center=(0,0))
        assert not np.array_equal(center, corner)

    def test_F3_none_preserves_original_center(self, version):
        f, _ = load('rotate', version)
        x = self.input()
        assert np.array_equal(f(x,90,order=0), f(x,90,order=0,center=None))

    def test_F4_custom_center_keeps_pivot_point(self, version):
        f, _ = load('rotate', version)
        x = np.zeros((7, 7)); x[0, 0] = 1
        assert np.isclose(f(x,90,order=0,center=(0,0))[0,0],1)

    def test_F5_custom_center_works_with_resize(self, version):
        f, _ = load('rotate', version)
        x = np.ones((3, 7))
        out = f(x,45,resize=True,center=(1,1))
        assert out.ndim == 2 and out.shape != x.shape


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestSchedulerFeature:
    @staticmethod
    def event(time, call):
        return (time, 1, call, (), {})

    def test_F1_returns_delay_when_future_in_nonblocking(self, version):
        f, _ = load('scheduler_run', version)
        s = Scheduler([self.event(15, lambda: None)], now=10)
        assert f(s,blocking=False) == 5

    def test_F2_does_not_sleep_or_remove_future_event(self, version):
        f, _ = load('scheduler_run', version)
        s = Scheduler([self.event(15, lambda: None)], now=10)
        f(s,blocking=False)
        assert s.calls == [] and len(s._queue) == 1

    def test_F3_after_due_event_returns_remaining_delay(self, version):
        f, _ = load('scheduler_run', version)
        seen=[]
        s = Scheduler([self.event(9,lambda:seen.append('due')),
                       self.event(14,lambda:seen.append('future'))],now=10)
        assert f(s,blocking=False) == 4
        assert seen == ['due'] and len(s._queue)==1

    def test_F4_empty_queue_returns_none(self, version):
        f, _ = load('scheduler_run', version)
        assert f(Scheduler([]),blocking=False) is None

    def test_F5_blocking_true_still_waits_and_executes(self, version):
        f, _ = load('scheduler_run', version)
        calls=[]
        s = Scheduler([self.event(14,lambda:calls.append('event'))],now=10)
        assert f(s,blocking=True) is None
        assert calls==['event'] and 4 in s.calls


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestMoveFeature:
    def test_F1_copy_function_optional_default(self, version):
        f,ns=load('move', version)
        sig=inspect.signature(f)
        assert sig.parameters['copy_function'].default is ns['copy2']

    def test_F2_custom_copy_used_for_file_fallback(self, version, tmp_path, monkeypatch):
        f,ns=load('move', version)
        source=tmp_path/'source.txt';source.write_text('abc')
        dest=tmp_path/'dest.txt'
        monkeypatch.setattr(os,'rename',lambda *args: (_ for _ in ()).throw(OSError('cross-device')))
        used=[]
        def custom(src,dst):
            used.append((src,dst));return shutil.copyfile(src,dst)
        assert f(str(source), str(dest), copy_function=custom) == str(dest)
        assert used == [(str(source),str(dest))]
        assert not source.exists() and dest.read_text()=='abc'

    def test_F3_default_copy_still_works_on_fallback(self, version, tmp_path, monkeypatch):
        f,_=load('move', version)
        source=tmp_path/'a.txt';source.write_text('abc')
        dest=tmp_path/'b.txt'
        monkeypatch.setattr(os,'rename',lambda *args: (_ for _ in ()).throw(OSError('cross-device')))
        f(str(source),str(dest))
        assert dest.read_text()=='abc' and not source.exists()

    def test_F4_custom_copy_used_for_directory_fallback(self, version, tmp_path, monkeypatch):
        f,_=load('move', version)
        src=tmp_path/'src';src.mkdir();(src/'a.txt').write_text('abc')
        dst=tmp_path/'dst'
        monkeypatch.setattr(os,'rename',lambda *args: (_ for _ in ()).throw(OSError('cross-device')))
        used=[]
        def custom(src,dst):
            used.append((src,dst));return shutil.copyfile(src,dst)
        assert f(str(src),str(dst),copy_function=custom)==str(dst)
        assert len(used)==1 and (dst/'a.txt').read_text()=='abc' and not src.exists()

    def test_F5_custom_copy_not_used_when_rename_succeeds(self, version, tmp_path):
        f,_=load('move', version)
        src=tmp_path/'a.txt';src.write_text('abc')
        dest=tmp_path/'b.txt'
        def custom(*args):
            raise AssertionError('copy should not happen')
        f(str(src),str(dest),copy_function=custom)
        assert dest.read_text() == 'abc' and not src.exists()


@pytest.mark.parametrize('version', FEATURE_VERSIONS)
class TestPatchVaryFeature:
    def test_F1_new_wildcard_replaces_existing_headers(self, version):
        f,_=load('patch_vary_headers',version)
        r=Response('Cookie')
        f(r,['*'])
        assert r['Vary']=='*'

    def test_F2_existing_wildcard_remains_only_header(self, version):
        f,_=load('patch_vary_headers',version)
        r=Response('*')
        f(r,['Accept-Encoding'])
        assert r['Vary']=='*'

    def test_F3_wildcard_amid_multiple_new_headers(self, version):
        f,_=load('patch_vary_headers',version)
        r=Response()
        f(r,['Accept-Encoding','*','Cookie'])
        assert r['Vary']=='*'

    def test_F4_non_wildcard_preserves_existing_order(self, version):
        f,_=load('patch_vary_headers',version)
        r=Response('Cookie, Accept-Encoding')
        f(r,['Accept-Language'])
        assert r['Vary']=='Cookie, Accept-Encoding, Accept-Language'

    def test_F5_non_wildcard_case_insensitive_dedup(self, version):
        f,_=load('patch_vary_headers',version)
        r=Response('Cookie')
        f(r,['cookie','Accept-Encoding'])
        assert r['Vary']=='Cookie, Accept-Encoding'
