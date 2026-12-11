import csv
import getpass
import json
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

MODEL = 'gemini-3.5-flash-lite' #free model
INPUT_PRICE_PER_M = 0  # USD per 1M input tokens (gemini-4-hydrogen)
OUTPUT_PRICE_PER_M = 0  # USD per 1M output + thinking tokens (gemini-4-hydrogen)
SEED = 5090
THINKING_LEVEL = 'MINIMAL'     # Supported on Gemini 4 (LOW, MEDIUM, HIGH); use MINIMAL/LOW on Gemini 3

TEMPLATE = """You are a documentation generating model. Your job is to generate documentation

Using the Python code and requirements given, write Python docstrings that accurately describe the functions behavior

Include information that is necessary to preserve the requirements.

Do not make any changes to the code and return only the generated docstring

**Requirements**

____________________

{requirements}

**Python Functions**

____________________

```python
{code}
```"""

# The ten approved requirement/code pairs.
TRIALS = [
    ('patch_vary_headers', 'R1: Adds each requested new header name to the response Vary header.\n\nR2: Keeps existing Vary header entries rather than replacing them.\n\nR3: Avoids adding a duplicate when a header name already exists, ignoring case.\n\nR4: Keeps pre-existing header names in their original order.', "def patch_vary_headers(response, newheaders):\n    \n    \n    \n    if response.has_header('Vary'):\n        vary_headers = cc_delim_re.split(response['Vary'])\n    else:\n        vary_headers = []\n    existing_headers = {header.lower() for header in vary_headers}\n    additional_headers = [newheader for newheader in newheaders\n                          if newheader.lower() not in existing_headers]\n    response['Vary'] = ', '.join(vary_headers + additional_headers)"),
    ('count_frames', 'R1: Requires filename to be a string and rejects other types via an assertion.\n\nR2: Uses FFmpeg to examine the first video stream and count frames.\n\nR3: Returns an integer representing the frame count found in FFmpeg output.\n\nR4: Updates a progress bar as timestamp information arrives and closes it if initialized.', 'def count_frames(filename):\n     \n    \n    assert isinstance(filename, str), "Video path must be a string"\n\n    cmd = [im_ffm.get_ffmpeg_exe(), "-i", filename, "-map", "0:v:0", "-f", "null", "-"]\n    logger.debug("FFMPEG Command: \'%s\'", " ".join(cmd))\n    process = subprocess.Popen(cmd,\n                               stderr=subprocess.STDOUT,\n                               stdout=subprocess.PIPE,\n                               universal_newlines=True)\n    pbar = None\n    duration = None\n    init_tqdm = False\n    update = 0\n    frames = 0\n    while True:\n        output = process.stdout.readline().strip()\n        if output == "" and process.poll() is not None:\n            break\n\n        if output.startswith("Duration:"):\n            logger.debug("Duration line: %s", output)\n            idx = output.find("Duration:") + len("Duration:")\n            duration = int(convert_to_secs(*output[idx:].split(",", 1)[0].strip().split(":")))\n            logger.debug("duration: %s", duration)\n        if output.startswith("frame="):\n            logger.debug("frame line: %s", output)\n            if not init_tqdm:\n                logger.debug("Initializing tqdm")\n                pbar = tqdm(desc="Counting Video Frames", total=duration, unit="secs")\n                init_tqdm = True\n            time_idx = output.find("time=") + len("time=")\n            frame_idx = output.find("frame=") + len("frame=")\n            frames = int(output[frame_idx:].strip().split(" ")[0].strip())\n            vid_time = int(convert_to_secs(*output[time_idx:].split(" ")[0].strip().split(":")))\n            logger.debug("frames: %s, vid_time: %s", frames, vid_time)\n            prev_update = update\n            update = vid_time\n            pbar.update(update - prev_update)\n    if pbar is not None:\n        pbar.close()\n    return_code = process.poll()\n    logger.debug("Return code: %s, frames: %s", return_code, frames)\n    return frames'),
    ('iri_to_uri', 'R1: Returns None unchanged for a None input.\n\nR2: Accepts Unicode text or UTF-8 bytes and prepares bytes for URI encoding.\n\nR3: Percent-encodes characters that are not safe for URI use.\n\nR4: Preserves the specified safe characters, including /, #, and %, without re-encoding them.', 'def iri_to_uri(iri):\n    \n    \n    \n    if iri is None:\n        return iri\n    return quote(force_bytes(iri), safe=b"/#%[]=:;$&()+,!?*@\'~")'),
    ('urlencode', 'R1: Accepts mappings or sequences of key/value pairs and produces a query string.\n\nR2: Preserves pair order when input is a sequence of two-element tuples.\n\nR3: Emits one key/value pair per sequence element when doseq=True.\n\nR4: Accepts byte or string components and forwards safe, encoding, and errors to quoting operations as appropriate.', 'def urlencode(query, doseq=False, safe=\'\', encoding=None, errors=None):\n    \n    \n\n    if hasattr(query, "items"):\n        query = query.items()\n    else:\n        try:\n            if len(query) and not isinstance(query[0], tuple):\n                raise TypeError\n        except TypeError:\n            ty, va, tb = sys.exc_info()\n            raise TypeError("not a valid non-string sequence "\n                            "or mapping object").with_traceback(tb)\n\n    l = []\n    if not doseq:\n        for k, v in query:\n            if isinstance(k, bytes):\n                k = quote_plus(k, safe)\n            else:\n                k = quote_plus(str(k), safe, encoding, errors)\n\n            if isinstance(v, bytes):\n                v = quote_plus(v, safe)\n            else:\n                v = quote_plus(str(v), safe, encoding, errors)\n            l.append(k + \'=\' + v)\n    else:\n        for k, v in query:\n            if isinstance(k, bytes):\n                k = quote_plus(k, safe)\n            else:\n                k = quote_plus(str(k), safe, encoding, errors)\n\n            if isinstance(v, bytes):\n                v = quote_plus(v, safe)\n                l.append(k + \'=\' + v)\n            elif isinstance(v, str):\n                v = quote_plus(v, safe, encoding, errors)\n                l.append(k + \'=\' + v)\n            else:\n                try:\n                    x = len(v)\n                except TypeError:\n                    v = quote_plus(str(v), safe, encoding, errors)\n                    l.append(k + \'=\' + v)\n                else:\n                    for elt in v:\n                        if isinstance(elt, bytes):\n                            elt = quote_plus(elt, safe)\n                        else:\n                            elt = quote_plus(str(elt), safe, encoding, errors)\n                        l.append(k + \'=\' + elt)\n    return \'&\'.join(l)'),
    ('lab2xyz', 'R1: Converts CIE Lab image channels to CIE XYZ channels.\n\nR2: Requires a three-channel, three-dimensional input image; invalid shapes are rejected by the preparation helper.\n\nR3: Produces an XYZ image retaining the input spatial dimensions.\n\nR4: Uses the D65 illuminant and 2-degree observer reference-white scaling by default.', 'def lab2xyz(lab):\n    \n\n    \n\n    arr = _prepare_colorarray(lab).copy()\n\n    L, a, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]\n    y = (L + 16.) / 116.\n    x = (a / 500.) + y\n    z = y - (b / 200.)\n\n    out = np.dstack([x, y, z])\n\n    mask = out > 0.2068966\n    out[mask] = np.power(out[mask], 3.)\n    out[~mask] = (out[~mask] - 16.0 / 116.) / 7.787\n\n    out *= lab_ref_white\n    return out'),
    ('audio_overlay', 'R1: Overlays the supplied AudioSegment starting at the requested position.\n\nR2: Keeps the base audio before the overlay position unchanged.\n\nR3: Supports one overlay by default and repeated overlays via loop or times.\n\nR4: With times=0, performs no overlay and returns a separate segment rather than mutating the original.', 'def overlay(self, seg, position=0, loop=False, times=None):\n        \n        \n        \n\n        if loop:\n            times = -1\n        elif times is None:\n            times = 1\n        elif times == 0:\n            return self._spawn(self._data)\n\n        output = StringIO()\n\n        seg1, seg2 = AudioSegment._sync(self, seg)\n        sample_width = seg1.sample_width\n        spawn = seg1._spawn\n\n        output.write(seg1[:position]._data)\n\n        seg1 = seg1[position:]._data\n        seg2 = seg2._data\n        pos = 0\n        seg1_len = len(seg1)\n        seg2_len = len(seg2)\n        while times:\n            remaining = max(0, seg1_len - pos)\n            if seg2_len >= remaining:\n                seg2 = seg2[:remaining]\n                seg2_len = remaining\n                times = 1\n\n            output.write(audioop.add(seg1[pos:pos + seg2_len], seg2,\n                                     sample_width))\n            pos += seg2_len\n\n            times -= 1\n\n        output.write(seg1[pos:])\n\n        return spawn(data=output)'),
    ('info', 'R1: With no name, returns information about available corpora and models.\n\nR2: With a valid name, returns detailed information about that corpus or model.\n\nR3: Raises ValueError when a specified name is not found.\n\nR4: By default filters out entries with latest=False; setting show_only_latest=False includes them.', 'def info(name=None, show_only_latest=True):\n    \n\n    \n    information = json.loads(urlopen(DATA_LIST_URL).read().decode("utf-8"))\n\n    if name is not None:\n        corpora = information[\'corpora\']\n        models = information[\'models\']\n        if name in corpora:\n            return information[\'corpora\'][name]\n        elif name in models:\n            return information[\'models\'][name]\n        else:\n            raise ValueError("Incorrect model/corpus name")\n\n    if not show_only_latest:\n        return information\n\n    return {\n        "corpora": {name: data for (name, data) in information[\'corpora\'].items() if data.get("latest", True)},\n        "models": {name: data for (name, data) in information[\'models\'].items() if data.get("latest", True)}\n    }'),
    ('rotate', 'R1: Rotates an input image counterclockwise by an angle expressed in degrees.\n\nR2: Uses the center of the image as the rotation origin by default.\n\nR3: Retains original output shape unless resize=True, in which case it calculates a fitting output shape.\n\nR4: Passes the requested interpolation order, boundary mode, and constant-fill value to the image warp operation.', "def rotate(image, angle, resize=False, order=1, mode='constant', cval=0.):\n    \n\n    \n\n    rows, cols = image.shape[0], image.shape[1]\n\n    translation = np.array((cols, rows)) / 2. - 0.5\n    tform1 = SimilarityTransform(translation=-translation)\n    tform2 = SimilarityTransform(rotation=np.deg2rad(angle))\n    tform3 = SimilarityTransform(translation=translation)\n    tform = tform1 + tform2 + tform3\n\n    output_shape = None\n    if resize:\n        corners = np.array([[1, 1], [1, rows], [cols, rows], [cols, 1]])\n        corners = tform(corners - 1)\n        minc = corners[:, 0].min()\n        minr = corners[:, 1].min()\n        maxc = corners[:, 0].max()\n        maxr = corners[:, 1].max()\n        out_rows = maxr - minr + 1\n        out_cols = maxc - minc + 1\n        output_shape = np.ceil((out_rows, out_cols))\n\n        translation = ((cols - out_cols) / 2., (rows - out_rows) / 2.)\n        tform4 = SimilarityTransform(translation=translation)\n        tform = tform4 + tform\n\n    return warp(image, tform, output_shape=output_shape, order=order,\n                mode=mode, cval=cval)"),
    ('move', 'R1: Moves a file or directory to the destination and returns the final destination path (except the same-file early-return branch).\n\nR2: When dst is an existing directory, places the source inside it and rejects an already-existing target path.\n\nR3: Attempts os.rename first and falls back to copy/remove operations on OSError.\n\nR4: When falling back, recreates symbolic links and recursively copies directory trees while preventing directory moves into themselves.', 'def move(src, dst):\n    \n\n    \n    real_dst = dst\n    if os.path.isdir(dst):\n        if _samefile(src, dst):\n            os.rename(src, dst)\n            return\n\n        real_dst = os.path.join(dst, _basename(src))\n        if os.path.exists(real_dst):\n            raise Error("Destination path \'%s\' already exists" % real_dst)\n    try:\n        os.rename(src, real_dst)\n    except OSError:\n        if os.path.islink(src):\n            linkto = os.readlink(src)\n            os.symlink(linkto, real_dst)\n            os.unlink(src)\n        elif os.path.isdir(src):\n            if _destinsrc(src, dst):\n                raise Error("Cannot move a directory \'%s\' into itself \'%s\'." % (src, dst))\n            copytree(src, real_dst, symlinks=True)\n            rmtree(src)\n        else:\n            copy2(src, real_dst)\n            os.unlink(src)\n    return real_dst'),
    ('scheduler_run', 'R1: Executes due events in queue order determined by scheduled time and priority.\n\nR2: In blocking mode, calls the delay function to wait for a future event and continues processing the queue.\n\nR3: In nonblocking mode, returns without waiting when the earliest event is in the future.\n\nR4: Propagates exceptions from event actions and leaves the scheduler state well-defined for another run.', 'def run(self, blocking=True):\n        \n\n        \n        with self._lock:\n            q = self._queue\n            delayfunc = self.delayfunc\n            timefunc = self.timefunc\n            pop = heapq.heappop\n            while q:\n                time, priority, action, argument, kwargs = checked_event = q[0]\n                now = timefunc()\n                if now < time:\n                    if not blocking:\n                        return\n                    delayfunc(time - now)\n                else:\n                    event = pop(q)\n                    if event is checked_event:\n                        action(*argument, **kwargs)\n                        delayfunc(0)\n                    else:\n                        heapq.heappush(q, event)'),
]


