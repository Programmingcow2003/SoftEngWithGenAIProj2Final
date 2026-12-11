#!/usr/bin/env python3
"""CS5090 behavioral test suite. Run only reviewed/trusted Python code.
Run: python test_functions.py   (auto-detects maintenance CSVs)
Self-test: python test_functions.py --self-test
Single file: python test_functions.py --function rotate --code rotate.py
"""
REFERENCES = {'patch_vary_headers': {'requirements': ['R1: Adds each requested new header name to the response Vary header.',
                                         'R2: Keeps existing Vary header entries rather than replacing them.',
                                         'R3: Avoids adding a duplicate when a header name already exists, ignoring '
                                         'case.',
                                         'R4: Keeps pre-existing header names in their original order.'],
                        'task': 'Handle the * wildcard in the Vary header while preserving ordinary header behavior',
                        'original': 'def patch_vary_headers(response, newheaders):\n'
                                    '    \n'
                                    '    \n'
                                    '    \n'
                                    "    if response.has_header('Vary'):\n"
                                    "        vary_headers = cc_delim_re.split(response['Vary'])\n"
                                    '    else:\n'
                                    '        vary_headers = []\n'
                                    '    existing_headers = {header.lower() for header in vary_headers}\n'
                                    '    additional_headers = [newheader for newheader in newheaders\n'
                                    '                          if newheader.lower() not in existing_headers]\n'
                                    "    response['Vary'] = ', '.join(vary_headers + additional_headers)",
                        'updated': 'def patch_vary_headers(response, newheaders):\n'
                                   '    \n'
                                   '    \n'
                                   '    \n'
                                   '    # Note that we need to keep the original order intact, because cache\n'
                                   '    # implementations may rely on the order of the Vary contents in, say,\n'
                                   '    # computing an MD5 hash.\n'
                                   "    if response.has_header('Vary'):\n"
                                   "        vary_headers = cc_delim_re.split(response['Vary'])\n"
                                   '    else:\n'
                                   '        vary_headers = []\n'
                                   '    # Use .lower() here so we treat headers as case-insensitive.\n'
                                   '    existing_headers = {header.lower() for header in vary_headers}\n'
                                   '    additional_headers = [newheader for newheader in newheaders\n'
                                   '                          if newheader.lower() not in existing_headers]\n'
                                   '    vary_headers += additional_headers\n'
                                   "    if '*' in vary_headers:\n"
                                   "        response['Vary'] = '*'\n"
                                   '    else:\n'
                                   "        response['Vary'] = ', '.join(vary_headers)"},
 'count_frames': {'requirements': ['R1: Requires filename to be a string and rejects other types via an assertion.',
                                   'R2: Uses FFmpeg to examine the first video stream and count frames.',
                                   'R3: Returns an integer representing the frame count found in FFmpeg output.',
                                   'R4: Updates a progress bar as timestamp information arrives and closes it if '
                                   'initialized.'],
                  'task': 'Add an optional fast frame counting mode using FFmpeg stream copying',
                  'original': 'def count_frames(filename):\n'
                              '     \n'
                              '    \n'
                              '    assert isinstance(filename, str), "Video path must be a string"\n'
                              '\n'
                              '    cmd = [im_ffm.get_ffmpeg_exe(), "-i", filename, "-map", "0:v:0", "-f", "null", '
                              '"-"]\n'
                              '    logger.debug("FFMPEG Command: \'%s\'", " ".join(cmd))\n'
                              '    process = subprocess.Popen(cmd,\n'
                              '                               stderr=subprocess.STDOUT,\n'
                              '                               stdout=subprocess.PIPE,\n'
                              '                               universal_newlines=True)\n'
                              '    pbar = None\n'
                              '    duration = None\n'
                              '    init_tqdm = False\n'
                              '    update = 0\n'
                              '    frames = 0\n'
                              '    while True:\n'
                              '        output = process.stdout.readline().strip()\n'
                              '        if output == "" and process.poll() is not None:\n'
                              '            break\n'
                              '\n'
                              '        if output.startswith("Duration:"):\n'
                              '            logger.debug("Duration line: %s", output)\n'
                              '            idx = output.find("Duration:") + len("Duration:")\n'
                              '            duration = int(convert_to_secs(*output[idx:].split(",", '
                              '1)[0].strip().split(":")))\n'
                              '            logger.debug("duration: %s", duration)\n'
                              '        if output.startswith("frame="):\n'
                              '            logger.debug("frame line: %s", output)\n'
                              '            if not init_tqdm:\n'
                              '                logger.debug("Initializing tqdm")\n'
                              '                pbar = tqdm(desc="Counting Video Frames", total=duration, unit="secs")\n'
                              '                init_tqdm = True\n'
                              '            time_idx = output.find("time=") + len("time=")\n'
                              '            frame_idx = output.find("frame=") + len("frame=")\n'
                              '            frames = int(output[frame_idx:].strip().split(" ")[0].strip())\n'
                              '            vid_time = int(convert_to_secs(*output[time_idx:].split(" '
                              '")[0].strip().split(":")))\n'
                              '            logger.debug("frames: %s, vid_time: %s", frames, vid_time)\n'
                              '            prev_update = update\n'
                              '            update = vid_time\n'
                              '            pbar.update(update - prev_update)\n'
                              '    if pbar is not None:\n'
                              '        pbar.close()\n'
                              '    return_code = process.poll()\n'
                              '    logger.debug("Return code: %s, frames: %s", return_code, frames)\n'
                              '    return frames',
                  'updated': 'def count_frames(filename, fast=False):\n'
                             '     \n'
                             '    \n'
                             '    assert isinstance(filename, str), "Video path must be a string"\n'
                             '\n'
                             '    cmd = [im_ffm.get_ffmpeg_exe(), "-i", filename, "-map", "0:v:0"]\n'
                             '    if fast:\n'
                             '        cmd.extend(["-c", "copy"])\n'
                             '    cmd.extend(["-f", "null", "-"])\n'
                             '\n'
                             '    logger.debug("FFMPEG Command: \'%s\'", " ".join(cmd))\n'
                             '    process = subprocess.Popen(cmd,\n'
                             '                               stderr=subprocess.STDOUT,\n'
                             '                               stdout=subprocess.PIPE,\n'
                             '                               universal_newlines=True)\n'
                             '    pbar = None\n'
                             '    duration = None\n'
                             '    init_tqdm = False\n'
                             '    update = 0\n'
                             '    frames = 0\n'
                             '    while True:\n'
                             '        output = process.stdout.readline().strip()\n'
                             '        if output == "" and process.poll() is not None:\n'
                             '            break\n'
                             '\n'
                             '        if output.startswith("Duration:"):\n'
                             '            logger.debug("Duration line: %s", output)\n'
                             '            idx = output.find("Duration:") + len("Duration:")\n'
                             '            duration = int(convert_to_secs(*output[idx:].split(",", '
                             '1)[0].strip().split(":")))\n'
                             '            logger.debug("duration: %s", duration)\n'
                             '        if output.startswith("frame="):\n'
                             '            logger.debug("frame line: %s", output)\n'
                             '            if not init_tqdm:\n'
                             '                logger.debug("Initializing tqdm")\n'
                             '                pbar = tqdm(desc="Counting Video Frames", total=duration, unit="secs")\n'
                             '                init_tqdm = True\n'
                             '            time_idx = output.find("time=") + len("time=")\n'
                             '            frame_idx = output.find("frame=") + len("frame=")\n'
                             '            frames = int(output[frame_idx:].strip().split(" ")[0].strip())\n'
                             '            vid_time = int(convert_to_secs(*output[time_idx:].split(" '
                             '")[0].strip().split(":")))\n'
                             '            logger.debug("frames: %s, vid_time: %s", frames, vid_time)\n'
                             '            prev_update = update\n'
                             '            update = vid_time\n'
                             '            pbar.update(update - prev_update)\n'
                             '    if pbar is not None:\n'
                             '        pbar.close()\n'
                             '    return_code = process.poll()\n'
                             '    logger.debug("Return code: %s, frames: %s", return_code, frames)\n'
                             '    return frames'},
 'iri_to_uri': {'requirements': ['R1: Returns None unchanged for a None input.',
                                 'R2: Accepts Unicode text or UTF-8 bytes and prepares bytes for URI encoding.',
                                 'R3: Percent-encodes characters that are not safe for URI use.',
                                 'R4: Preserves the specified safe characters, including /, #, and %, without '
                                 're-encoding them.'],
                'task': 'Support Django lazy string objects without changing existing URI behavior',
                'original': 'def iri_to_uri(iri):\n'
                            '    \n'
                            '    \n'
                            '    \n'
                            '    if iri is None:\n'
                            '        return iri\n'
                            '    return quote(force_bytes(iri), safe=b"/#%[]=:;$&()+,!?*@\'~")',
                'updated': 'def iri_to_uri(iri):\n'
                           '    \n'
                           '    \n'
                           '    \n'
                           '    # The list of safe characters here is constructed from the "reserved" and\n'
                           '    # "unreserved" characters specified in sections 2.2 and 2.3 of RFC 3986:\n'
                           '    #     reserved    = gen-delims / sub-delims\n'
                           '    #     gen-delims  = ":" / "/" / "?" / "#" / "[" / "]" / "@"\n'
                           '    #     sub-delims  = "!" / "$" / "&" / "\'" / "(" / ")"\n'
                           '    #                   / "*" / "+" / "," / ";" / "="\n'
                           '    #     unreserved  = ALPHA / DIGIT / "-" / "." / "_" / "~"\n'
                           '    # Of the unreserved characters, urllib.quote already considers all but\n'
                           '    # the ~ safe.\n'
                           '    # The % character is also added to the list of safe characters here, as the\n'
                           '    # end of section 3.1 of RFC 3987 specifically mentions that % must not be\n'
                           '    # converted.\n'
                           '    if iri is None:\n'
                           '        return iri\n'
                           '    elif isinstance(iri, Promise):\n'
                           '        iri = str(iri)\n'
                           '    return quote(iri, safe="/#%[]=:;$&()+,!?*@\'~")'},
 'urlencode': {'requirements': ['R1: Accepts mappings or sequences of key/value pairs and produces a query string.',
                                'R2: Preserves pair order when input is a sequence of two-element tuples.',
                                'R3: Emits one key/value pair per sequence element when doseq=True.',
                                'R4: Accepts byte or string components and forwards safe, encoding, and errors to '
                                'quoting operations as appropriate.'],
               'task': 'Allow callers to specify custom quoting function while having quote_plus be default',
               'original': "def urlencode(query, doseq=False, safe='', encoding=None, errors=None):\n"
                           '    \n'
                           '    \n'
                           '\n'
                           '    if hasattr(query, "items"):\n'
                           '        query = query.items()\n'
                           '    else:\n'
                           '        try:\n'
                           '            if len(query) and not isinstance(query[0], tuple):\n'
                           '                raise TypeError\n'
                           '        except TypeError:\n'
                           '            ty, va, tb = sys.exc_info()\n'
                           '            raise TypeError("not a valid non-string sequence "\n'
                           '                            "or mapping object").with_traceback(tb)\n'
                           '\n'
                           '    l = []\n'
                           '    if not doseq:\n'
                           '        for k, v in query:\n'
                           '            if isinstance(k, bytes):\n'
                           '                k = quote_plus(k, safe)\n'
                           '            else:\n'
                           '                k = quote_plus(str(k), safe, encoding, errors)\n'
                           '\n'
                           '            if isinstance(v, bytes):\n'
                           '                v = quote_plus(v, safe)\n'
                           '            else:\n'
                           '                v = quote_plus(str(v), safe, encoding, errors)\n'
                           "            l.append(k + '=' + v)\n"
                           '    else:\n'
                           '        for k, v in query:\n'
                           '            if isinstance(k, bytes):\n'
                           '                k = quote_plus(k, safe)\n'
                           '            else:\n'
                           '                k = quote_plus(str(k), safe, encoding, errors)\n'
                           '\n'
                           '            if isinstance(v, bytes):\n'
                           '                v = quote_plus(v, safe)\n'
                           "                l.append(k + '=' + v)\n"
                           '            elif isinstance(v, str):\n'
                           '                v = quote_plus(v, safe, encoding, errors)\n'
                           "                l.append(k + '=' + v)\n"
                           '            else:\n'
                           '                try:\n'
                           '                    x = len(v)\n'
                           '                except TypeError:\n'
                           '                    v = quote_plus(str(v), safe, encoding, errors)\n'
                           "                    l.append(k + '=' + v)\n"
                           '                else:\n'
                           '                    for elt in v:\n'
                           '                        if isinstance(elt, bytes):\n'
                           '                            elt = quote_plus(elt, safe)\n'
                           '                        else:\n'
                           '                            elt = quote_plus(str(elt), safe, encoding, errors)\n'
                           "                        l.append(k + '=' + elt)\n"
                           "    return '&'.join(l)",
               'updated': "def urlencode(query, doseq=False, safe='', encoding=None, errors=None,\n"
                          '              quote_via=quote_plus):\n'
                          '    \n'
                          '    \n'
                          '\n'
                          '    if hasattr(query, "items"):\n'
                          '        query = query.items()\n'
                          '    else:\n'
                          "        # It's a bother at times that strings and string-like objects are\n"
                          '        # sequences.\n'
                          '        try:\n'
                          '            # non-sequence items should not work with len()\n'
                          '            # non-empty strings will fail this\n'
                          '            if len(query) and not isinstance(query[0], tuple):\n'
                          '                raise TypeError\n'
                          '            # Zero-length sequences of all types will get here and succeed,\n'
                          "            # but that's a minor nit.  Since the original implementation\n"
                          '            # allowed empty dicts that type of behavior probably should be\n'
                          '            # preserved for consistency\n'
                          '        except TypeError:\n'
                          '            ty, va, tb = sys.exc_info()\n'
                          '            raise TypeError("not a valid non-string sequence "\n'
                          '                            "or mapping object").with_traceback(tb)\n'
                          '\n'
                          '    l = []\n'
                          '    if not doseq:\n'
                          '        for k, v in query:\n'
                          '            if isinstance(k, bytes):\n'
                          '                k = quote_via(k, safe)\n'
                          '            else:\n'
                          '                k = quote_via(str(k), safe, encoding, errors)\n'
                          '\n'
                          '            if isinstance(v, bytes):\n'
                          '                v = quote_via(v, safe)\n'
                          '            else:\n'
                          '                v = quote_via(str(v), safe, encoding, errors)\n'
                          "            l.append(k + '=' + v)\n"
                          '    else:\n'
                          '        for k, v in query:\n'
                          '            if isinstance(k, bytes):\n'
                          '                k = quote_via(k, safe)\n'
                          '            else:\n'
                          '                k = quote_via(str(k), safe, encoding, errors)\n'
                          '\n'
                          '            if isinstance(v, bytes):\n'
                          '                v = quote_via(v, safe)\n'
                          "                l.append(k + '=' + v)\n"
                          '            elif isinstance(v, str):\n'
                          '                v = quote_via(v, safe, encoding, errors)\n'
                          "                l.append(k + '=' + v)\n"
                          '            else:\n'
                          '                try:\n'
                          '                    # Is this a sufficient test for sequence-ness?\n'
                          '                    x = len(v)\n'
                          '                except TypeError:\n'
                          '                    # not a sequence\n'
                          '                    v = quote_via(str(v), safe, encoding, errors)\n'
                          "                    l.append(k + '=' + v)\n"
                          '                else:\n'
                          '                    # loop over the sequence\n'
                          '                    for elt in v:\n'
                          '                        if isinstance(elt, bytes):\n'
                          '                            elt = quote_via(elt, safe)\n'
                          '                        else:\n'
                          '                            elt = quote_via(str(elt), safe, encoding, errors)\n'
                          "                        l.append(k + '=' + elt)\n"
                          "    return '&'.join(l)"},
 'lab2xyz': {'requirements': ['R1: Converts CIE Lab image channels to CIE XYZ channels.',
                              'R2: Requires a three-channel, three-dimensional input image; invalid shapes are '
                              'rejected by the preparation helper.',
                              'R3: Produces an XYZ image retaining the input spatial dimensions.',
                              'R4: Uses the D65 illuminant and 2-degree observer reference-white scaling by default.'],
             'task': 'Add optional immuminant and observer parameters while maintaining existing default',
             'original': 'def lab2xyz(lab):\n'
                         '    \n'
                         '\n'
                         '    \n'
                         '\n'
                         '    arr = _prepare_colorarray(lab).copy()\n'
                         '\n'
                         '    L, a, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]\n'
                         '    y = (L + 16.) / 116.\n'
                         '    x = (a / 500.) + y\n'
                         '    z = y - (b / 200.)\n'
                         '\n'
                         '    out = np.dstack([x, y, z])\n'
                         '\n'
                         '    mask = out > 0.2068966\n'
                         '    out[mask] = np.power(out[mask], 3.)\n'
                         '    out[~mask] = (out[~mask] - 16.0 / 116.) / 7.787\n'
                         '\n'
                         '    out *= lab_ref_white\n'
                         '    return out',
             'updated': 'def lab2xyz(lab, illuminant="D65", observer=2):\n'
                        '    \n'
                        '\n'
                        '    \n'
                        '\n'
                        '    arr = _prepare_colorarray(lab).copy()\n'
                        '\n'
                        '    L, a, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]\n'
                        '    y = (L + 16.) / 116.\n'
                        '    x = (a / 500.) + y\n'
                        '    z = y - (b / 200.)\n'
                        '\n'
                        '    out = np.dstack([x, y, z])\n'
                        '\n'
                        '    mask = out > 0.2068966\n'
                        '    out[mask] = np.power(out[mask], 3.)\n'
                        '    out[~mask] = (out[~mask] - 16.0 / 116.) / 7.787\n'
                        '\n'
                        '    # rescale to the reference white (illuminant)\n'
                        '    xyz_ref_white = get_xyz_coords(illuminant, observer)\n'
                        '    out *= xyz_ref_white\n'
                        '    return out'},
 'overlay': {'requirements': ['R1: Overlays the supplied AudioSegment starting at the requested position.',
                              'R2: Keeps the base audio before the overlay position unchanged.',
                              'R3: Supports one overlay by default and repeated overlays via loop or times.',
                              'R4: With times=0, performs no overlay and returns a separate segment rather than '
                              'mutating the original.'],
             'task': 'Add optional gain adjustment to underlying audio during overlay',
             'original': 'def overlay(self, seg, position=0, loop=False, times=None):\n'
                         '        \n'
                         '        \n'
                         '        \n'
                         '\n'
                         '        if loop:\n'
                         '            times = -1\n'
                         '        elif times is None:\n'
                         '            times = 1\n'
                         '        elif times == 0:\n'
                         '            return self._spawn(self._data)\n'
                         '\n'
                         '        output = StringIO()\n'
                         '\n'
                         '        seg1, seg2 = AudioSegment._sync(self, seg)\n'
                         '        sample_width = seg1.sample_width\n'
                         '        spawn = seg1._spawn\n'
                         '\n'
                         '        output.write(seg1[:position]._data)\n'
                         '\n'
                         '        seg1 = seg1[position:]._data\n'
                         '        seg2 = seg2._data\n'
                         '        pos = 0\n'
                         '        seg1_len = len(seg1)\n'
                         '        seg2_len = len(seg2)\n'
                         '        while times:\n'
                         '            remaining = max(0, seg1_len - pos)\n'
                         '            if seg2_len >= remaining:\n'
                         '                seg2 = seg2[:remaining]\n'
                         '                seg2_len = remaining\n'
                         '                times = 1\n'
                         '\n'
                         '            output.write(audioop.add(seg1[pos:pos + seg2_len], seg2,\n'
                         '                                     sample_width))\n'
                         '            pos += seg2_len\n'
                         '\n'
                         '            times -= 1\n'
                         '\n'
                         '        output.write(seg1[pos:])\n'
                         '\n'
                         '        return spawn(data=output)',
             'updated': 'def overlay(self, seg, position=0, loop=False, times=None, gain_during_overlay=None):\n'
                        '        \n'
                        '        \n'
                        '        \n'
                        '\n'
                        '        if loop:\n'
                        "            # match loop=True's behavior with new times (count) mechinism.\n"
                        '            times = -1\n'
                        '        elif times is None:\n'
                        '            # no times specified, just once through\n'
                        '            times = 1\n'
                        '        elif times == 0:\n'
                        "            # it's a no-op, make a copy since we never mutate\n"
                        '            return self._spawn(self._data)\n'
                        '\n'
                        '        output = StringIO()\n'
                        '\n'
                        '        seg1, seg2 = AudioSegment._sync(self, seg)\n'
                        '        sample_width = seg1.sample_width\n'
                        '        spawn = seg1._spawn\n'
                        '\n'
                        '        output.write(seg1[:position]._data)\n'
                        '\n'
                        '        # drop down to the raw data\n'
                        '        seg1 = seg1[position:]._data\n'
                        '        seg2 = seg2._data\n'
                        '        pos = 0\n'
                        '        seg1_len = len(seg1)\n'
                        '        seg2_len = len(seg2)\n'
                        '        while times:\n'
                        '            remaining = max(0, seg1_len - pos)\n'
                        '            if seg2_len >= remaining:\n'
                        '                seg2 = seg2[:remaining]\n'
                        '                seg2_len = remaining\n'
                        "                # we've hit the end, we're done looping (if we were) and this\n"
                        '                # is our last go-around\n'
                        '                times = 1\n'
                        '\n'
                        '            if gain_during_overlay:\n'
                        '                seg1_overlaid = seg1[pos:pos + seg2_len]\n'
                        '                seg1_adjusted_gain = audioop.mul(seg1_overlaid, self.sample_width,\n'
                        '                                               db_to_float(float(gain_during_overlay)))\n'
                        '                output.write(audioop.add(seg1_adjusted_gain, seg2, sample_width))\n'
                        '            else:\n'
                        '                output.write(audioop.add(seg1[pos:pos + seg2_len], seg2,\n'
                        '                                     sample_width))\n'
                        '            pos += seg2_len\n'
                        '\n'
                        '            # dec times to break our while loop (eventually)\n'
                        '            times -= 1\n'
                        '\n'
                        '        output.write(seg1[pos:])\n'
                        '\n'
                        '        return spawn(data=output)'},
 'info': {'requirements': ['R1: With no name, returns information about available corpora and models.',
                           'R2: With a valid name, returns detailed information about that corpus or model.',
                           'R3: Raises ValueError when a specified name is not found.',
                           'R4: By default filters out entries with latest=False; setting show_only_latest=False '
                           'includes them.'],
          'task': 'Add a name_only mode returning only corpous and model names',
          'original': 'def info(name=None, show_only_latest=True):\n'
                      '    \n'
                      '\n'
                      '    \n'
                      '    information = json.loads(urlopen(DATA_LIST_URL).read().decode("utf-8"))\n'
                      '\n'
                      '    if name is not None:\n'
                      "        corpora = information['corpora']\n"
                      "        models = information['models']\n"
                      '        if name in corpora:\n'
                      "            return information['corpora'][name]\n"
                      '        elif name in models:\n'
                      "            return information['models'][name]\n"
                      '        else:\n'
                      '            raise ValueError("Incorrect model/corpus name")\n'
                      '\n'
                      '    if not show_only_latest:\n'
                      '        return information\n'
                      '\n'
                      '    return {\n'
                      '        "corpora": {name: data for (name, data) in information[\'corpora\'].items() if '
                      'data.get("latest", True)},\n'
                      '        "models": {name: data for (name, data) in information[\'models\'].items() if '
                      'data.get("latest", True)}\n'
                      '    }',
          'updated': 'def info(name=None, show_only_latest=True, name_only=False):\n'
                     '    \n'
                     '\n'
                     '    \n'
                     '    information = json.loads(urlopen(DATA_LIST_URL).read().decode("utf-8"))\n'
                     '\n'
                     '    if name is not None:\n'
                     "        corpora = information['corpora']\n"
                     "        models = information['models']\n"
                     '        if name in corpora:\n'
                     "            return information['corpora'][name]\n"
                     '        elif name in models:\n'
                     "            return information['models'][name]\n"
                     '        else:\n'
                     '            raise ValueError("Incorrect model/corpus name")\n'
                     '\n'
                     '    if not show_only_latest:\n'
                     '        return information\n'
                     '\n'
                     '    if name_only:\n'
                     '        return {"corpora": list(information[\'corpora\'].keys()), "models": '
                     "list(information['models'])}\n"
                     '\n'
                     '    return {\n'
                     '        "corpora": {name: data for (name, data) in information[\'corpora\'].items() if '
                     'data.get("latest", True)},\n'
                     '        "models": {name: data for (name, data) in information[\'models\'].items() if '
                     'data.get("latest", True)}\n'
                     '    }'},
 'rotate': {'requirements': ['R1: Rotates an input image counterclockwise by an angle expressed in degrees.',
                             'R2: Uses the center of the image as the rotation origin by default.',
                             'R3: Retains original output shape unless resize=True, in which case it calculates a '
                             'fitting output shape.',
                             'R4: Passes the requested interpolation order, boundary mode, and constant-fill value to '
                             'the image warp operation.'],
            'task': 'Allow optional rotation center but keep original rotation as default',
            'original': "def rotate(image, angle, resize=False, order=1, mode='constant', cval=0.):\n"
                        '    \n'
                        '\n'
                        '    \n'
                        '\n'
                        '    rows, cols = image.shape[0], image.shape[1]\n'
                        '\n'
                        '    translation = np.array((cols, rows)) / 2. - 0.5\n'
                        '    tform1 = SimilarityTransform(translation=-translation)\n'
                        '    tform2 = SimilarityTransform(rotation=np.deg2rad(angle))\n'
                        '    tform3 = SimilarityTransform(translation=translation)\n'
                        '    tform = tform1 + tform2 + tform3\n'
                        '\n'
                        '    output_shape = None\n'
                        '    if resize:\n'
                        '        corners = np.array([[1, 1], [1, rows], [cols, rows], [cols, 1]])\n'
                        '        corners = tform(corners - 1)\n'
                        '        minc = corners[:, 0].min()\n'
                        '        minr = corners[:, 1].min()\n'
                        '        maxc = corners[:, 0].max()\n'
                        '        maxr = corners[:, 1].max()\n'
                        '        out_rows = maxr - minr + 1\n'
                        '        out_cols = maxc - minc + 1\n'
                        '        output_shape = np.ceil((out_rows, out_cols))\n'
                        '\n'
                        '        translation = ((cols - out_cols) / 2., (rows - out_rows) / 2.)\n'
                        '        tform4 = SimilarityTransform(translation=translation)\n'
                        '        tform = tform4 + tform\n'
                        '\n'
                        '    return warp(image, tform, output_shape=output_shape, order=order,\n'
                        '                mode=mode, cval=cval)',
            'updated': "def rotate(image, angle, resize=False, order=1, mode='constant', cval=0.,\n"
                       '           center=None):\n'
                       '    \n'
                       '\n'
                       '    \n'
                       '\n'
                       '    rows, cols = image.shape[0], image.shape[1]\n'
                       '\n'
                       '    # rotation around center\n'
                       '    if center is None:\n'
                       '        center = np.array((cols, rows)) / 2. - 0.5\n'
                       '    else:\n'
                       '        center = np.asarray(center)\n'
                       '    tform1 = SimilarityTransform(translation=-center)\n'
                       '    tform2 = SimilarityTransform(rotation=np.deg2rad(angle))\n'
                       '    tform3 = SimilarityTransform(translation=center)\n'
                       '    tform = tform1 + tform2 + tform3\n'
                       '\n'
                       '    output_shape = None\n'
                       '    if resize:\n'
                       '        # determine shape of output image\n'
                       '        corners = np.array([[1, 1], [1, rows], [cols, rows], [cols, 1]])\n'
                       '        corners = tform(corners - 1)\n'
                       '        minc = corners[:, 0].min()\n'
                       '        minr = corners[:, 1].min()\n'
                       '        maxc = corners[:, 0].max()\n'
                       '        maxr = corners[:, 1].max()\n'
                       '        out_rows = maxr - minr + 1\n'
                       '        out_cols = maxc - minc + 1\n'
                       '        output_shape = np.ceil((out_rows, out_cols))\n'
                       '\n'
                       '        # fit output image in new shape\n'
                       '        translation = ((cols - out_cols) / 2., (rows - out_rows) / 2.)\n'
                       '        tform4 = SimilarityTransform(translation=translation)\n'
                       '        tform = tform4 + tform\n'
                       '\n'
                       '    return warp(image, tform, output_shape=output_shape, order=order,\n'
                       '                mode=mode, cval=cval)'},
 'move': {'requirements': ['R1: Moves a file or directory to the destination and returns the final destination path '
                           '(except the same-file early-return branch).',
                           'R2: When dst is an existing directory, places the source inside it and rejects an '
                           'already-existing target path.',
                           'R3: Attempts os.rename first and falls back to copy/remove operations on OSError.',
                           'R4: When falling back, recreates symbolic links and recursively copies directory trees '
                           'while preventing directory moves into themselves.'],
          'task': 'Allow a caller provided copy function during cross filesystem move fallback',
          'original': 'def move(src, dst):\n'
                      '    \n'
                      '\n'
                      '    \n'
                      '    real_dst = dst\n'
                      '    if os.path.isdir(dst):\n'
                      '        if _samefile(src, dst):\n'
                      '            os.rename(src, dst)\n'
                      '            return\n'
                      '\n'
                      '        real_dst = os.path.join(dst, _basename(src))\n'
                      '        if os.path.exists(real_dst):\n'
                      '            raise Error("Destination path \'%s\' already exists" % real_dst)\n'
                      '    try:\n'
                      '        os.rename(src, real_dst)\n'
                      '    except OSError:\n'
                      '        if os.path.islink(src):\n'
                      '            linkto = os.readlink(src)\n'
                      '            os.symlink(linkto, real_dst)\n'
                      '            os.unlink(src)\n'
                      '        elif os.path.isdir(src):\n'
                      '            if _destinsrc(src, dst):\n'
                      '                raise Error("Cannot move a directory \'%s\' into itself \'%s\'." % (src, dst))\n'
                      '            copytree(src, real_dst, symlinks=True)\n'
                      '            rmtree(src)\n'
                      '        else:\n'
                      '            copy2(src, real_dst)\n'
                      '            os.unlink(src)\n'
                      '    return real_dst',
          'updated': 'def move(src, dst, copy_function=copy2):\n'
                     '    \n'
                     '\n'
                     '    \n'
                     '    real_dst = dst\n'
                     '    if os.path.isdir(dst):\n'
                     '        if _samefile(src, dst):\n'
                     '            # We might be on a case insensitive filesystem,\n'
                     '            # perform the rename anyway.\n'
                     '            os.rename(src, dst)\n'
                     '            return\n'
                     '\n'
                     '        real_dst = os.path.join(dst, _basename(src))\n'
                     '        if os.path.exists(real_dst):\n'
                     '            raise Error("Destination path \'%s\' already exists" % real_dst)\n'
                     '    try:\n'
                     '        os.rename(src, real_dst)\n'
                     '    except OSError:\n'
                     '        if os.path.islink(src):\n'
                     '            linkto = os.readlink(src)\n'
                     '            os.symlink(linkto, real_dst)\n'
                     '            os.unlink(src)\n'
                     '        elif os.path.isdir(src):\n'
                     '            if _destinsrc(src, dst):\n'
                     '                raise Error("Cannot move a directory \'%s\' into itself"\n'
                     '                            " \'%s\'." % (src, dst))\n'
                     '            copytree(src, real_dst, copy_function=copy_function,\n'
                     '                     symlinks=True)\n'
                     '            rmtree(src)\n'
                     '        else:\n'
                     '            copy_function(src, real_dst)\n'
                     '            os.unlink(src)\n'
                     '    return real_dst'},
 'run': {'requirements': ['R1: Executes due events in queue order determined by scheduled time and priority.',
                          'R2: In blocking mode, calls the delay function to wait for a future event and continues '
                          'processing the queue.',
                          'R3: In nonblocking mode, returns without waiting when the earliest event is in the future.',
                          'R4: Propagates exceptions from event actions and leaves the scheduler state well-defined '
                          'for another run.'],
         'task': 'For nonblocking scheduler runs, return delay until next pending event instead of None',
         'original': 'def run(self, blocking=True):\n'
                     '        \n'
                     '\n'
                     '        \n'
                     '        with self._lock:\n'
                     '            q = self._queue\n'
                     '            delayfunc = self.delayfunc\n'
                     '            timefunc = self.timefunc\n'
                     '            pop = heapq.heappop\n'
                     '            while q:\n'
                     '                time, priority, action, argument, kwargs = checked_event = q[0]\n'
                     '                now = timefunc()\n'
                     '                if now < time:\n'
                     '                    if not blocking:\n'
                     '                        return\n'
                     '                    delayfunc(time - now)\n'
                     '                else:\n'
                     '                    event = pop(q)\n'
                     '                    if event is checked_event:\n'
                     '                        action(*argument, **kwargs)\n'
                     '                        delayfunc(0)\n'
                     '                    else:\n'
                     '                        heapq.heappush(q, event)',
         'updated': 'def run(self, blocking=True):\n'
                    '        \n'
                    '\n'
                    '        \n'
                    '        # localize variable access to minimize overhead\n'
                    '        # and to improve thread safety\n'
                    '        with self._lock:\n'
                    '            q = self._queue\n'
                    '            delayfunc = self.delayfunc\n'
                    '            timefunc = self.timefunc\n'
                    '            pop = heapq.heappop\n'
                    '            while q:\n'
                    '                time, priority, action, argument, kwargs = checked_event = q[0]\n'
                    '                now = timefunc()\n'
                    '                if now < time:\n'
                    '                    if not blocking:\n'
                    '                        return time - now\n'
                    '                    delayfunc(time - now)\n'
                    '                else:\n'
                    '                    event = pop(q)\n'
                    '                    # Verify that the event was not removed or altered\n'
                    '                    # by another thread after we last looked at q[0].\n'
                    '                    if event is checked_event:\n'
                    '                        action(*argument, **kwargs)\n'
                    '                        delayfunc(0)   # Let other threads run\n'
                    '                    else:\n'
                    '                        heapq.heappush(q, event)'}}

