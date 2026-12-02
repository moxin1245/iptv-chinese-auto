# -*- coding: utf-8 -*-
"""Translate lilei6900s/iptv display names to Chinese.
Rules:
- Only the display name after the last comma of #EXTINF lines changes.
- group-title / tvg-id / tvg-name / tvg-logo / URLs / #EXTM3U header untouched
  (all 11 group-titles are already Chinese).
- Already-Chinese names: kept exactly as-is.
- Translated names:  ChineseName + suffix + " (original full name)"
- Fallback names (no accepted Chinese name for the brand):
  "<group/country>·<original full name>" (suffix stays inside original).
- Untranslatable codes with no safe prefix: original kept as-is.
"""
import json, re, collections

SRC = 'iptv-original.m3u'
DST = 'iptv-chinese.m3u'

TRANSLATED = {
    # 央视
    'CCTV-1': '中央电视台综合频道', 'CCTV-2': '中央电视台财经频道',
    'CCTV-3': '中央电视台综艺频道', 'CCTV-4': '中央电视台中文国际频道',
    'CCTV-5': '中央电视台体育频道', 'CCTV-5+': '中央电视台体育赛事频道',
    'CCTV-6': '中央电视台电影频道', 'CCTV-7': '中央电视台国防军事频道',
    'CCTV-8': '中央电视台电视剧频道', 'CCTV-9': '中央电视台纪录频道',
    'CCTV-10': '中央电视台科教频道', 'CCTV-11': '中央电视台戏曲频道',
    'CCTV-12': '中央电视台社会与法频道', 'CCTV-13': '中央电视台新闻频道',
    'CCTV-14': '中央电视台少儿频道', 'CCTV-15': '中央电视台音乐频道',
    'CCTV-16': '中央电视台奥林匹克频道', 'CCTV-17': '中央电视台农业农村频道',
    'CETV-1': '中国教育电视台一套', 'CETV-2': '中国教育电视台二套',
    'CETV-3': '中国教育电视台三套',
    # 卫视
    'Zhejiang TV International': '浙江卫视国际频道',
    # 港澳台
    'RTHK32': '香港电台电视32', 'RTHK TV 33': '香港电台电视33',
    'RTHK TV 34': '香港电台电视34', 'RTHK TV 35': '香港电台电视35',
    'TVB News': 'TVB无线新闻台', 'HOY TV': '香港HOY电视台',
    'NOW NEWS': 'NOW新闻台', 'NTD TV Asia-Pacific': '新唐人电视台亚太频道',
    'EBC Financial News': '东森财经新闻台', 'Good TV (Taiwan)': '好消息电视台（台湾）',
    'Angel TV Chinese': '天使电视台中文频道', 'CNA': '亚洲新闻台',
    'Supreme Master TV': '无上师电视台', 'Asian Drama': '亚洲剧集台',
    'TTV (Taiwan)': '台视',
    # 泰国
    'AXN Asia Thailand': 'AXN亚洲频道·泰国', 'Cool Channel': '酷频道',
    'NAT TV': 'NAT电视台', 'News1': '新闻1台', 'R Channel': 'R频道',
    'Rama Channel': '拉玛频道', 'SBB TV': 'SBB电视台', 'SBT TV': 'SBT电视台',
    'STOU Channel': '泰国开放大学频道', 'Suwannabhumi Channel': '素万那普频道',
    'T Sports 7': 'T体育7台', 'Top News': '头条新闻台',
    'Workpoint TV': 'Workpoint电视台',
    # 越南
    'Lao SV TV': '老挝SV电视台', 'Lao-Thai TV': '老挝-泰国电视台',
    'ON Cine': 'ON电影台', 'ON E Channel': 'ON E频道',
    'TVB Vietnam': 'TVB越南台', 'Vietnam Today': '越南今日台',
    # 老挝
    'Hmong Star TV': '苗族之星电视台', 'ISTV (Laos)': '老挝ISTV电视台',
    'Lao Net TV': '老挝网络电视台',
    # 菲律宾
    'INTRAVEL': 'INTRAVEL旅游台', 'SMNI': 'SMNI电视台',
    # 日韩
    'Cartoon Network (Japan) HD': '卡通频道（日本）高清',
    'CGNTV Japan': 'CGN电视台·日本', 'Disney Channel (Japan)': '迪士尼频道（日本）',
    'Fuji TV': '富士电视台', 'MTV (Japan)': 'MTV音乐电视（日本）',
    'Sakuranbo TV': '樱桃电视台', 'TV Asahi': '朝日电视台',
    'TV-U Yamagata': '山形电视台', 'YTS Yamagata TV': '山形电视台',
    'Channel A': '韩国Channel A频道', 'Good TV (South Korea)': '好消息电视台（韩国）',
    'MBC Net': 'MBC电视网', 'RTV (South Korea)': '韩国RTV电视台',
    # 地方台
    'Harbin Movie Channel': '哈尔滨电影频道',
    'QTV-1': '青岛电视台1', 'QTV-2': '青岛电视台2', 'QTV-3': '青岛电视台3',
    'QTV-4': '青岛电视台4', 'QTV-5': '青岛电视台5', 'QTV-6': '青岛电视台6',
    'Anshun Comprehensive News Channel': '安顺综合新闻频道',
    'Chifeng Comprehensive News Chanel': '赤峰综合新闻频道',
    'Guangzhou TV': '广州电视台',
    'Harbin Comprehensive News Channel': '哈尔滨综合新闻频道',
    'Siping TV': '四平电视台', 'Tonghua TV': '通化电视台',
    # 其他
    'ABC News Live': 'ABC新闻直播', 'ABN China': 'ABN中国频道',
    'ASTRO AOD': 'Astro点播台', 'Bloomberg Asia': '彭博亚洲台',
    'CBC News': 'CBC新闻台', 'CGNTV Chinese': 'CGN电视台中文频道',
    'CH5': '新加坡5频道', 'CH8': '新加坡8频道',
    'Newsmax': 'Newsmax新闻台', 'Pet Club TV': '宠物俱乐部电视台',
    'TV BRICS Chinese': '金砖电视台中文频道', 'Trace Sports': 'Trace体育台',
    'Wild Earth': '野生地球频道', 'WionNews': 'WION新闻台',
    'QVC (Japan)': 'QVC电视购物（日本）', 'Shop Channel': '电视购物频道（日本）',
    'CJ OnStyle': 'CJ OnStyle电视购物', 'CJ OnStyle+': 'CJ OnStyle+电视购物',
    'Gongyoung Home Shopping': '公营家庭购物台',
    'GS My Shop': 'GS My Shop电视购物', 'GS Shop': 'GS电视购物',
    'Home & Shopping': '家庭购物台',
    'Hyundai Home Shopping': '现代电视购物',
    'Hyundai Home Shopping + Shop': '现代电视购物+',
    'K Shopping': 'K电视购物', 'Lotte Home Shopping': '乐天电视购物',
    'Lotte OneTV': '乐天OneTV', 'NS Home Shopping': 'NS电视购物',
    'NS Shop+': 'NS Shop+电视购物', 'Shinsegae TV Shopping': '新世界电视购物',
    'Shopping NT': 'Shopping NT电视购物', 'W Shopping': 'W电视购物',
}