FIELDS = ['function', 'status', 'model', 'requirements', 'python_code', 'prompt',
          'prompt_sha256', 'request_json', 'docstring', 'response_json',
          'input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_tokens',
          'finish_reason', 'estimated_cost', 'error']


def save(path, rows):
    # Atomic replacement preserves previous results if writing is interrupted.
    temp = path.with_suffix('.tmp')
    with temp.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def main():
    output = Path(__file__).resolve().parent / 'Gemini_Documentation_No_Comments.csv'
    rows = []
    if output.exists():
        with output.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
    if any(r['status'] != 'completed' for r in rows):
        print('Previous incomplete attempt recorded. Inspect the CSV before continuing.')
        return
    completed = {r['function'] for r in rows}
    pending = [trial for trial in TRIALS if trial[0] not in completed]
    if not pending:
        print('All 10 docstrings already generated.')
        return
    print(f'{len(pending)} pending requests using {MODEL} (seed={SEED}, temperature=0.0).')
    key = getpass.getpass('Gemini API key (hidden): ').strip()
    if not key:
        return
    endpoint = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent'
    total = 0.0
    for name, requirements, code in pending:
        prompt = TEMPLATE.format(requirements=requirements, code=code)
        payload = {
            'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
            'generationConfig': {
                'temperature': 0.0,
                'seed': SEED,
                'thinkingConfig': {
                    'thinkingLevel': THINKING_LEVEL,
                },
            },
        }
        body = json.dumps(payload).encode('utf-8')
        row = dict(function=name, status='attempted', model=MODEL,
                   requirements=requirements, python_code=code, prompt=prompt,
                   prompt_sha256=hashlib.sha256(prompt.encode('utf-8')).hexdigest(),
                   request_json=body.decode('utf-8'))
        rows.append(row)
        save(output, rows)
        print(f'Generating {name}...', flush=True)
        request = Request(
            endpoint,
            data=body,
            headers={
                'x-goog-api-key': key,
                'Content-Type': 'application/json',
            },
            method='POST',
        )
        try:
            with urlopen(request, timeout=180) as response:
                raw = response.read()
            row['response_json'] = raw.decode('utf-8')
            result = json.loads(raw)
            candidates = result.get('candidates') or []
            if not candidates:
                raise ValueError('No candidates returned; inspect response_json in the CSV')
            candidate = candidates[0]
            parts = (candidate.get('content') or {}).get('parts') or []
            doc = ''.join(
                p.get('text', '') for p in parts
                if isinstance(p, dict) and 'text' in p and not p.get('thought')
            )
            usage = result.get('usageMetadata') or {}
            i = usage.get('promptTokenCount', 0)
            o = usage.get('candidatesTokenCount', 0)
            c = usage.get('cachedContentTokenCount', 0)
            reasoning = usage.get('thoughtsTokenCount', 0)
            # Gemini bills thinking tokens at the output token rate.
            cost = (INPUT_PRICE_PER_M * i + OUTPUT_PRICE_PER_M * (o + reasoning)) / 1_000_000
            total += cost
            finish_reason = candidate.get('finishReason')
            row.update(
                input_tokens=i,
                cached_input_tokens=c,
                output_tokens=o,
                reasoning_tokens=reasoning,
                estimated_cost=f'{cost:.8f}',
                finish_reason=finish_reason,
                docstring=doc,
            )
            if finish_reason != 'STOP' or not doc.strip():
                raise ValueError(f'Incomplete or empty response (finishReason={finish_reason}); inspect the CSV')
            row['status'] = 'completed'
            print(f'  Saved | {i} input, {o} output, {reasoning} thinking | ${cost:.6f}')
        except HTTPError as e:
            row['status'] = 'error'
            row['response_json'] = e.read().decode('utf-8', errors='replace')
            row['error'] = f'HTTP {e.code}'
        except Exception as e:
            row['status'] = 'error'
            row['error'] = str(e)
        save(output, rows)
        if row['status'] != 'completed':
            print(f"Stopped: {row['error']}. No automatic retry.")
            break
    print(f'Estimated cost for responses this run: ${total:.6f}')
    print(f'Results: {output}')


if __name__ == '__main__':
    main()