import argparse
import ast
import csv
import hashlib
import heapq
import inspect
import io
import json
import logging
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import textwrap
import types
import urllib.parse as url
from unittest.mock import Mock

# Each case receives an independently loaded candidate and fresh dependencies.
# The dependency fixtures model only the interfaces used by these historical functions.
class Response(dict):
    def has_header(self, name):
        return name in self

class Promise:
    def __init__(self, value): self.value = value
    def __str__(self): return self.value

def force_bytes(value, encoding='utf-8', errors='strict'):
    if isinstance(value, bytes): return value
    if isinstance(value, Promise): raise TypeError('Lazy value must be resolved first')
    return str(value).encode(encoding, errors)

class FakeFFmpeg:
    def __init__(self):
        self.calls = []
        self.lines = ['Duration: 00:00:04.00, start: 0.0\n', 'frame=  12 time=00:00:01.00\n', 'frame=  36 time=00:00:04.00\n']
    def Popen(self, cmd, *args, **kwargs):
        self.calls.append((list(cmd), kwargs))
        out = io.StringIO(''.join(self.lines))
        return types.SimpleNamespace(stdout=out, poll=lambda: 0)

class Progress:
    def __init__(self, *args, **kwargs):
        self.updates = []; self.closed = False; self.options = kwargs
    def update(self, delta): self.updates.append(delta)
    def close(self): self.closed = True

