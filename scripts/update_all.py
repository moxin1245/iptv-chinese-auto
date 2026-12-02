# -*- coding: utf-8 -*-
"""Daily update for the 5 full (non-slice) Chinese playlists.

Downloads each upstream source fresh, re-translates display names and
group-titles to Chinese with the same dictionaries/rules used for the
original delivered files, and writes playlists/<name>.

Format: <Chinese name> <suffix> (<original name>); names already in
Chinese are kept as-is; untranslatable names are kept as-is. URLs,
tvg-id, tvg-logo, #EXTM3U header and all other attributes untouched.

Run from the repo root:  python3 scripts/update_all.py
(The 9 iptv-org slices are updated separately by scripts/update.py.)

How each source is translated:
- iptv-org full index: reuses scripts/update.py process() + the shared
  dictionary in scripts/translate.py (identical to the original script).
- Free-TV, Pluto TV, TDTChannels, lilei6900s: each translator is a
  standalone script in scripts/full_sources/; it is run as a subprocess
  in a temp dir holding the freshly downloaded source under the exact
  filename the script expects (SRC). Pluto reuses the Free-TV dictionary
  via the sibling file freetv_translate.py (no absolute paths).
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FULL = os.path.join(HERE, "full_sources")

# key -> (upstream URL, translator script in full_sources/, source
#         filename the script expects, filename the script produces,
#         target file in playlists/)
SOURCES = {
    "iptv_full": (
        "https://iptv-org.github.io/iptv/index.m3u",
        None, "index.m3u", "iptv-chinese.m3u", "iptv-chinese.m3u"),
    "tdt": (
        "https://www.tdtchannels.com/lists/tvradio.m3u",
        "tdt_translate.py", "tvradio-original.m3u",
        "tvradio-chinese.m3u", "tvradio-chinese.m3u"),
    "freetv": (
        "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8",
        "freetv_translate.py", "playlist.m3u8",
        "playlist-chinese.m3u8", "playlist-chinese.m3u8"),
    "lilei": (
        "https://raw.githubusercontent.com/lilei6900s/iptv/main/iptv.m3u",
        "lilei_translate.py", "iptv-original.m3u",
        "iptv-chinese.m3u", "lilei-chinese.m3u"),
    "pluto": (
        "https://raw.githubusercontent.com/BuddyChewChew/app-m3u-generator/main/playlists/plutotv_all.m3u",
        "pluto_translate.py", "plutotv-original.m3u",
        "plutotv-chinese.m3u", "plutotv-chinese.m3u"),
}


def download(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "iptv-chinese-auto/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode("utf-8")


def verify(orig_lines, new_lines):
    """Line count equal, every non-# line (URLs) identical, no empty
    display names. Returns a dict of check results."""
    return {
        "lines_orig": len(orig_lines),
        "lines_new": len(new_lines),
        "lines_equal": len(orig_lines) == len(new_lines),
        "url_mismatch_lines": sum(
            1 for a, b in zip(orig_lines, new_lines)
            if not a.startswith("#") and a != b),
        "empty_display": sum(
            1 for l in new_lines if l.startswith("#EXTINF")
            and l.rsplit(",", 1)[1].strip() == ""),
        "extinf_count": sum(
            1 for l in new_lines if l.startswith("#EXTINF")),
    }


def run_subprocess_translator(script, src_name, produced_name, text,
                              out_path):
    """Run a standalone translator script in a temp dir and move its
    output to out_path. Returns the translator's stdout."""
    with tempfile.TemporaryDirectory(prefix="iptv-full-") as td:
        with open(os.path.join(td, src_name), "w",
                  encoding="utf-8") as f:
            f.write(text)
        proc = subprocess.run(
            [sys.executable, os.path.join(FULL, script)],
            cwd=td, capture_output=True, text=True, timeout=600)
        print(proc.stdout, end="")
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            raise RuntimeError(
                f"{script} failed with exit code {proc.returncode}")
        built = os.path.join(td, produced_name)
        if not os.path.exists(built):
            raise RuntimeError(
                f"{script} did not produce {produced_name}")
        shutil.move(built, out_path)


def main():
    out_dir = os.path.join(ROOT, "playlists")
    os.makedirs(out_dir, exist_ok=True)

    # iptv-org full index reuses the shared slices machinery.
    spec = importlib.util.spec_from_file_location(
        "slices_update", os.path.join(HERE, "update.py"))
    slices_update = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(slices_update)

    all_reports = {}
    for key, (url, script, src_name, produced_name,
             dst_name) in SOURCES.items():
        print(f"Downloading {key}: {url}", flush=True)
        text = download(url)
        lines = text.splitlines()
        dst = os.path.join(out_dir, dst_name)
        if script is None:
            # iptv-org full index: same process() as the 9 slices.
            rep = slices_update.process(lines, dst)
            checks = verify(lines, open(dst, encoding="utf-8").read()
                            .splitlines())
            rep.update(checks)
        else:
            run_subprocess_translator(script, src_name, produced_name,
                                      text, dst)
            new_lines = open(dst, encoding="utf-8").read().splitlines()
            rep = verify(lines, new_lines)
        all_reports[key] = rep
        print(f"{key}: {dst_name} channels={rep['extinf_count']} "
              f"lines={rep['lines_orig']}->{rep['lines_new']} "
              f"url_bad={rep['url_mismatch_lines']} "
              f"empty={rep['empty_display']}", flush=True)
        assert rep["lines_equal"], f"{key}: line count changed!"
        assert rep["url_mismatch_lines"] == 0, f"{key}: URLs changed!"
        assert rep["empty_display"] == 0, f"{key}: empty display names!"
    json.dump(all_reports, open(
        os.path.join(ROOT, "update-report-full.json"), "w",
        encoding="utf-8"), ensure_ascii=False, indent=2)
    print("TOTAL channels:",
          sum(r["extinf_count"] for r in all_reports.values()))


if __name__ == "__main__":
    main()