# Fallback: country/group prefix + original (no invented brand translation)
FALLBACK = {
    # 港澳台
    'BSTV (Hong Kong)': '香港', 'ViuTV': '香港',
    'Beautiful Life TV': '港澳台', 'Dali TV': '港澳台', 'Good': '港澳台',
    'Good 2': '港澳台', 'Golden Jade': '港澳台', 'SJTV': '港澳台',
    'WXTV': '港澳台',
    # 泰国
    '13 Siam Thai': '泰国', 'Baan Baan TV 73': '泰国', 'Boom': '泰国',
    'Boonniyom TV': '泰国', 'BTL TV (Netherlands)': '荷兰',
    'Charoen Cable 37 TV': '泰国', 'Dopa Channel': '泰国',
    'Lanthung TV': '泰国', 'Thai Chaiyo': '泰国', 'Umm TV': '泰国',
    'Vipa TV': '泰国', 'White Channel': '泰国', 'Zabb Channel': '泰国',
    # 越南
    'ON BiBi': '越南', 'Tea TV': '越南', 'Uniquely Thai': '越南',
    # 老挝
    'Brian TV': '老挝', 'Look Thoong TV': '老挝', 'LS TV': '老挝',
    'Ning TV': '老挝', 'Oh Muang Lao TV': '老挝', 'Vati Lao': '老挝',
    # 菲律宾
    'Abante TV': '菲律宾', 'CCTN 47': '菲律宾', 'CLTV 36': '菲律宾',
    # 日韩
    'GSTV': '日本', 'ABN': '韩国', 'FGTV (South Korea)': '韩国',
    'GCN': '韩国', 'KCTV': '韩国', 'NBS': '韩国', 'NHTV': '韩国',
    'OUN': '韩国', 'RUTC TV': '韩国',
}
# Korean HLxx-DTV call signs: no meaningful Chinese name, keep code with 韩国 prefix
HL_RE = re.compile(r'^HL[A-Z]{2}-DTV$')