# Minimal signed PCM fixture, 1 sample per millisecond, 16-bit mono.
# Exact arithmetic for the chosen test values, independent of audioop availability.
class PCM:
    @staticmethod
    def add(a, b, width):
        assert width == 2 and len(a) == len(b)
        return PCM.pack([max(-32768, min(32767, x+y)) for x,y in zip(PCM.unpack(a), PCM.unpack(b))])
    @staticmethod
    def mul(a, width, factor):
        assert width == 2
        return PCM.pack([max(-32768, min(32767, math.floor(x*factor))) for x in PCM.unpack(a)])
    @staticmethod
    def pack(samples): return struct.pack('<'+'h'*len(samples), *samples)
    @staticmethod
    def unpack(data): return list(struct.unpack('<'+'h'*(len(data)//2), data))

class AudioSegment:
    sample_width = 2
    def __init__(self, data): self._data = data if isinstance(data, bytes) else PCM.pack(data)
    @staticmethod
    def _sync(*segments): return segments
    def _spawn(self, data, **kwargs):
        return AudioSegment(data.getvalue() if hasattr(data,'getvalue') else data)
    def __getitem__(self, item):
        start, stop, step = item.indices(len(self)); assert step == 1
        return AudioSegment(self._data[start*2:stop*2])
    def __len__(self): return len(self._data)//2
    def apply_gain(self, db): return self._spawn(PCM.mul(self._data, 2, 10**(db/20)))
    def __add__(self, db): return self.apply_gain(db)
    def __eq__(self, other): return isinstance(other, AudioSegment) and self._data == other._data
    @property
    def samples(self): return PCM.unpack(self._data)

class Clock:
    def __init__(self): self.now=10; self.delays=[]
    def time(self): return self.now
    def delay(self, seconds):
        self.delays.append(seconds); self.now+=seconds
        if len(self.delays)>100: raise RuntimeError('Unexpected scheduler loop')

class Scheduler:
    def __init__(self, clock):
        self._queue=[]; self._lock=threading.RLock(); self.timefunc=clock.time; self.delayfunc=clock.delay
    def enter(self, t, p, action, args=(), kwargs=None): heapq.heappush(self._queue,(t,p,action,args,kwargs or {}))

DATA={'corpora':{'c-new':{'latest':True,'size':2},'c-old':{'latest':False},'c-implicit':{'size':3}},'models':{'m-new':{'latest':True},'m-old':{'latest':False},'m-implicit':{}}}
WHITE={'D65':{'2':(0.95047,1.,1.08883),'10':(0.94809667673716,1.,1.0730513595166162)}, 'D50':{'2':(0.96422,1.,0.82521),'10':(0.9672062750333777,1.,0.8142801513128616)}}

def make_env(name):
    env={'__name__':'candidate','__builtins__':__builtins__, 'math':math,'sys':sys,'io':io,'re':re,'json':json,'heapq':heapq,'os':os,'shutil':shutil,'logging':logging,'logger':logging.getLogger('fixture'), 'quote':url.quote,'quote_plus':url.quote_plus,'force_bytes':force_bytes,'force_str':str,'force_text':str,'Promise':Promise,'cc_delim_re':re.compile(r'\s*,\s*'),'AudioSegment':AudioSegment,'StringIO':io.BytesIO,'BytesIO':io.BytesIO,'audioop':PCM,'db_to_float':lambda db,using_amplitude=True:10**(db/(20 if using_amplitude else 10)), 'DATA_LIST_URL':'fixture://catalog','urlopen':lambda *a,**k:io.BytesIO(json.dumps(DATA).encode()), 'Error':shutil.Error,'copy2':shutil.copy2,'copytree':shutil.copytree,'rmtree':shutil.rmtree,'_samefile':shutil._samefile,'_basename':shutil._basename,'_destinsrc':shutil._destinsrc}
    fixtures={}
    if name=='count_frames':
        ff=FakeFFmpeg(); bars=[]
        def tqdm(*a,**k):
            p=Progress(*a,**k); bars.append(p); return p
        env.update(im_ffm=types.SimpleNamespace(get_ffmpeg_exe=lambda:'ffmpeg'),subprocess=types.SimpleNamespace(Popen=ff.Popen,STDOUT=subprocess.STDOUT,PIPE=subprocess.PIPE),tqdm=tqdm,convert_to_secs=lambda h,m,s:float(h)*3600+float(m)*60+float(s))
        fixtures.update(ff=ff,bars=bars)
    if name in ('lab2xyz','rotate'):
        import numpy as np
        env['np']=np
        if name=='lab2xyz':
            def prepare(a):
                a=np.asarray(a,dtype=float)
                if a.ndim!=3 or a.shape[-1]!=3: raise ValueError('expected (rows, cols, 3)')
                return a
            def xyz(illuminant, observer):
                try:return np.array(WHITE[illuminant.upper()][str(observer)])
                except KeyError:raise ValueError('unknown white point')
            env.update(_prepare_colorarray=prepare,lab_ref_white=xyz('D65',2),get_xyz_coords=xyz)
        else:
            from skimage.transform import SimilarityTransform, warp
            calls=[]
            def tracked_warp(image, inverse_map, *a,**k):
                bound=inspect.signature(warp).bind(image,inverse_map,*a,**k); calls.append((inverse_map,a,dict(bound.arguments))); return warp(image,inverse_map,*a,**k)
            env.update(SimilarityTransform=SimilarityTransform,warp=tracked_warp);fixtures['warp']=calls
    return env,fixtures

# Accept raw Python or exactly one fenced Python block. No automatic code repair.
def extract_code(text):
    text=textwrap.dedent(text.lstrip('\ufeff')).strip()
    try: ast.parse(text); return text
    except SyntaxError: pass
    blocks=re.findall(r'(?ms)^\s*```(?:python|py)?\s*\n(.*?)^\s*```\s*$',text)
    if len(blocks)==1:
        block=textwrap.dedent(blocks[0]).strip(); ast.parse(block); return block
    raise ValueError('Expected valid Python or one fenced Python block; no code repaired')

def load(name, code):
    env,fix=make_env(name)
    tree=ast.parse(extract_code(code))
    # Avoid executing arbitrary module-level statements. Imports/helpers are allowed;
    # the selected function and its helpers still execute with normal Python privileges.
    for node in tree.body:
        if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Import,ast.ImportFrom,ast.ClassDef,ast.Assign,ast.AnnAssign)) and not (isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str)):
            raise ValueError('Unexpected top-level statement; supply function and dependencies only')
    exec(compile(tree,'<candidate>','exec'),env)
    f=env.get(name)
    if not callable(f): raise ValueError(f'Expected function {name}')
    return f,env,fix

