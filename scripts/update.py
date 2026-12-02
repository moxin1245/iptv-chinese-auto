# -*- coding: utf-8 -*-
"""Daily update: download the 9 iptv-org slices, translate display names
and group-titles to Chinese, write playlists/*-chinese.m3u.

Format: <Chinese name> <res suffix> (<original base name>)
Only the display name after the last comma of #EXTINF lines and the
group-title="..." value are changed. URLs, tvg-id, tvg-logo, #EXTM3U header
and all other attributes untouched. Untranslatable names kept as-is.

Run from the repo root:  python3 scripts/update.py
Dictionary/logic lives in scripts/translate.py (same directory).
"""
import collections
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import translate as mod  # noqa: E402  (scripts/translate.py)

GROUP_MAP = {
    "General": "综合", "Undefined": "未分类", "News": "新闻",
    "Entertainment": "娱乐", "Religious": "宗教", "Music": "音乐",
    "Movies": "电影", "Sports": "体育", "Series": "剧集", "Kids": "少儿",
    "Documentary": "纪录片", "Education": "教育", "Culture": "文化",
    "Comedy": "喜剧", "Legislative": "立法", "Animation": "动画",
    "Lifestyle": "生活", "Classic": "经典", "Outdoor": "户外",
    "Business": "财经", "Shop": "购物", "Travel": "旅游", "Family": "家庭",
    "Cooking": "美食", "Public": "公共", "Auto": "汽车", "Science": "科学",
    "Weather": "天气", "Relax": "休闲", "Interactive": "互动",
}
GROUP_PAT = re.compile(r'group-title="([^"]*)"')
BASE_URL = "https://iptv-org.github.io/iptv"

# key -> (source URL path, output file in playlists/)
SLICES = {
    "news": ("categories/news.m3u", "news-chinese.m3u"),
    "sports": ("categories/sports.m3u", "sports-chinese.m3u"),
    "movies": ("categories/movies.m3u", "movies-chinese.m3u"),
    "zho": ("languages/zho.m3u", "zho-chinese.m3u"),
    "cn": ("countries/cn.m3u", "cn-chinese.m3u"),
    "int": ("countries/int.m3u", "int-chinese.m3u"),
    "animation": ("categories/animation.m3u", "animation-chinese.m3u"),
    "documentary": ("categories/documentary.m3u", "documentary-chinese.m3u"),
    "kids": ("categories/kids.m3u", "kids-chinese.m3u"),
}


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "iptv-chinese-auto/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def translate_group(old):
    return ";".join(GROUP_MAP.get(p, p) for p in old.split(";"))


def process(lines, dst):
    out, stats = [], collections.Counter()
    for _k in ("total", "already_chinese", "known", "generic", "unchanged"):
        stats[_k] = 0
    unmapped_groups = collections.Counter()
    for line in lines:
        if line.startswith("#EXTINF"):
            gm = GROUP_PAT.search(line)
            if gm:
                new_g = translate_group(gm.group(1))
                for p in gm.group(1).split(";"):
                    if p not in GROUP_MAP:
                        unmapped_groups[p] += 1
                if new_g != gm.group(1):
                    line = line[:gm.start(1)] + new_g + line[gm.end(1):]
            head, name = line.rsplit(",", 1)
            base, suffix = mod.split_name(name)
            stats["total"] += 1
            new_base = None
            if any("\u4e00" <= c <= "\u9fff" for c in base):
                stats["already_chinese"] += 1
            known, extra = mod.known_lookup(base)
            if known is not None:
                new_base = known + extra
                stats["known"] += 1
            else:
                t = mod.translate_tokens(base)
                if t != base:
                    new_base = t
                    stats["generic"] += 1
                else:
                    stats["unchanged"] += 1
            if new_base is not None:
                new_name = f"{new_base} {suffix} ({base})" if suffix else f"{new_base} ({base})"
                new_name = re.sub(r"\s+", " ", new_name).strip()
                out.append(f"{head},{new_name}")
            else:
                out.append(line)
        else:
            out.append(line)
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    # verification: line count, URL lines identical, no empty display names
    new = open(dst, encoding="utf-8").read().splitlines()
    stats["lines_orig"] = len(lines)
    stats["lines_new"] = len(new)
    stats["url_mismatch_lines"] = sum(
        1 for a, b in zip(lines, new)
        if not a.startswith("#") and a != b)
    stats["empty_display"] = sum(
        1 for l in new if l.startswith("#EXTINF")
        and l.rsplit(",", 1)[1].strip() == "")
    stats["group_latin_remaining"] = sum(
        1 for l in new if l.startswith("#EXTINF")
        and re.search(r'group-title="[^"]*[A-Za-z]', l))
    stats["changed"] = stats["known"] + stats["generic"]
    stats["translated_pct"] = round(
        100 * stats["changed"] / stats["total"], 2) if stats["total"] else 0
    stats["unmapped_groups"] = dict(unmapped_groups)
    return dict(stats)


def main():
    out_dir = os.path.join(ROOT, "playlists")
    os.makedirs(out_dir, exist_ok=True)
    all_reports = {}
    for key, (rel_url, dst_name) in SLICES.items():
        url = f"{BASE_URL}/{rel_url}"
        print(f"Downloading {key}: {url}", flush=True)
        text = download(url)
        lines = text.splitlines()
        dst = os.path.join(out_dir, dst_name)
        rep = process(lines, dst)
        all_reports[key] = rep
        print(f"{key}: total={rep['total']} translated={rep['translated_pct']}% "
              f"lines={rep['lines_orig']}->{rep['lines_new']} "
              f"url_bad={rep['url_mismatch_lines']} empty={rep['empty_display']} "
              f"group_latin={rep['group_latin_remaining']} "
              f"unmapped_groups={rep['unmapped_groups']}", flush=True)
        assert rep["lines_orig"] == rep["lines_new"], f"{key}: line count changed!"
        assert rep["url_mismatch_lines"] == 0, f"{key}: URLs changed!"
        assert rep["empty_display"] == 0, f"{key}: empty display names!"
    json.dump(all_reports, open(os.path.join(ROOT, "update-report.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=2)
    print("TOTAL channels:", sum(r["total"] for r in all_reports.values()))


if __name__ == "__main__":
    main()
