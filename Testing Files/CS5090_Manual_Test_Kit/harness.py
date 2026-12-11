"""Load extracted historical functions using explicit dependencies.
NEVER use arbitrary third-party LLM-generated code outside an isolated sandbox.
"""
from pathlib import Path
from io import BytesIO
import sys, os, re, json, logging, subprocess, heapq, shutil
from urllib.parse import quote, quote_plus
from urllib.request import urlopen
import numpy as np
from skimage.color.colorconv import _prepare_colorarray, lab_ref_white, xyz_tristimulus_values
from skimage.transform import warp, SimilarityTransform

ROOT = Path(__file__).resolve().parent

def load(name, version="original", **overrides):
    """Return (historical function, globals namespace) for a dataset example."""
    if version == "candidate":
        program = os.environ.get("CS5090_PROGRAM")
        requested = os.environ.get("CS5090_CANDIDATE_PATH")
        expected = {
            "P01": "count_frames", "P03": "info", "P04": "lab2xyz",
            "P05": "audio_overlay", "P06": "patch_vary_headers",
            "P07": "rotate", "P08": "scheduler_run", "P09": "move",
            "P10": "iri_to_uri", "P11": "urlencode",
        }
        if not requested or not program or name != expected.get(program):
            raise ValueError("Candidate path and matching program ID are required")
        filename = Path(requested).resolve()
    else:
        filename = ROOT / "functions" / f"{name}_{version}.py"
    ns = dict(
        os=os, sys=sys, re=re, json=json, subprocess=subprocess,
        heapq=heapq, np=np, quote=quote, quote_plus=quote_plus,
        cc_delim_re=re.compile(r",\s*"),
        force_bytes=lambda s: s if isinstance(s, bytes) else str(s).encode("utf8"),
        _prepare_colorarray=_prepare_colorarray,
        lab_ref_white=lab_ref_white,
        get_xyz_coords=lambda illuminant, observer: xyz_tristimulus_values(
            illuminant=illuminant, observer=str(observer)),
        warp=warp, SimilarityTransform=SimilarityTransform,
        _samefile=shutil._samefile, _basename=shutil._basename,
        _destinsrc=shutil._destinsrc, copytree=shutil.copytree,
        copy2=shutil.copy2, rmtree=shutil.rmtree, Error=shutil.Error,
        logger=logging.getLogger("experiment"),
        urlopen=urlopen,
        DATA_LIST_URL="https://example.invalid/metadata.json",
        StringIO=BytesIO,
    )
    try:
        import audioop
        from pydub import AudioSegment
        from pydub.utils import db_to_float
        ns.update(audioop=audioop, AudioSegment=AudioSegment, db_to_float=db_to_float)
    except ImportError:
        pass
    try:
        import imageio_ffmpeg as im_ffm
        from tqdm import tqdm
        ns.update(im_ffm=im_ffm, tqdm=tqdm)
    except ImportError:
        pass
    ns.update(overrides)
    exec(compile(filename.read_text(encoding="utf8"), str(filename), "exec"), ns)
    fn = {'audio_overlay':'overlay', 'scheduler_run':'run'}.get(name, name)
    return ns[fn], ns