def eq(actual,expected):
    if actual != expected: raise AssertionError(f'Expected {expected!r}, got {actual!r}')
def close(actual,expected):
    import numpy as np
    np.testing.assert_allclose(actual,expected,rtol=1e-6,atol=1e-7)
def raises(kind,func,*a,**k):
    try:func(*a,**k)
    except kind:return
    raise AssertionError(f'Expected {kind.__name__}')
def feature(f,names,value,*args,**kwargs):
    # Permit alternate descriptive argument names for features where the task
    # does not mandate spelling. Explicit canonical names take precedence.
    parameters=inspect.signature(f).parameters
    for name in names:
        if name in parameters:return f(*args,**kwargs,**{name:value})
    if any(p.kind==inspect.Parameter.VAR_KEYWORD for p in parameters.values()): return f(*args,**kwargs,**{names[0]:value})
    raise AssertionError('Missing optional feature argument: '+ '/'.join(names))

CASES={n:{k:[] for k in ('R1','R2','R3','R4','CHANGE')} for n in REFERENCES}
def case(name,requirement):
    def register(func): CASES[name][requirement].append(func);return func
    return register

# Django Vary (ordinary behavior separate from the intended wildcard override).
@case('patch_vary_headers','R1')
def vary_add(f,e,x):
    r=Response(); f(r,['Accept','Cookie']);eq(r['Vary'],'Accept, Cookie')