SUFFIX_RES = re.compile(r' \((\d{3,4}[pi])\)$')
SUFFIX_BRK = re.compile(r' \[(Not 24/7|Geo-blocked)\]$')

def split_suffix(name):
    suffix = ''
    core = name
    while True:
        m = SUFFIX_BRK.search(core) or SUFFIX_RES.search(core)
        if not m:
            break
        suffix = m.group(0) + suffix
        core = core[:m.start()]
    return core, suffix

def has_zh(s):
    return any('\u4e00' <= c <= '\u9fff' for c in s)

def translate(name):
    """return (new_name, kind) kind in already/translated/fallback/retained"""
    if has_zh(name):
        return name, 'already'
    core, suffix = split_suffix(name)
    if core in TRANSLATED:
        return f"{TRANSLATED[core]}{suffix} ({name})", 'translated'
    if core in FALLBACK:
        return f"{FALLBACK[core]}·{name}", 'fallback'
    if HL_RE.match(core):
        return f"韩国·{name}", 'fallback'
    return name, 'retained'

lines = open(SRC, encoding='utf-8').read().splitlines()
out = []
stats = collections.Counter()
samples = []
group_counts = collections.Counter()
group_before_after = {}
for l in lines:
    if l.startswith('#EXTINF'):
        m = re.search(r'group-title="([^"]*)"', l)
        grp = m.group(1) if m else ''
        group_counts[grp] += 1
        group_before_after.setdefault(grp, grp)  # groups already Chinese
        head, name = l.rsplit(',', 1)
        name = name.strip()
        new, kind = translate(name)
        stats[kind] += 1
        stats['total'] += 1
        if kind in ('translated', 'fallback') and len(samples) < 200:
            samples.append({'original': name, 'new': new, 'kind': kind,
                            'group': grp})
        out.append(f"{head},{new}")
    else:
        out.append(l)

open(DST, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')

# ---- validation ----
orig = open(SRC, encoding='utf-8').read().splitlines()
new = open(DST, encoding='utf-8').read().splitlines()
assert len(orig) == len(new), (len(orig), len(new))
extinf_o = [l for l in orig if l.startswith('#EXTINF')]
extinf_n = [l for l in new if l.startswith('#EXTINF')]
assert len(extinf_o) == len(extinf_n)
diff_non_extinf = sum(1 for a, b in zip(orig, new)
                      if not a.startswith('#EXTINF') and a != b)
# attributes unchanged check: mask display name, compare rest
attr_diff = 0
url_diff = 0
for a, b in zip(orig, new):
    if a.startswith('#EXTINF'):
        if a.rsplit(',', 1)[0] != b.rsplit(',', 1)[0]:
            attr_diff += 1
        if not b.rsplit(',', 1)[-1].strip():
            raise AssertionError('empty display name: ' + b)
    elif a != b:
        url_diff += 1
# display names containing Chinese in output
out_names = [l.rsplit(',', 1)[-1].strip() for l in new if l.startswith('#EXTINF')]
zh_names = sum(1 for n in out_names if has_zh(n))

report = {
    'total': stats['total'],
    'already_chinese': stats['already'],
    'translated': stats['translated'],
    'fallback_country_prefix': stats['fallback'],
    'retained_english': stats['retained'],
    'display_names_with_chinese': zh_names,
    'groups': {g: {'count': c, 'before': g, 'after': g}
               for g, c in sorted(group_counts.items(), key=lambda x: -x[1])},
    'validation': {
        'lines_equal': len(orig) == len(new),
        'extinf_count': len(extinf_n),
        'non_extinf_diff_lines': diff_non_extinf,
        'extinf_attribute_diff_lines': attr_diff,
        'url_diff_lines': url_diff,
    },
    'samples_translated': [s for s in samples if s['kind'] == 'translated'][:20],
    'samples_fallback': [s for s in samples if s['kind'] == 'fallback'][:10],
    'retained_list': [l.rsplit(',', 1)[-1].strip() for l in new
                      if l.startswith('#EXTINF') and not has_zh(l.rsplit(',', 1)[-1].strip())],
}
json.dump(report, open('translate-report.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print(json.dumps({k: v for k, v in report.items()
                  if k not in ('samples_translated', 'samples_fallback')},
                 ensure_ascii=False, indent=2))
print('\n--- 20 translated samples ---')
for s in report['samples_translated']:
    print(f"{s['original']}  ->  {s['new']}")
print('\n--- fallback samples ---')
for s in report['samples_fallback']:
    print(f"{s['original']}  ->  {s['new']}")
print('\nretained:', report['retained_list'])