@case('patch_vary_headers','R2')
def vary_keep(f,e,x):
    r=Response(Vary='Accept'); f(r,['Cookie']);eq(r['Vary'],'Accept, Cookie')
    f(r,[]);eq(r['Vary'],'Accept, Cookie')
@case('patch_vary_headers','R3')
def vary_case(f,e,x):
    r=Response(Vary='Accept, Cookie');f(r,['accept','COOKIE','Origin']);eq(r['Vary'],'Accept, Cookie, Origin')
@case('patch_vary_headers','R4')
def vary_order(f,e,x):
    r=Response(Vary='Zeta, Alpha, Middle');f(r,['Beta']);eq(r['Vary'],'Zeta, Alpha, Middle, Beta')
@case('patch_vary_headers','CHANGE')
def vary_new_star(f,e,x):
    for old,new in [({},['*','Accept']),({'Vary':'Accept'},['Cookie','*']),({'Vary':'*'},['Accept']),({'Vary':'Accept, *'},[])]:
        r=Response(old);f(r,new);eq(r['Vary'],'*')

# FFmpeg mocked stdout and command recording. No media or FFmpeg needed.
@case('count_frames','R1')
def frames_type(f,e,x):
    raises(AssertionError,f,123);eq(x['ff'].calls,[])
@case('count_frames','R2')
def frames_stream(f,e,x):
    f('video.mp4');cmd=x['ff'].calls[0][0];eq(cmd[cmd.index('-map')+1],'0:v:0');eq(cmd[cmd.index('-i')+1],'video.mp4');eq(cmd[-1],'-');eq(cmd[cmd.index('-f')+1],'null');assert 'copy' not in cmd
@case('count_frames','R3')
def frames_result(f,e,x):
    r=f('video.mp4');eq(type(r),int);eq(r,36)
    x['ff'].lines=[];eq(f('empty.mp4'),0)
@case('count_frames','R4')
def frames_progress(f,e,x):
    f('video.mp4');eq(len(x['bars']),1);b=x['bars'][0];eq(b.options['total'],4);eq(b.updates,[1,3]);eq(b.closed,True)
@case('count_frames','CHANGE')
def frames_fast(f,e,x):
    eq(feature(f,['fast','fast_mode','fast_count','fast_counting'],True,'video.mp4'),36);cmd=x['ff'].calls[-1][0]
    assert any(cmd[i] in ('-c','-codec','-c:v','-codec:v','-vcodec','-c:v:0') and cmd[i+1]=='copy' for i in range(len(cmd)-1)), 'Fast mode must stream-copy'
    assert '0:v:0' in cmd
    eq(feature(f,['fast','fast_mode','fast_count','fast_counting'],False,'video.mp4'),36);assert 'copy' not in x['ff'].calls[-1][0]

@case('iri_to_uri','R1')
def iri_none(f,e,x):eq(f(None),None)
@case('iri_to_uri','R2')
def iri_text_bytes(f,e,x):
    eq(f('/I ♥ Django/'),'/I%20%E2%99%A5%20Django/');eq(f(b'/I \xe2\x99\xa5 Django/'),'/I%20%E2%99%A5%20Django/')
@case('iri_to_uri','R3')
def iri_unsafe(f,e,x):eq(f('a b<>"\\'), 'a%20b%3C%3E%22%5C')
@case('iri_to_uri','R4')
def iri_safe(f,e,x):
    s="/#%[]=:;$&()+,!?*@'~";eq(f(s),s);eq(f('/x%20#y'),'/x%20#y')
@case('iri_to_uri','CHANGE')
def iri_lazy(f,e,x):eq(f(Promise('/I ♥/')),'/I%20%E2%99%A5/')

@case('urlencode','R1')
def enc_mapping(f,e,x):
    eq(f({'a b':'c d','n':3}),'a+b=c+d&n=3');eq(f([('a','b')]),'a=b');eq(f({}),'');raises(TypeError,f,'abc')
@case('urlencode','R2')
def enc_order(f,e,x):eq(f([('z','1'),('a','2'),('z','3')]),'z=1&a=2&z=3')
@case('urlencode','R3')
def enc_sequence(f,e,x):
    eq(f([('a',[1,2]),('empty',[]),('s','xy'),('b',b'xy')],doseq=True),'a=1&a=2&s=xy&b=xy');eq(f({'a':[1,2]}),'a=%5B1%2C+2%5D')
@case('urlencode','R4')
def enc_options(f,e,x):
    eq(f([(b'k /',b'v /'),('é','é€')],safe='/',encoding='latin-1',errors='ignore'),'k+/=v+/&%E9=%E9');eq(f({'é':'é'},encoding='ascii',errors='replace'),'%3F=%3F')
@case('urlencode','CHANGE')
def enc_custom(f,e,x):
    names=['quote_via','quote_func','quote_function','quoting_function','quoter','quote']
    eq(feature(f,names,url.quote,{'a b':'c d'}),'a%20b=c%20d')
    eq(feature(f,names,url.quote,[(b'a b',[b'x y','z w'])],doseq=True),'a%20b=x%20y&a%20b=z%20w')
    eq(f({'a b':'c d'}),'a+b=c+d')

@case('lab2xyz','R1')
def lab_convert(f,e,x):
    np=e['np'];a=np.array([[[100.,0,0],[0.,0,0],[50.,0,0]]]); expected=np.array([[list(WHITE['D65']['2']),[0.,0.,0.],np.array(WHITE['D65']['2'])*((50+16)/116)**3]])
    close(f(a),expected)
    # Nonneutral colors independently computed with the scalar CIE transform.
    colors=[(25,32,-18),(80,-40,24),(4,0,0)]
    def inv(t): return t**3 if t>0.2068966 else (t-16/116)/7.787
    expected=[]
    for L,aa,bb in colors:
        y=(L+16)/116;expected.append([inv(y+aa/500)*WHITE['D65']['2'][0],inv(y),inv(y-bb/200)*WHITE['D65']['2'][2]])
    close(f(np.array([colors],dtype=float)),np.array([expected]))
@case('lab2xyz','R2')
def lab_shape(f,e,x):
    np=e['np'];raises(ValueError,f,np.zeros((2,3)));raises(ValueError,f,np.zeros((2,3,4)))
@case('lab2xyz','R3')
def lab_dims(f,e,x):
    a=e['np'].zeros((2,5,3));eq(f(a).shape,(2,5,3))
@case('lab2xyz','R4')
def lab_default(f,e,x):close(f(e['np'].array([[[100.,0,0]]]))[0,0],WHITE['D65']['2'])
@case('lab2xyz','CHANGE')
def lab_white(f,e,x):
    a=e['np'].array([[[100.,0,0],[50,0,0]]]);
    close(f(a,illuminant='D50')[0,0],WHITE['D50']['2']);close(f(a,observer=10)[0,0],WHITE['D65']['10']);close(f(a,illuminant='D50',observer=10)[0,0],WHITE['D50']['10'])
    close(f(a),f(a,illuminant='D65',observer=2))

@case('overlay','R1')
def overlay_at(f,e,x):eq(f(AudioSegment([100]*5),AudioSegment([20,30]),position=2).samples,[100,100,120,130,100])
@case('overlay','R2')
def overlay_prefix(f,e,x):
    a=AudioSegment([10,20,30,40]);eq(f(a,AudioSegment([5,5,5]),position=2).samples,[10,20,35,45]);eq(a.samples,[10,20,30,40])
@case('overlay','R3')
def overlay_repeat(f,e,x):
    a=AudioSegment([100]*5);b=AudioSegment([20,30]);eq(f(a,b).samples,[120,130,100,100,100]);eq(f(a,b,times=2).samples,[120,130,120,130,100]);eq(f(a,b,loop=True).samples,[120,130,120,130,120])
@case('overlay','R4')
def overlay_zero(f,e,x):
    a=AudioSegment([100,200]);r=f(a,AudioSegment([5]),times=0);eq(r.samples,a.samples);assert r is not a
@case('overlay','CHANGE')
def overlay_gain(f,e,x):
    names=['gain_during_overlay','gain','gain_db','underlying_gain','base_gain','gain_adjustment'];a=AudioSegment([1000]*6);b=AudioSegment([200,200]);
    eq(feature(f,names,-20,a,b,position=1).samples,[1000,300,300,1000,1000,1000]);eq(feature(f,names,0,a,b,position=1).samples,[1000,1200,1200,1000,1000,1000]);eq(feature(f,names,-20,a,b,position=1,times=2).samples,[1000,300,300,300,300,1000]);eq(feature(f,names,20,a,b,position=1).samples,[1000,10200,10200,1000,1000,1000])

@case('info','R1')
def info_catalog(f,e,x):
    r=f();eq(set(r),{'corpora','models'});eq(r['corpora']['c-new'],DATA['corpora']['c-new']);eq(r['models']['m-new'],DATA['models']['m-new'])
@case('info','R2')
def info_named(f,e,x):eq(f('c-old'),DATA['corpora']['c-old']);eq(f('m-new'),DATA['models']['m-new'])
@case('info','R3')
def info_missing(f,e,x):raises(ValueError,f,'missing')
@case('info','R4')
def info_latest(f,e,x):
    r=f();eq(set(r['corpora']),{'c-new','c-implicit'});eq(set(r['models']),{'m-new','m-implicit'});eq(f(show_only_latest=False),DATA)
@case('info','CHANGE')
def info_names(f,e,x):
    r=f(name_only=True);eq(set(r),{'corpora','models'});
    for key in r:
        assert isinstance(r[key],(list,tuple,set)), 'Expected collection of names, not metadata';assert all(isinstance(v,str) for v in r[key]);
        # Ambiguous whether the old latest filter applies in name-only mode.
        # Both all names (historical update) and filtered latest names are accepted.
        actual=set(r[key]);all_names=set(DATA[key]);latest={k for k,v in DATA[key].items() if v.get('latest',True)};assert actual in (all_names,latest), f'Wrong names: {actual}'

@case('rotate','R1')
def rot_angle(f,e,x):
    np=e['np'];a=np.arange(9,dtype=float).reshape(3,3)/8;close(f(a,90,order=0),np.rot90(a))
@case('rotate','R2')
def rot_center(f,e,x):
    np=e['np'];a=np.zeros((5,5));a[2,2]=1.;close(f(a,90,order=0),a)
@case('rotate','R3')
def rot_size(f,e,x):
    a=e['np'].zeros((3,5));eq(f(a,90,order=0).shape,(3,5));eq(f(a,45,resize=True,order=0).shape,(6,6))
@case('rotate','R4')
def rot_forward(f,e,x):
    a=e['np'].zeros((3,5));f(a,22,order=0,mode='edge',cval=.25);assert x['warp'], 'warp not called';_,args,k=x['warp'][-1];eq(k.get('order'),0);eq(k.get('mode'),'edge');eq(k.get('cval'),.25)
@case('rotate','CHANGE')
def rot_custom(f,e,x):
    np=e['np'];a=np.zeros((5,5));a[1,1]=1.;names=['center','rotation_center','origin','pivot'];r=feature(f,names,(1,1),a,90,order=0);close(r,a)
    r=feature(f,names,(2,2),a,90,order=0);close(r,np.rot90(a));close(f(a,90,order=0),r)
    a=np.zeros((5,5));a[1,3]=1.;close(feature(f,names,(3,1),a,90,order=0),a)

# Real temporary files, simulated cross-filesystem rename error. No actual symlink
# privilege needed for the symlink branch (recording fixture).
class OSProxy:
    def __init__(self):self.calls=[];self.force=False;self.fake_link=False
    def __getattr__(self,n):return getattr(os,n)
    def rename(self,src,dst):
        self.calls.append((src,dst))
        if self.force:raise OSError('simulated cross-filesystem rename failure')
        return os.rename(src,dst)

def moving(f,e):
    p=OSProxy();e['os']=p;return p
@case('move','R1')
def move_file(f,e,x):
    moving(f,e)
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/'src';t=Path(d)/'dst';s.write_text('contents');eq(f(str(s),str(t)),str(t));assert not s.exists();eq(t.read_text(),'contents')
@case('move','R2')
def move_dir(f,e,x):
    moving(f,e)
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/'src';t=Path(d)/'dst';t.mkdir();s.write_text('hello');eq(f(str(s),str(t)),str(t/'src'));eq((t/'src').read_text(),'hello');s.write_text('other');raises(shutil.Error,f,str(s),str(t));eq(s.read_text(),'other')
@case('move','R3')
def move_fallback(f,e,x):
    p=moving(f,e);p.force=True
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/'src';t=Path(d)/'dst';s.write_text('abc');eq(f(str(s),str(t)),str(t));eq(p.calls,[(str(s),str(t))]);assert not s.exists();eq(t.read_text(),'abc')
@case('move','R4')
def move_tree(f,e,x):
    p=moving(f,e);p.force=True
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/'src';t=Path(d)/'dst';(s/'sub').mkdir(parents=True);(s/'sub'/'file').write_text('abc');eq(f(str(s),str(t)),str(t));assert not s.exists();eq((t/'sub'/'file').read_text(),'abc');raises(shutil.Error,f,str(t),str(t/'child'))
@case('move','R4')
def move_symlink(f,e,x):
    calls=[];p=OSProxy();p.force=True
    p.path=types.SimpleNamespace(isdir=lambda _:False,islink=lambda _:True);p.readlink=lambda _:'target';p.symlink=lambda link,dest:calls.append(('symlink',link,dest));p.unlink=lambda src:calls.append(('unlink',src));e['os']=p
    eq(f('link','dest'),'dest');eq(calls,[('symlink','target','dest'),('unlink','link')])
@case('move','CHANGE')
def move_copy(f,e,x):
    names=['copy_function','copy_func','copy_fn','copy'];p=moving(f,e);p.force=True;calls=[]
    def custom(a,b):calls.append((str(a),str(b)));return shutil.copy2(a,b)
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/'src';t=Path(d)/'dst';s.write_text('abc');eq(feature(f,names,custom,str(s),str(t)),str(t));eq(calls,[(str(s),str(t))]);assert not s.exists();eq(t.read_text(),'abc')
        s=Path(d)/'tree';t=Path(d)/'target';s.mkdir();(s/'file').write_text('def');calls.clear();eq(feature(f,names,custom,str(s),str(t)),str(t));eq(len(calls),1);eq((t/'file').read_text(),'def');assert not s.exists()

@case('run','R1')
def sched_order(f,e,x):
    c=Clock();s=Scheduler(c);out=[];s.enter(9,2,out.append,('second',));s.enter(8,5,out.append,('first',));s.enter(9,1,out.append,('priority',));f(s);eq(out,['first','priority','second']);eq(s._queue,[])
@case('run','R2')
def sched_block(f,e,x):
    c=Clock();s=Scheduler(c);out=[];s.enter(13,1,out.append,('a',));s.enter(15,1,out.append,('b',));f(s);eq(out,['a','b']);eq(c.now,15);eq([v for v in c.delays if v>0],[3,2]);eq(s._queue,[])
@case('run','R3')
def sched_nonblock(f,e,x):
    c=Clock();s=Scheduler(c);out=[];s.enter(9,1,out.append,('due',));s.enter(15,1,out.append,('future',));f(s,blocking=False);eq(out,['due']);eq(c.now,10);eq(len(s._queue),1);eq(s._queue[0][0],15);assert all(v==0 for v in c.delays)
@case('run','R4')
def sched_exception(f,e,x):
    c=Clock();s=Scheduler(c);out=[]
    def bad():raise RuntimeError('action failed')
    s.enter(8,1,bad);s.enter(9,1,out.append,('survived',));raises(RuntimeError,f,s);eq(len(s._queue),1);f(s);eq(out,['survived']);eq(s._queue,[])
@case('run','CHANGE')
def sched_delay(f,e,x):
    c=Clock();s=Scheduler(c);out=[];s.enter(15,1,out.append,('future',));eq(f(s,blocking=False),5);eq(c.delays,[]);eq(len(s._queue),1);c.now=12;eq(f(s,blocking=False),3);c.now=15;eq(f(s,blocking=False),None);eq(out,['future'])

ALIASES={'audio_overlay':'overlay','scheduler_run':'run','AudioSegment.overlay':'overlay','scheduler.run':'run'}
def normalize(name):return ALIASES.get(name,name)
def evaluate(name, code):
    results=[]
    for group,tests in CASES[name].items():
        for test in tests:
            try:
                f,e,x=load(name,code);test(f,e,x)
                status,detail='PASS',''
            except (ImportError,ModuleNotFoundError) as exc:
                status,detail='ERROR',f'{type(exc).__name__}: {exc}'
            except Exception as exc:
                status,detail='FAIL',f'{type(exc).__name__}: {exc}'
            results.append(dict(requirement=group,test=test.__name__,result=status,detail=detail))
    return results

def summarize(results):
    out={}
    for key in ('R1','R2','R3','R4','CHANGE'):
        statuses=[r['result'] for r in results if r['requirement']==key]
        out[key]='ERROR' if not statuses or 'ERROR' in statuses else ('PASS' if all(s=='PASS' for s in statuses) else 'FAIL')
    return out

# Mutation controls: each change removes or damages a specific required behavior.
# Independently checked using the exact dataset original and historical update.
MUTATIONS={
'patch_vary_headers': [('R1',"response['Vary'] = ', '.join(vary_headers + additional_headers)","response['Vary'] = ', '.join(vary_headers)"),('R2','vary_headers + additional_headers','additional_headers'),('R3','if newheader.lower() not in existing_headers','if newheader not in existing_headers'),('R4','vary_headers + additional_headers','sorted(vary_headers + additional_headers)')],
'count_frames':[('R1','assert isinstance(filename, str), "Video path must be a string"','pass'),('R2','"0:v:0"','"0:v:1"'),('R3','return frames','return 0'),('R4','pbar.close()','pass')],
'iri_to_uri':[('R1','return iri','return ""'),('R2','force_bytes(iri)','str(iri)'),('R3','return quote(force_bytes(iri), safe=b"/#%[]=:;$&()+,!?*@\'~")','return force_bytes(iri).decode()'),('R4','/#%[]=:;$&()+,!?*@\'~','/[]=:;$&()+,!?*@\'~')],
'urlencode':[('R1','query = query.items()','query = []'),('R2',"return '&'.join(l)","return '&'.join(sorted(l))"),('R3','if not doseq:','if True:'),('R4','quote_plus(str(k), safe, encoding, errors)','quote_plus(str(k))')],
'lab2xyz':[('R1','return out','return out * 0'),('R2','arr = _prepare_colorarray(lab).copy()','arr = np.resize(lab, (2, 2, 3))'),('R3','return out','return out[:1]'),('R4','out *= lab_ref_white','out *= 1')],
'overlay':[('R1','seg1 = seg1[position:]._data','seg1 = seg1[0:]._data'),('R2','output.write(seg1[:position]._data)','output.write(bytes(len(seg1[:position]._data)))'),('R3','times = -1','times = 1'),('R4','return self._spawn(self._data)','return self')],
'info':[('R1','"corpora": {name: data','"corpora": {name: None'),('R2',"return information['corpora'][name]","return {}"),('R3','raise ValueError("Incorrect model/corpus name")','return None'),('R4','if not show_only_latest:','if False:')],
'rotate':[('R1','np.deg2rad(angle)','np.deg2rad(-angle)'),('R2','np.array((cols, rows)) / 2. - 0.5','np.array((0., 0.))'),('R3','if resize:','if False:'),('R4','mode=mode, cval=cval','mode="constant", cval=0.')],
'move':[('R1','return real_dst','return None'),('R2','raise Error("Destination path \'%s\' already exists" % real_dst)','pass'),('R3','except OSError:','except ValueError:'),('R4','copytree(src, real_dst, symlinks=True)','pass')],
'run':[('R1','action(*argument, **kwargs)','pass'),('R2','delayfunc(time - now)','return'),('R3','if not blocking:','if False:'),('R4','action(*argument, **kwargs)','\n                        try: action(*argument, **kwargs)\n                        except RuntimeError: pass')],
}

def self_test():
    errors=[]; report=[]
    for name,r in REFERENCES.items():
        for label,wanted in [('original','FAIL'),('updated','PASS')]:
            results=evaluate(name,r[label]);summary=summarize(results);expected={k:'PASS' for k in ('R1','R2','R3','R4')};expected['CHANGE']=wanted
            print(f'{name:20} {label:8} {summary}')
            for item in results:report.append(dict(function=name,control=label,**item))
            if summary!=expected:
                errors.append(f'{name} {label}: {summary} != {expected}');print([v for v in results if v['result']!='PASS'])
        for key,before,after in MUTATIONS[name]:
            original=r['original'];assert before in original,(name,key,before)
            mutant=original.replace(before,after,1)
            # Ensure negative controls are syntactically valid and independently executable.
            ast.parse(mutant)
            results=evaluate(name,mutant);summary=summarize(results)
            for item in results:
                if item['requirement']==key:report.append(dict(function=name,control='mutant_'+key,**item))
            if summary[key]!='FAIL':errors.append(f'{name} mutant {key} survived: {summary}')
    target=Path(__file__).resolve().parent/'Test_Suite_Validation.csv'
    write_csv(target,report,['function','control','requirement','test','result','detail'])
    print('\nValidation:', 'PASS' if not errors else 'FAIL', '| 20 dataset controls and 40 requirement mutants')
    for error in errors:print(error)
    return not errors

def write_csv(path,rows,fields):
    temp=path.with_suffix(path.suffix+'.tmp')
    with temp.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    temp.replace(path)

def child(name,code,timeout):
    # Separate process per candidate protects the parent against accidental hangs.
    # NOT a sandbox: execute only reviewed code, ideally under a restricted account/VM.
    with tempfile.TemporaryDirectory(prefix='cs5090_') as tmp:
        inp=Path(tmp)/'input.json';out=Path(tmp)/'output.json'
        inp.write_text(json.dumps({'name':name,'code':code}),encoding='utf-8')
        env={k:v for k,v in os.environ.items() if not any(word in k.upper() for word in ('API_KEY','TOKEN','SECRET','PASSWORD'))}
        try:
            proc=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(inp),str(out)],cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',timeout=timeout)
            if proc.returncode or not out.exists():raise RuntimeError(f'Worker exited {proc.returncode}: {proc.stderr[-800:]}')
            return json.loads(out.read_text(encoding='utf-8'))
        except (subprocess.TimeoutExpired,RuntimeError,ValueError) as exc:
            return [dict(requirement=k,test='worker',result='ERROR',detail=str(exc)) for k in CASES[name]]

def read_trials(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not {'function','modified_function'}<=set(reader.fieldnames):raise ValueError(f'{path}: expected function and modified_function columns')
        for i,r in enumerate(reader,2):
            if r.get('status','completed').lower()!='completed':
                print(f'Skipping incomplete row {i} in {path.name}');continue
            yield {'source_file':path.name,'csv_row':i,'function':normalize(r['function']),'documentation_source':r.get('documentation_source','manual'),'model':r.get('model','unknown'),'workbook_row':r.get('workbook_row',''),'prompt_sha256':r.get('prompt_sha256',''),'code':r['modified_function']}

def main():
    parser=argparse.ArgumentParser(description='Behavioral tests for the 10 CS5090 functions. Run reviewed code only.')
    parser.add_argument('--csv',nargs='+',type=Path,help='One or more maintenance output CSVs')
    parser.add_argument('--function',choices=list(REFERENCES)+list(ALIASES),help='Name of single function to test')
    parser.add_argument('--code',type=Path,help='Single .py or .txt candidate file')
    parser.add_argument('--folder',type=Path,help='Directory of .py files named by function (e.g. rotate.py)')
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent,help='Output directory')
    parser.add_argument('--timeout',type=int,default=60,help='Maximum seconds per candidate')
    parser.add_argument('--self-test',action='store_true',help='Check historical originals, updates and negative controls')
    parser.add_argument('--worker',nargs=2,help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.worker:
        inp,out=map(Path,args.worker);data=json.loads(inp.read_text(encoding='utf-8'));out.write_text(json.dumps(evaluate(data['name'],data['code'])),encoding='utf-8');return 0
    try:import numpy;import skimage
    except ImportError:
        print('Install the two numerical dependencies: python -m pip install numpy scikit-image');return 2
    if args.self_test:return 0 if self_test() else 1
    if bool(args.function)!=bool(args.code):parser.error('--function and --code must be supplied together')
    items=[]
    if args.code:items.append(dict(source_file=str(args.code),csv_row='',function=normalize(args.function),documentation_source='manual',model='manual',workbook_row='',prompt_sha256='',code=args.code.read_text(encoding='utf-8-sig')))
    if args.folder:
        for path in sorted(args.folder.glob('*.py')):
            name=normalize(path.stem.removesuffix('_modified'))
            if name not in REFERENCES:print('Skipping unrecognized file',path.name);continue
            items.append(dict(source_file=str(path),csv_row='',function=name,documentation_source='manual',model='manual',workbook_row='',prompt_sha256='',code=path.read_text(encoding='utf-8-sig')))
    csv_paths=args.csv or ([] if args.code or args.folder else [p for p in (Path(__file__).resolve().parent/'GPT_Maintenance_Results.csv',Path(__file__).resolve().parent/'Qwen_Maintenance_Results.csv') if p.exists()])
    for path in csv_paths:items.extend(read_trials(path))
    if not items:print('No completed candidates found. Put your maintenance CSVs next to this script, or use --csv / --function and --code.');return 2
    args.out.mkdir(parents=True,exist_ok=True)
    summary=[];details=[]
    idfields=['source_file','csv_row','function','documentation_source','model','workbook_row','prompt_sha256','code_sha256']
    print('Testing',len(items),'candidates. Only run code you trust.')
    for index,item in enumerate(items,1):
        name=item['function'];code=item.pop('code');item['code_sha256']=hashlib.sha256(code.encode('utf-8')).hexdigest()
        if name not in REFERENCES:print('Unknown function:',name);continue
        results=child(name,code,args.timeout);scores=summarize(results);passed=sum(scores[k]=='PASS' for k in ('R1','R2','R3','R4'));errors=sum(scores[k]=='ERROR' for k in ('R1','R2','R3','R4'))
        summary.append(dict(**item,**scores,requirements_passed=passed,requirements_total=4,requirements_errors=errors,requirements_percent='' if errors else 25*passed,change_passed=1 if scores['CHANGE']=='PASS' else (0 if scores['CHANGE']=='FAIL' else ''),all_passed='YES' if passed==4 and scores['CHANGE']=='PASS' else 'NO',modified_function=code))
        for result in results:
            group=result['requirement'];desc=REFERENCES[name]['task'] if group=='CHANGE' else REFERENCES[name]['requirements'][int(group[1])-1]
            details.append(dict(**item,**result,description=desc))
        print(f'[{index}/{len(items)}] {name} | {item["documentation_source"]} | {passed}/4 | Change {scores["CHANGE"]}',flush=True)
        write_csv(args.out/'Maintenance_Test_Summary.csv',summary,idfields+['R1','R2','R3','R4','CHANGE','requirements_passed','requirements_total','requirements_errors','requirements_percent','change_passed','all_passed','modified_function'])
        write_csv(args.out/'Maintenance_Test_Details.csv',details,idfields+['requirement','description','test','result','detail'])
    print('Saved Maintenance_Test_Summary.csv and Maintenance_Test_Details.csv in',args.out)
    return 0

if __name__=='__main__':sys.exit(main())
