# -*- coding: utf-8 -*-
"""Translate iptv-org index.m3u display names to Chinese.

Format: <Chinese name> <res suffix> (<original base name>)
  e.g. #EXTINF:-1 ...,美国有线电视新闻网 (720p) (CNN)
Only the display name after the last comma of #EXTINF lines is changed.
URLs, tvg-id, tvg-logo, group-title, #EXTVLCOPT lines untouched.
Untranslatable names are kept in English as-is.
"""
import re, json, collections, unicodedata

SRC = '/home/hatch/workspace/iptv/index.m3u'
DST = '/home/hatch/workspace/iptv/iptv-chinese.m3u'
REPORT = '/home/hatch/workspace/iptv/translate-report.json'

# ---------------- known channels: normalized-key -> Chinese name ----------------
def norm(s):
    s = s.lower()
    s = re.sub(r'[\s\-_.·]+', '', s)
    return s

KNOWN_RAW = {
    # --- global news ---
    'CNN': '美国有线电视新闻网', 'CNN International': '美国有线电视新闻网国际频道',
    'CNN en Español': '美国有线电视新闻网西班牙语频道', 'CNN Türk': '美国有线电视新闻网土耳其频道',
    'CNN Brasil': '美国有线电视新闻网巴西频道', 'CNN Chile': '美国有线电视新闻网智利频道',
    'CNN Indonesia': '美国有线电视新闻网印尼频道', 'CNN Philippines': '美国有线电视新闻网菲律宾频道',
    'CNN Portugal': '美国有线电视新闻网葡萄牙频道', 'CNN Prima News': '美国有线电视新闻网捷克频道',
    'CNN News18': 'CNN-News18', 'CNN-News18': 'CNN-News18',
    'BBC News': 'BBC 新闻频道', 'BBC World News': 'BBC 世界新闻频道',
    'BBC One': 'BBC 第一台', 'BBC Two': 'BBC 第二台', 'BBC Three': 'BBC 第三台',
    'BBC Four': 'BBC 第四台', 'BBC Alba': 'BBC 阿尔巴频道', 'BBC Arabic': 'BBC 阿拉伯语频道',
    'BBC Persian': 'BBC 波斯语频道', 'BBC Earth': 'BBC 地球频道', 'BBC Lifestyle': 'BBC 生活频道',
    'BBC Brit': 'BBC 英伦频道', 'BBC First': 'BBC 首播频道', 'BBC America': 'BBC 美国频道',
    'BBC Parliament': 'BBC 议会频道', 'BBC Scotland': 'BBC 苏格兰频道', 'BBC Wales': 'BBC 威尔士频道',
    'BBC World Service': 'BBC 世界服务电台', 'BBC Radio 1': 'BBC 第一电台',
    'Al Jazeera': '半岛电视台', 'Al Jazeera 2': '半岛电视台第二频道',
    'Al Jazeera English': '半岛电视台英语频道',
    'Al Jazeera Arabic': '半岛电视台阿拉伯语频道', 'Al Jazeera Balkans': '半岛电视台巴尔干频道',
    'Al Jazeera Mubasher': '半岛电视台直播频道', 'Al Jazeera Documentary': '半岛电视台纪录频道',
    'Sky News': '天空新闻台', 'Sky Sports': '天空体育台', 'Sky One': '天空第一台',
    'Sky Cinema': '天空影院', 'Sky Atlantic': '天空大西洋频道', 'Sky Arts': '天空艺术台',
    'Sky Crime': '天空罪案频道', 'Sky Comedy': '天空喜剧台', 'Sky Documentaries': '天空纪录片频道',
    'Sky Nature': '天空自然频道', 'Sky Showcase': '天空精选频道', 'Sky Witness': '天空见证频道',
    'Sky Max': '天空 Max 频道', 'Sky Sports News': '天空体育新闻台',
    'Sky Sports Main Event': '天空体育主赛频道', 'Sky Sports Premier League': '天空体育英超频道',
    'Sky Sports Football': '天空体育足球频道', 'Sky Sports F1': '天空体育 F1 频道',
    'Sky Sports Cricket': '天空体育板球频道', 'Sky Sports Golf': '天空体育高尔夫频道',
    'Sky Sports Tennis': '天空体育网球频道', 'Sky Sports Action': '天空体育动作频道',
    'Sky Sports Arena': '天空体育竞技场频道', 'Sky Sports Mix': '天空体育综合频道',
    'Sky Sports Racing': '天空体育赛马频道', 'Sky News Arabia': '天空新闻阿拉伯语频道',
    'Fox News': '福克斯新闻', 'Fox News Channel': '福克斯新闻频道', 'Fox Sports': '福克斯体育', 'Fox Business': '福克斯商业频道',
    'Fox Weather': '福克斯天气频道', 'Fox Nation': '福克斯国家频道',
    'MSNBC': 'MSNBC', 'CNBC': 'CNBC 财经频道', 'CNBC World': 'CNBC 世界频道',
    'CNBC Asia': 'CNBC 亚洲频道', 'CNBC Europe': 'CNBC 欧洲频道', 'CNBC Indonesia': 'CNBC 印尼频道',
    'Bloomberg TV': '彭博电视', 'Bloomberg Television': '彭博电视',
    'Euronews': '欧洲新闻台', 'France 24': '法国 24 新闻台', 'France 24 English': '法国 24 英语频道',
    'DW': '德国之声', 'DW English': '德国之声英语频道',
    'RT': '今日俄罗斯', 'RT News': '今日俄罗斯新闻台', 'RT America': '今日俄罗斯美国频道',
    'RT Documentary': '今日俄罗斯纪录频道', 'RT Arabic': '今日俄罗斯阿拉伯语频道',
    'RT en Español': '今日俄罗斯西班牙语频道', 'RT France': '今日俄罗斯法国频道',
    'RT DE': '今日俄罗斯德国频道', 'RT UK': '今日俄罗斯英国频道',
    # --- China ---
    'CCTV-1': '中央电视台综合频道', 'CCTV-2': '中央电视台财经频道', 'CCTV-3': '中央电视台综艺频道',
    'CCTV-4': '中央电视台中文国际频道', 'CCTV-5': '中央电视台体育频道',
    'CCTV-5+': '中央电视台体育赛事频道', 'CCTV-6': '中央电视台电影频道',
    'CCTV-7': '中央电视台国防军事频道', 'CCTV-8': '中央电视台电视剧频道',
    'CCTV-9': '中央电视台纪录频道', 'CCTV-10': '中央电视台科教频道',
    'CCTV-11': '中央电视台戏曲频道', 'CCTV-12': '中央电视台社会与法频道',
    'CCTV-13': '中央电视台新闻频道', 'CCTV-14': '中央电视台少儿频道',
    'CCTV-15': '中央电视台音乐频道', 'CCTV-16': '中央电视台奥林匹克频道',
    'CCTV-17': '中央电视台农业农村频道',
    'CCTV-4 America': '中央电视台中文国际频道美洲版', 'CCTV-4 Europe': '中央电视台中文国际频道欧洲版',
    'CGTN': '中国国际电视台', 'CGTN Documentary': '中国国际电视台纪录频道',
    'CGTN Español': '中国国际电视台西班牙语频道', 'CGTN Français': '中国国际电视台法语频道',
    'CGTN العربية': '中国国际电视台阿拉伯语频道', 'CGTN Русский': '中国国际电视台俄语频道',
    'CCTV News': '中国国际电视台新闻频道',
    # --- factual / entertainment ---
    'Discovery Channel': '探索频道', 'Discovery': '探索频道', 'Discovery Science': '探索科学频道',
    'Discovery Turbo': '探索极速频道', 'Discovery Kids': '探索儿童频道',
    'Discovery Historia': '探索历史频道', 'Discovery Home & Health': '探索家居健康频道',
    'Discovery ID': '探索调查频道', 'Investigation Discovery': '调查探索频道',
    'Animal Planet': '动物星球频道', 'TLC': 'TLC 旅游生活频道', 'HGTV': 'HGTV 家居频道',
    'Food Network': '美食频道', 'Travel Channel': '旅游频道',
    'National Geographic': '国家地理频道', 'Nat Geo': '国家地理频道',
    'Nat Geo Wild': '国家地理野生频道', 'National Geographic Wild': '国家地理野生频道',
    'History': '历史频道', 'History Channel': '历史频道', 'History 2': '历史第二频道',
    'Cartoon Network': '卡通频道', 'Cartoonito': '卡通尼托频道', 'Boomerang': '回旋镖频道',
    'Disney Channel': '迪士尼频道', 'Disney Junior': '迪士尼少儿频道', 'Disney XD': '迪士尼 XD 频道',
    'Nickelodeon': '尼克儿童频道', 'Nick Jr': '尼克少儿频道', 'Nicktoons': '尼克卡通频道',
    'TeenNick': '尼克青少年频道',
    'MTV': 'MTV 音乐电视', 'MTV Hits': 'MTV 热门金曲', 'MTV Live': 'MTV 现场频道',
    'MTV Music': 'MTV 音乐频道', 'MTV 80s': 'MTV 80 年代频道', 'MTV 90s': 'MTV 90 年代频道',
    'MTV 00s': 'MTV 千禧年代频道', 'MTV Club': 'MTV 俱乐部频道', 'MTV Base': 'MTV 基地频道',
    'MTV Classic': 'MTV 经典频道', 'MTV Rocks': 'MTV 摇滚频道', 'MTV Dance': 'MTV 舞蹈频道',
    'VH1': 'VH1 音乐频道', 'CMT': 'CMT 乡村音乐电视', 'BET': 'BET 黑人娱乐电视',
    'Comedy Central': '喜剧中心频道',
    # --- sports ---
    'ESPN': 'ESPN 体育频道', 'ESPN 2': 'ESPN 第二频道', 'ESPN 3': 'ESPN 第三频道',
    'ESPN Deportes': 'ESPN 西班牙语体育频道', 'ESPN Classic': 'ESPN 经典体育频道',
    'ESPNews': 'ESPN 新闻频道', 'ESPNU': 'ESPN 大学体育频道', 'ESPN+': 'ESPN+ 体育频道',
    'Eurosport 1': '欧洲体育 1 台', 'Eurosport 2': '欧洲体育 2 台',
    'beIN Sports': 'beIN 体育频道', 'beIN Sports 1': 'beIN 体育 1 台',
    'beIN Sports 2': 'beIN 体育 2 台', 'beIN Sports 3': 'beIN 体育 3 台',
    'DAZN': 'DAZN 体育频道', 'NFL Network': 'NFL 橄榄球频道', 'NBA TV': 'NBA 电视台',
    'MLB Network': 'MLB 棒球频道', 'Golf Channel': '高尔夫频道', 'Tennis Channel': '网球频道',
    'Fox Sports 1': '福克斯体育 1 台', 'Fox Sports 2': '福克斯体育 2 台',
    'Fox Soccer Plus': '福克斯足球频道',
    # --- movies / premium ---
    'HBO': 'HBO 频道', 'HBO 2': 'HBO 第二频道', 'HBO Signature': 'HBO 招牌频道',
    'HBO Family': 'HBO 家庭频道', 'HBO Comedy': 'HBO 喜剧频道', 'Cinemax': 'Cinemax 影院频道',
    'Showtime': 'Showtime 频道', 'Starz': 'Starz 频道', 'AMC': 'AMC 频道',
    'FX': 'FX 频道', 'FXX': 'FXX 频道',
    'Star Movies': '星空电影频道', 'Star Plus': '星空 Plus 频道', 'Star Gold': '星空金色频道',
    'Star World': '星空世界频道', 'Star Sports': '星空体育频道',
    'Sony': '索尼频道', 'Sony Max': '索尼 Max 频道', 'Sony Pix': '索尼 Pix 频道',
    'Zee TV': 'Zee 电视台', 'Zee Cinema': 'Zee 电影频道',
    'E! Entertainment': 'E! 娱乐频道', 'Bravo': 'Bravo 频道', 'USA Network': 'USA 电视网',
    'TNT': 'TNT 频道', 'TBS': 'TBS 频道', 'TruTV': 'TruTV 频道', 'Oxygen': 'Oxygen 频道',
    'Syfy': 'Syfy 科幻频道', 'Universal TV': '环球电视台', 'AXN': 'AXN 频道',
    'Hallmark Channel': '贺曼频道', 'Lifetime': 'Lifetime 频道', 'A&E': 'A&E 频道',
    'FYI': 'FYI 频道', 'Vice TV': 'Vice 电视台', 'Paramount Network': '派拉蒙电视网',
    'Paramount+': '派拉蒙+',
    # --- Middle East / Arab ---
    'Al Arabiya': '阿拉伯电视台', 'Al Hadath': '阿拉伯事件频道', 'Al Mayadeen': '广场电视台',
    'Al Manar': '灯塔电视台', 'Press TV': '伊朗新闻电视台', 'TRT World': '土耳其广播电视国际频道',
    'TRT 1': '土耳其广播电视 1 台', 'TRT Spor': '土耳其广播电视体育频道',
    'TRT Belgesel': '土耳其广播电视纪录频道', 'TRT Çocuk': '土耳其广播电视儿童频道',
    'TRT Haber': '土耳其广播电视新闻频道', 'TRT Avaz': '土耳其广播电视之声频道',
    'TRT Kurdî': '土耳其广播电视库尔德语频道',
    'MBC 1': '中东广播中心 1 台', 'MBC 2': '中东广播中心 2 台', 'MBC 3': '中东广播中心 3 台',
    'MBC 4': '中东广播中心 4 台', 'MBC Action': '中东广播中心动作频道',
    'MBC Drama': '中东广播中心剧集频道', 'MBC Masr': '中东广播中心埃及频道',
    'MBC Bollywood': '中东广播中心宝莱坞频道', 'MBC Persia': '中东广播中心波斯语频道',
    'MBC Iraq': '中东广播中心伊拉克频道',
    'Abu Dhabi TV': '阿布扎比电视台', 'Dubai TV': '迪拜电视台', 'Dubai One': '迪拜第一频道',
    'Sama Dubai': '迪拜之光频道', 'Al Sharqiya': '东方电视台', 'Saudi TV': '沙特电视台',
    'Al Ekhbariya': '沙特新闻频道', 'Al Saudiya': '沙特阿拉伯电视台',
    'Rotana Khalijiah': '罗塔纳海湾频道', 'Rotana Cinema': '罗塔纳电影频道',
    'Rotana Classic': '罗塔纳经典频道', 'LBC': '黎巴嫩广播公司', 'MTV Lebanon': 'MTV 黎巴嫩频道',
    'Al Jadeed': '新电视台', 'OTV Lebanon': 'OTV 黎巴嫩频道', 'NBN': 'NBN 电视台',
    # --- East Asia ---
    'NHK World': 'NHK 世界频道', 'NHK World Japan': 'NHK 世界日本频道',
    'NHK World Premium': 'NHK 世界优质频道', 'NHK General': 'NHK 综合频道',
    'NHK Educational': 'NHK 教育频道', 'NHK BS1': 'NHK 卫星第一频道',
    'TV Asahi': '朝日电视台', 'TBS Japan': 'TBS 电视台', 'Fuji TV': '富士电视台',
    'Nippon TV': '日本电视台', 'TV Tokyo': '东京电视台',
    'KBS World': 'KBS 世界频道', 'KBS 1TV': 'KBS 第一频道', 'KBS 2TV': 'KBS 第二频道',
    'MBC': 'MBC 电视台', 'SBS': 'SBS 电视台', 'Arirang TV': '阿里郎电视台',
    'tvN': 'tvN 频道', 'JTBC': 'JTBC 频道', 'Channel A': 'Channel A 频道',
    'YTN': 'YTN 新闻频道', 'Yonhap News TV': '韩联社新闻电视台',
    'TVB Jade': '无线电视翡翠台', 'TVB Pearl': '无线电视明珠台', 'TVB News': '无线电视新闻台',
    'Phoenix TV': '凤凰卫视', 'Phoenix Chinese Channel': '凤凰卫视中文台',
    'Phoenix InfoNews': '凤凰卫视资讯台', 'TVBS': 'TVBS', 'TVBS News': 'TVBS 新闻台',
    'ETTV': '东森电视台', 'CTi TV': '中天电视台', 'SET TV': '三立电视台',
    'CTS': '华视', 'PTS': '公视',
    # --- Europe ---
    'Rai 1': '意大利广播电视 1 台', 'Rai 2': '意大利广播电视 2 台', 'Rai 3': '意大利广播电视 3 台',
    'Rai News 24': '意大利广播电视新闻 24 频道', 'Rai Sport': '意大利广播电视体育频道',
    'Rai Storia': '意大利广播电视历史频道', 'Rai Gulp': '意大利广播电视儿童频道',
    'Rai Yoyo': '意大利广播电视幼儿频道', 'Rai Movie': '意大利广播电视电影频道',
    'Rai Premium': '意大利广播电视优质频道', 'Canale 5': '意大利 5 频道',
    'Italia 1': '意大利 1 频道', 'Rete 4': '意大利 4 频道', 'La7': 'La7 电视台',
    'Sky TG24': '天空新闻 24 频道', 'TGCOM24': 'TGCOM24 新闻频道',
    'ZDF': '德国电视二台', 'ZDFneo': '德国电视二台 neo 频道', 'ZDFinfo': '德国电视二台资讯频道',
    'Das Erste': '德国电视一台', 'ARD': '德国公共广播联盟', 'RTL': 'RTL 电视台',
    'RTL II': 'RTL 第二频道', 'Sat.1': 'Sat.1 电视台', 'ProSieben': 'ProSieben 电视台',
    'kabel eins': 'kabel eins 电视台', 'VOX': 'VOX 电视台', 'n-tv': 'n-tv 新闻频道',
    'WELT': 'WELT 新闻频道', '3sat': '3sat 频道', 'Arte': 'Arte 文化频道',
    'KIKA': 'KiKA 儿童频道', 'Super RTL': 'Super RTL 频道', 'Sport1': 'Sport1 体育频道',
    'TF1': '法国电视一台', 'France 2': '法国电视二台', 'France 3': '法国电视三台',
    'France 5': '法国电视五台', 'M6': 'M6 电视台', 'W9': 'W9 电视台',
    'Canal+': 'Canal+ 频道', 'CNews': 'CNews 新闻频道', 'BFM TV': 'BFM 电视台',
    'LCI': 'LCI 新闻频道', 'France Info': '法国资讯频道', 'TV5Monde': 'TV5 世界频道',
    'TV5 Monde': 'TV5 世界频道',
    'La 1': '西班牙电视一台', 'La 2': '西班牙电视二台', 'Antena 3': 'Antena 3 电视台',
    'Telecinco': 'Telecinco 电视台', 'Cuatro': 'Cuatro 电视台', 'laSexta': 'laSexta 电视台',
    'TV3': '加泰罗尼亚电视三台', '24 Horas': '24 小时新闻频道',
    'RTP 1': '葡萄牙广播电视 1 台', 'RTP 2': '葡萄牙广播电视 2 台',
    'RTP Internacional': '葡萄牙广播电视国际频道', 'RTP África': '葡萄牙广播电视非洲频道',
    'SIC': 'SIC 电视台', 'TVI': 'TVI 电视台', 'SIC Notícias': 'SIC 新闻频道',
    'TVI 24': 'TVI 24 新闻频道', 'TVI Internacional': 'TVI 国际频道',
    'NPO 1': '荷兰公共广播 1 台', 'NPO 2': '荷兰公共广播 2 台', 'NPO 3': '荷兰公共广播 3 台',
    'RTL 4': 'RTL 4 频道', 'RTL 5': 'RTL 5 频道', 'RTL 7': 'RTL 7 频道', 'RTL 8': 'RTL 8 频道',
    'SBS6': 'SBS6 频道', 'Veronica': 'Veronica 频道', 'Net5': 'Net5 频道',
    'SVT1': '瑞典电视一台', 'SVT2': '瑞典电视二台', 'TV4': 'TV4 电视台',
    'NRK1': '挪威广播公司一台', 'NRK2': '挪威广播公司二台', 'NRK3': '挪威广播公司三台',
    'TV 2 Norway': '挪威 TV 2 频道', 'TVNorge': '挪威 TVNorge 频道',
    'DR1': '丹麦广播公司一台', 'DR2': '丹麦广播公司二台', 'TV 2 Denmark': '丹麦 TV 2 频道',
    'Yle TV1': '芬兰广播公司一台', 'Yle TV2': '芬兰广播公司二台', 'MTV3': 'MTV3 频道',
    'Nelonen': 'Nelonen 频道', 'RÚV': '冰岛国家广播公司', 'Stöð 2': '冰岛 Stöð 2 频道',
    'ORF 1': '奥地利广播集团一台', 'ORF 2': '奥地利广播集团二台', 'ORF III': '奥地利广播集团三台',
    'ATV': 'ATV 电视台', 'Puls 4': 'Puls 4 频道', 'ServusTV': 'ServusTV 频道',
    'SRF 1': '瑞士德语广播电视一台', 'SRF zwei': '瑞士德语广播电视二台',
    'RSI LA 1': '瑞士意大利语广播电视一台', 'RTS Un': '瑞士法语广播电视一台',
    'RTS Deux': '瑞士法语广播电视二台',
    'VRT 1': '弗拉芒广播电视一台', 'VRT Canvas': '弗拉芒广播电视 Canvas 频道',
    'Ketnet': 'Ketnet 儿童频道', 'VTM': 'VTM 电视台',
    # --- US broadcast ---
    'ABC': 'ABC 电视台', 'ABC News': 'ABC 新闻频道', 'CBS': 'CBS 电视台',
    'CBS News': 'CBS 新闻频道', 'NBC': 'NBC 电视台', 'NBC News': 'NBC 新闻频道',
    'The CW': 'CW 电视网', 'PBS': 'PBS 公共电视台', 'PBS Kids': 'PBS 儿童频道',
    'PBS America': 'PBS 美国频道', 'ABC Family': 'ABC 家庭频道', 'Freeform': 'Freeform 频道',
    'Ion Television': 'Ion 电视台', 'MeTV': 'MeTV 频道', 'Antenna TV': 'Antenna TV 频道',
    # --- Latin America ---
    'Univision': 'Univision 电视台', 'Telemundo': 'Telemundo 电视台', 'UniMás': 'UniMás 电视台',
    'Galavisión': 'Galavisión 电视台', 'Azteca Uno': '阿兹特卡一台', 'Azteca 7': '阿兹特卡 7 台',
    'Las Estrellas': '明星频道', 'Foro TV': '论坛电视台', 'ADN 40': 'ADN 40 频道',
    'Milenio Televisión': '千年电视台', 'Imagen Televisión': '影像电视台',
    'Canal Once': '十一频道', 'Globo': '环球电视台', 'Record TV': '记录电视台',
    'SBT': 'SBT 电视台', 'Band': '班德电视台', 'RedeTV!': 'RedeTV! 电视台',
    'TV Cultura': '文化电视台', 'TV Brasil': '巴西电视台', 'BandNews TV': '班德新闻电视台',
    'GloboNews': '环球新闻频道', 'SporTV': 'SporTV 体育频道',
    'Caracol TV': '蜗牛电视台', 'RCN Televisión': 'RCN 电视台', 'Señal Colombia': '哥伦比亚信号频道',
    'Win Sports': 'Win 体育频道', 'América TV': '美洲电视台', 'El Trece': '十三频道',
    'Telefe': 'Telefe 电视台', 'Canal 26': '26 频道', 'C5N': 'C5N 新闻频道', 'TN': 'TN 新闻频道',
    'TV Pública': '阿根廷公共电视台', 'Encuentro': '相遇频道', 'Pakapaka': 'Pakapaka 儿童频道',
    'Chilevisión': '智利电视台', 'TVN Chile': '智利国家电视台', 'Mega': 'Mega 电视台',
    'Canal 13 Chile': '智利 13 频道', 'La Red': 'La Red 电视台',
    'Latina Televisión': '拉丁电视台', 'América Televisión': '美洲电视台',
    'ATV Perú': 'ATV 秘鲁频道', 'Panamericana Televisión': '泛美电视台', 'TV Perú': '秘鲁电视台',
    'Venevisión': '委内瑞拉电视台', 'Televen': 'Televen 电视台', 'Globovisión': '环球视野频道',
    'Ecuavisa': '厄瓜多尔电视台', 'TC Televisión': 'TC 电视台', 'Teleamazonas': '亚马逊电视台',
    'Unitel': 'Unitel 电视台', 'Red Uno': '红一电视台', 'Bolivisión': '玻利维亚电视台',
    'ATB': 'ATB 电视台', 'SNT Paraguay': 'SNT 巴拉圭电视台', 'Telefuturo': 'Telefuturo 电视台',
    'Teledoce': 'Teledoce 电视台', 'TV Ciudad': '蒙得维的亚城市电视台',
    # --- Africa ---
    'SABC 1': '南非广播公司 1 台', 'SABC 2': '南非广播公司 2 台', 'SABC 3': '南非广播公司 3 台',
    'eTV': 'eTV 电视台', 'eNCA': 'eNCA 新闻频道', 'M-Net': 'M-Net 频道', 'kykNET': 'kykNET 频道',
    'SABC News': '南非广播公司新闻频道', 'SABC Sport': '南非广播公司体育频道',
    'NTA': '尼日利亚电视管理局', 'Channels TV': '频道电视台', 'AIT': 'AIT 电视台',
    'TVC News': 'TVC 新闻频道', 'Arise News': 'Arise 新闻频道', 'Africa Magic': '非洲魔力频道',
    'KTN': '肯尼亚电视网', 'KTN News': '肯尼亚电视网新闻频道', 'Citizen TV': '公民电视台',
    'NTV Kenya': 'NTV 肯尼亚频道', 'KBC': '肯尼亚广播公司',
    'CBC Egypt': 'CBC 埃及频道', 'ON TV': 'ON 电视台', 'DMC': 'DMC 频道',
    'Nile TV': '尼罗河电视台', 'Al Nahar': '白天电视台', 'Al Hayat': '生活电视台',
    '2M': '2M 电视台', 'Al Aoula': '第一频道', 'Arryadia': '体育频道',
    'Medi1 TV': 'Medi1 电视台', 'Tamazight TV': '塔马齐格特电视台',
    # --- South Asia ---
    'Zee News': 'Zee 新闻频道', 'Zee Business': 'Zee 商业频道', 'Zee Marathi': 'Zee 马拉地语频道',
    'Zee Bangla': 'Zee 孟加拉语频道', 'Zee Telugu': 'Zee 泰卢固语频道', 'Zee Tamil': 'Zee 泰米尔语频道',
    'Zee Kannada': 'Zee 卡纳达语频道', 'Zee Punjabi': 'Zee 旁遮普语频道',
    'NDTV 24x7': 'NDTV 24 小时新闻频道', 'NDTV India': 'NDTV 印度频道',
    'NDTV Profit': 'NDTV 财经频道', 'Times Now': '时代现在新闻频道',
    'Republic TV': '共和国电视台', 'Republic Bharat': '共和国印度频道',
    'India Today': '今日印度频道', 'Aaj Tak': '今日印度新闻频道', 'ABP News': 'ABP 新闻频道',
    'News18 India': 'News18 印度频道', 'News18 Bangla': 'News18 孟加拉语频道',
    'DD National': '印度国家电视台', 'DD News': '印度新闻频道', 'DD Sports': '印度体育频道',
    'DD Bharati': '印度文化频道', 'DD India': '印度国际频道',
    'Sony SAB': '索尼 SAB 频道', 'Sony Entertainment Television': '索尼娱乐电视台',
    'Sony Yay': '索尼 Yay 频道', 'Sony BBC Earth': '索尼 BBC 地球频道',
    'Sony Ten 1': '索尼体育 1 台', 'Sony Ten 2': '索尼体育 2 台', 'Sony Ten 3': '索尼体育 3 台',
    'Sony Six': '索尼 Six 体育频道',
    'Star Bharat': '星空印度频道', 'Star Utsav': '星空欢庆频道', 'Star Pravah': '星空马拉地语频道',
    'Star Maa': '星空泰卢固语频道', 'Star Vijay': '星空泰米尔语频道', 'Star Jalsha': '星空孟加拉语频道',
    'Star Suvarna': '星空卡纳达语频道', 'Asianet': '亚洲网频道', 'Asianet Plus': '亚洲网 Plus 频道',
    'Asianet Movies': '亚洲网电影频道', 'Surya TV': '苏里亚电视台', 'Gemini TV': '双子星电视台',
    'Sun TV': '太阳电视台', 'Sun Music': '太阳音乐频道', 'KTV': 'KTV 电影频道',
    'Vijay TV': '维杰电视台', 'Colors Tamil': 'Colors 泰米尔语频道',
    'Colors Kannada': 'Colors 卡纳达语频道', 'Colors Marathi': 'Colors 马拉地语频道',
    'Colors Bangla': 'Colors 孟加拉语频道', 'Colors Gujarati': 'Colors 古吉拉特语频道',
    'Colors Odia': 'Colors 奥里亚语频道', 'Colors Infinity': 'Colors 无限频道',
    '&TV': '&TV 频道', '&Pictures': '&Pictures 电影频道', '&Flix': '&Flix 频道',
    'Geo TV': 'Geo 电视台', 'Geo News': 'Geo 新闻频道', 'Geo Entertainment': 'Geo 娱乐频道',
    'ARY Digital': 'ARY 数码频道', 'ARY News': 'ARY 新闻频道', 'Hum TV': 'Hum 电视台',
    'PTV Home': '巴基斯坦电视台', 'PTV News': '巴基斯坦新闻频道', 'PTV Sports': '巴基斯坦体育频道',
    'Dunya News': '世界新闻频道', 'Samaa TV': 'Samaa 电视台', 'Express News': '快讯新闻频道',
    'Dawn News': '黎明新闻频道', 'Bol News': 'Bol 新闻频道', '92 News': '92 新闻频道',
    # --- SE Asia ---
    'TV3 Malaysia': '马来西亚三台', 'TV9': '马来西亚九台', 'Astro Awani': 'Astro 新闻频道',
    'Astro Ria': 'Astro Ria 频道', 'Astro Prima': 'Astro Prima 频道',
    'TV1 Malaysia': '马来西亚一台', 'TV2 Malaysia': '马来西亚二台',
    'TV AlHijrah': 'AlHijrah 电视台', 'Bernama TV': '马新社电视台', '8TV': '八度空间',
    'SCTV': 'SCTV 电视台', 'RCTI': 'RCTI 电视台', 'MNCTV': 'MNCTV 电视台',
    'Indosiar': 'Indosiar 电视台', 'Trans TV': 'Trans 电视台', 'Trans7': 'Trans7 电视台',
    'ANTV': 'ANTV 电视台', 'tvOne': 'tvOne 电视台', 'Metro TV': 'Metro 电视台',
    'Kompas TV': '罗盘电视台', 'TVRI': '印尼共和国电视台', 'iNews': 'iNews 新闻频道',
    'Channel 3 Thailand': '泰国三台', 'Channel 7 Thailand': '泰国七台',
    'Channel 5 Thailand': '泰国五台', 'Thai PBS': '泰国公共电视台',
    'Workpoint TV': 'Workpoint 电视台', 'GMM 25': 'GMM 25 频道', 'One31': 'One31 频道',
    'Amarin TV': 'Amarin 电视台', 'MONO29': 'MONO29 频道', 'True4U': 'True4U 频道',
    'PPTV': 'PPTV 电视台', 'Nation TV': '民族电视台',
    'ABS-CBN': 'ABS-CBN 电视台', 'GMA': 'GMA 电视台', 'GMA News TV': 'GMA 新闻电视台',
    'TV5 Philippines': '菲律宾五台', 'PTV Philippines': '菲律宾人民电视台',
    'CNN Philippines': '美国有线电视新闻网菲律宾频道', 'ANC': 'ANC 新闻频道',
    'Kapamilya Channel': '卡帕米利亚频道', 'A2Z': 'A2Z 频道', 'Net 25': 'Net 25 频道',
    'UNTV': 'UNTV 电视台',
    'VTV1': '越南电视一台', 'VTV2': '越南电视二台', 'VTV3': '越南电视三台',
    'VTV4': '越南电视四台', 'VTV5': '越南电视五台', 'VTV6': '越南电视六台',
    'VTV7': '越南电视七台', 'VTV8': '越南电视八台', 'VTV9': '越南电视九台',
    'HTV7': '胡志明市电视七台', 'HTV9': '胡志明市电视九台',
    'CNA': '亚洲新闻台', 'Channel NewsAsia': '亚洲新闻台', 'Suria': 'Suria 频道',
    'Vasantham': '春天频道', 'Okto': 'Okto 频道',
    # --- Eastern Europe / CIS ---
    'ERT1': '希腊广播电视一台', 'ERT2': '希腊广播电视二台', 'ERT3': '希腊广播电视三台',
    'ERT News': '希腊广播电视新闻频道', 'ANT1': 'ANT1 电视台',
    'Mega Channel Greece': 'Mega 频道', 'Alpha TV': 'Alpha 电视台', 'Skai TV': 'Skai 电视台',
    'TVR 1': '罗马尼亚电视一台', 'TVR 2': '罗马尼亚电视二台', 'TVR 3': '罗马尼亚电视三台',
    'TVR International': '罗马尼亚电视国际频道', 'Antena 1': 'Antena 1 电视台',
    'Pro TV': 'Pro 电视台', 'Kanal D Romania': 'Kanal D 罗马尼亚频道',
    'Prima TV': 'Prima 电视台', 'Digi 24': 'Digi 24 新闻频道', 'Digi Sport': 'Digi 体育频道',
    'Realitatea TV': '现实电视台', 'România TV': '罗马尼亚电视台', 'B1 TV': 'B1 电视台',
    'BNT 1': '保加利亚国家电视一台', 'BNT 2': '保加利亚国家电视二台',
    'BNT 3': '保加利亚国家电视三台', 'bTV': 'bTV 电视台', 'Nova TV Bulgaria': 'Nova 保加利亚频道',
    'HRT 1': '克罗地亚广播电视一台', 'HRT 2': '克罗地亚广播电视二台',
    'HRT 3': '克罗地亚广播电视三台', 'Nova TV Croatia': 'Nova 克罗地亚频道',
    'RTL Croatia': 'RTL 克罗地亚频道', 'Doma TV': 'Doma 电视台',
    'RTS 1': '塞尔维亚广播电视一台', 'RTS 2': '塞尔维亚广播电视二台',
    'Prva TV': 'Prva 电视台', 'Pink TV': 'Pink 电视台', 'B92': 'B92 电视台',
    'Happy TV': 'Happy 电视台', 'N1 Serbia': 'N1 塞尔维亚频道',
    'TV Slovenija 1': '斯洛文尼亚电视一台', 'TV Slovenija 2': '斯洛文尼亚电视二台',
    'POP TV': 'POP 电视台', 'Kanal A': 'Kanal A 电视台', 'Planet TV': 'Planet 电视台',
    'STV1': '斯洛伐克电视一台', 'STV2': '斯洛伐克电视二台', 'Markíza': 'Markíza 电视台',
    'JOJ': 'JOJ 电视台', 'TA3': 'TA3 新闻频道', 'Jednotka': '第一频道',
    'Dvojka': '第二频道', 'Trojka': '第三频道', 'Doma': 'Doma 电视台', 'Dajto': 'Dajto 频道',
    'TVP1': '波兰电视一台', 'TVP2': '波兰电视二台', 'TVP3': '波兰电视三台',
    'TVP Info': '波兰电视资讯频道', 'TVP Sport': '波兰电视体育频道',
    'TVP Kultura': '波兰电视文化频道', 'TVP Historia': '波兰电视历史频道',
    'TVP Seriale': '波兰电视剧集频道', 'TVP ABC': '波兰电视儿童频道',
    'TVP Polonia': '波兰电视波兰频道', 'TVP World': '波兰电视世界频道',
    'Polsat': 'Polsat 电视台', 'TVN Poland': 'TVN 波兰频道', 'TVN24': 'TVN24 新闻频道',
    'TVN7': 'TVN7 频道', 'TV Puls': 'TV Puls 频道', 'TV Puls 2': 'TV Puls 第二频道',
    'ČT1': '捷克电视一台', 'ČT2': '捷克电视二台', 'ČT24': '捷克电视 24 新闻频道',
    'ČT sport': '捷克电视体育频道', 'ČT art': '捷克电视艺术频道',
    'Nova Czech': 'Nova 捷克频道', 'Prima Czech': 'Prima 捷克频道',
    'Prima Cool': 'Prima Cool 频道', 'Prima Love': 'Prima Love 频道',
    'Prima Zoom': 'Prima Zoom 频道', 'Prima Max': 'Prima Max 频道',
    'Barrandov TV': '巴兰多夫电视台', 'TV Barrandov': '巴兰多夫电视台',
    'M1': '匈牙利电视一台', 'M2': '匈牙利电视二台', 'M4 Sport': '匈牙利体育频道',
    'M5': '匈牙利电视五台', 'Duna': '多瑙电视台', 'Duna World': '多瑙世界频道',
    'RTL Hungary': 'RTL 匈牙利频道', 'TV2 Hungary': 'TV2 匈牙利频道',
    'Cool TV': 'Cool 电视台', 'Hír TV': '新闻电视台',
    'Channel One Russia': '俄罗斯第一频道', 'Channel 1 Russia': '俄罗斯第一频道',
    'Russia-1': '俄罗斯 1 台', 'Russia 24': '俄罗斯 24 新闻频道', 'Russia K': '俄罗斯文化频道',
    'NTV Russia': 'NTV 俄罗斯频道', 'TNT Russia': 'TNT 俄罗斯频道', 'STS': 'STS 电视台',
    'Pyatnitsa!': '星期五频道', 'Domashny': '家庭频道', 'REN TV': 'REN 电视台',
    'Zvezda': '红星电视台', 'MIR': '和平电视台', 'Spas': '救世主电视台',
    'Karusel': '旋转木马频道', 'Match TV': '比赛电视台', 'Match Premier': '比赛英超频道',
    'Muz-TV': 'Muz 音乐电视', 'RU.TV': 'RU 电视台', 'TV Rain': '雨电视台',
    'Dozhd': '雨电视台', 'RTVi': 'RTVi 电视台', 'RBC TV': 'RBC 电视台',
    '1+1': '1+1 电视台', '1+1 International': '1+1 国际频道', '1+1 Ukraine': '1+1 乌克兰频道',
    '1+1 Marafon': '1+1 马拉松频道', '1+1 Ukraina': '1+1 乌克兰频道',
    'FilmBox': 'FilmBox 电影频道', 'FilmBox Arthouse': 'FilmBox 艺术电影频道',
    'FilmBox Action': 'FilmBox 动作电影频道', 'FilmBox Family': 'FilmBox 家庭电影频道',
    'FilmBox Premium': 'FilmBox 优质电影频道',
    'STB': 'STB 电视台', 'ICTV': 'ICTV 电视台', 'Novyi Kanal': '新频道',
    'Inter': 'Inter 电视台', '24 Kanal': '24 新闻频道', '5 Kanal': '5 频道',
    'Espreso TV': 'Espreso 电视台', 'Hromadske': '公共电视台', 'Suspilne': '公共电视台',
    'Rada TV': '拉达电视台', '2+2': '2+2 电视台', 'TET': 'TET 电视台',
    'M1 Ukraine': 'M1 乌克兰频道', 'M2 Ukraine': 'M2 乌克兰频道', 'PlusPlus': 'PlusPlus 频道',
    'LRT Televizija': '立陶宛广播电视台', 'LRT Plius': '立陶宛广播电视 Plus 频道',
    'LRT Lituanica': '立陶宛广播电视海外频道', 'TV3 Lithuania': 'TV3 立陶宛频道',
    'LNK': 'LNK 电视台',
    'LTV1': '拉脱维亚电视一台', 'LTV7': '拉脱维亚电视七台', 'TV3 Latvia': 'TV3 拉脱维亚频道',
    'ETV': '爱沙尼亚电视台', 'ETV2': '爱沙尼亚电视二台', 'ETV+': '爱沙尼亚电视 Plus 频道',
    'Kanal 2': 'Kanal 2 电视台', 'TV3 Estonia': 'TV3 爱沙尼亚频道',
    # --- misc well-known ---
    'Al Iraqiya': '伊拉克电视台', 'Al Iraqia Sport': '伊拉克体育频道',
    'Roya TV': 'Roya 电视台', 'Fujairah TV': '富查伊拉电视台',
    'Pluto TV': 'Pluto TV', 'Tubi': 'Tubi', 'Roku Channel': 'Roku 频道',
    'NASA TV': 'NASA 电视台', 'NASA TV Public': 'NASA 公共频道', 'NASA TV Media': 'NASA 媒体频道',
    'C-SPAN': 'C-SPAN 公共事务频道', 'C-SPAN 2': 'C-SPAN 第二频道', 'C-SPAN 3': 'C-SPAN 第三频道',
    'The Weather Channel': '天气频道', 'Weather Channel': '天气频道',
    'Bloomberg HT': '彭博 HT 频道',
    'Eurosport': '欧洲体育台', 'Eurosport 3': '欧洲体育 3 台',
    'Sport Klub': 'Sport Klub 体育频道', 'Arena Sport': 'Arena 体育频道',
    'Setanta Sports': 'Setanta 体育频道', 'Premier Sports': '英超体育频道',
    'Eleven Sports': 'Eleven 体育频道', 'Eurosport Player': '欧洲体育播放器',
    'Zee World': 'Zee 世界频道', 'Zee One': 'Zee One 频道',
    'Star Plus HD': '星空 Plus 高清频道',
}
KNOWN = {norm(k): v for k, v in KNOWN_RAW.items()}

# ---------------- generic word/phrase translation (longest first) ----------------
PHRASES = {
    # multi-word countries / regions
    'United States': '美国', 'United States of America': '美国', 'United Kingdom': '英国',
    'South Korea': '韩国', 'North Korea': '朝鲜', 'South Africa': '南非',
    'New Zealand': '新西兰', 'Saudi Arabia': '沙特阿拉伯', 'Czech Republic': '捷克',
    'Dominican Republic': '多米尼加', 'Costa Rica': '哥斯达黎加', 'Puerto Rico': '波多黎各',
    'Sri Lanka': '斯里兰卡', 'Latin America': '拉丁美洲', 'Central America': '中美洲',
    'Middle East': '中东', 'Asia Pacific': '亚太', 'South America': '南美洲',
    'North America': '北美洲', 'West Africa': '西非', 'East Africa': '东非',
    'United Arab Emirates': '阿联酋', 'Hong Kong': '香港', 'New York': '纽约',
    'Los Angeles': '洛杉矶', 'San Francisco': '旧金山', 'Las Vegas': '拉斯维加斯',
    'Buenos Aires': '布宜诺斯艾利斯', 'Mexico City': '墨西哥城', 'São Paulo': '圣保罗',
    'Rio de Janeiro': '里约热内卢', 'Cape Town': '开普敦', 'New Delhi': '新德里',
    'Mumbai': '孟买', 'Kuala Lumpur': '吉隆坡', 'Ho Chi Minh': '胡志明市',
    'Hava Durumu': '天气', 'Pryamiy Efir': '直播', 'En Vivo': '直播', 'Ao Vivo': '直播',
    '24 Horas': '24 小时', '24 Hours': '24 小时',
}
COUNTRIES = {
    'USA': '美国', 'US': '美国', 'UK': '英国', 'America': '美国', 'England': '英格兰',
    'Scotland': '苏格兰', 'Wales': '威尔士', 'Ireland': '爱尔兰',
    'France': '法国', 'Germany': '德国', 'Italy': '意大利', 'Spain': '西班牙',
    'Portugal': '葡萄牙', 'Netherlands': '荷兰', 'Belgium': '比利时', 'Luxembourg': '卢森堡',
    'Switzerland': '瑞士', 'Austria': '奥地利', 'Poland': '波兰', 'Czechia': '捷克',
    'Czech': '捷克', 'Slovakia': '斯洛伐克', 'Hungary': '匈牙利', 'Romania': '罗马尼亚',
    'Bulgaria': '保加利亚', 'Croatia': '克罗地亚', 'Serbia': '塞尔维亚', 'Bosnia': '波黑',
    'Slovenia': '斯洛文尼亚', 'Montenegro': '黑山', 'Albania': '阿尔巴尼亚',
    'Macedonia': '北马其顿', 'Greece': '希腊', 'Turkey': '土耳其', 'Türkiye': '土耳其',
    'Russia': '俄罗斯', 'Ukraine': '乌克兰', 'Belarus': '白俄罗斯', 'Moldova': '摩尔多瓦',
    'Lithuania': '立陶宛', 'Latvia': '拉脱维亚', 'Estonia': '爱沙尼亚', 'Finland': '芬兰',
    'Sweden': '瑞典', 'Norway': '挪威', 'Denmark': '丹麦', 'Iceland': '冰岛',
    'Georgia': '格鲁吉亚', 'Armenia': '亚美尼亚', 'Azerbaijan': '阿塞拜疆',
    'Kazakhstan': '哈萨克斯坦', 'Uzbekistan': '乌兹别克斯坦', 'Kyrgyzstan': '吉尔吉斯斯坦',
    'Tajikistan': '塔吉克斯坦', 'Turkmenistan': '土库曼斯坦', 'Mongolia': '蒙古',
    'Bulgaria': '保加利亚', 'Turkiye': '土耳其',
    'Burkina Faso': '布基纳法索', 'Ivory Coast': '科特迪瓦', 'Maldives': '马尔代夫',
    'Chad': '乍得', 'Niger': '尼日尔', 'Guinea': '几内亚', 'Sierra Leone': '塞拉利昂',
    'Liberia': '利比里亚', 'Togo': '多哥', 'Benin': '贝宁', 'Gabon': '加蓬',
    'Lesotho': '莱索托', 'Eswatini': '斯威士兰', 'Swaziland': '斯威士兰',
    'Malawi': '马拉维', 'Eritrea': '厄立特里亚', 'Djibouti': '吉布提',
    'Somalia': '索马里', 'South Sudan': '南苏丹', 'Comoros': '科摩罗',
    'Seychelles': '塞舌尔', 'Cape Verde': '佛得角', 'Suriname': '苏里南',
    'Guyana': '圭亚那', 'Bahamas': '巴哈马', 'Barbados': '巴巴多斯',
    'Malta': '马耳他', 'Cyprus': '塞浦路斯', 'Andorra': '安道尔',
    'Monaco': '摩纳哥', 'Liechtenstein': '列支敦士登', 'San Marino': '圣马力诺',
    'Kosovo': '科索沃', 'Tonga': '汤加', 'Samoa': '萨摩亚', 'Vanuatu': '瓦努阿图',
    'Timor': '东帝汶',
    'China': '中国', 'Taiwan': '台湾', 'Japan': '日本', 'Korea': '韩国',
    'Vietnam': '越南', 'Thailand': '泰国', 'Malaysia': '马来西亚', 'Singapore': '新加坡',
    'Indonesia': '印度尼西亚', 'Philippines': '菲律宾', 'Myanmar': '缅甸', 'Cambodia': '柬埔寨',
    'Laos': '老挝', 'Brunei': '文莱', 'Nepal': '尼泊尔', 'Bhutan': '不丹',
    'Bangladesh': '孟加拉国', 'India': '印度', 'Pakistan': '巴基斯坦', 'Afghanistan': '阿富汗',
    'Iran': '伊朗', 'Iraq': '伊拉克', 'Syria': '叙利亚', 'Lebanon': '黎巴嫩',
    'Jordan': '约旦', 'Israel': '以色列', 'Palestine': '巴勒斯坦', 'Kuwait': '科威特',
    'Qatar': '卡塔尔', 'Bahrain': '巴林', 'Oman': '阿曼', 'Yemen': '也门',
    'Saudi': '沙特', 'Egypt': '埃及', 'Libya': '利比亚', 'Tunisia': '突尼斯',
    'Algeria': '阿尔及利亚', 'Morocco': '摩洛哥', 'Sudan': '苏丹', 'Ethiopia': '埃塞俄比亚',
    'Kenya': '肯尼亚', 'Uganda': '乌干达', 'Tanzania': '坦桑尼亚', 'Rwanda': '卢旺达',
    'Nigeria': '尼日利亚', 'Ghana': '加纳', 'Senegal': '塞内加尔', 'Mali': '马里',
    'Zambia': '赞比亚', 'Zimbabwe': '津巴布韦', 'Botswana': '博茨瓦纳', 'Namibia': '纳米比亚',
    'Angola': '安哥拉', 'Mozambique': '莫桑比克', 'Madagascar': '马达加斯加',
    'Mauritius': '毛里求斯', 'Cameroon': '喀麦隆', 'Congo': '刚果',
    'Canada': '加拿大', 'Mexico': '墨西哥', 'Brazil': '巴西', 'Argentina': '阿根廷',
    'Chile': '智利', 'Colombia': '哥伦比亚', 'Peru': '秘鲁', 'Venezuela': '委内瑞拉',
    'Ecuador': '厄瓜多尔', 'Bolivia': '玻利维亚', 'Paraguay': '巴拉圭', 'Uruguay': '乌拉圭',
    'Cuba': '古巴', 'Jamaica': '牙买加', 'Haiti': '海地', 'Panama': '巴拿马',
    'Guatemala': '危地马拉', 'Honduras': '洪都拉斯', 'Nicaragua': '尼加拉瓜',
    'El Salvador': '萨尔瓦多', 'Belize': '伯利兹', 'Trinidad': '特立尼达',
    'Australia': '澳大利亚', 'Fiji': '斐济', 'Papua': '巴布亚',
}
GENERIC = {
    # English
    'News': '新闻', 'Channel': '频道', 'Canal': '频道', 'TV': '电视',
    'Television': '电视', 'Radio': '电台', 'Sports': '体育', 'Sport': '体育',
    'Music': '音乐', 'Movies': '电影', 'Movie': '电影', 'Kids': '儿童',
    'Cinema': '影院', 'Cine': '影院', 'Comedy': '喜剧', 'Drama': '剧集',
    'Documentary': '纪录片', 'Entertainment': '娱乐', 'International': '国际',
    'National': '国家', 'World': '世界', 'Live': '直播', 'Network': '电视网',
    'Business': '商业', 'Weather': '天气', 'History': '历史', 'Culture': '文化',
    'Education': '教育', 'Educational': '教育', 'Science': '科学', 'Nature': '自然',
    'Cooking': '美食', 'Food': '美食', 'Travel': '旅游', 'Fashion': '时尚',
    'Health': '健康', 'Football': '足球', 'Basketball': '篮球', 'Baseball': '棒球',
    'Cricket': '板球', 'Golf': '高尔夫', 'Tennis': '网球', 'Racing': '赛车',
    'Crime': '罪案', 'Horror': '恐怖', 'Thriller': '惊悚', 'Action': '动作',
    'Romance': '爱情', 'Western': '西部', 'Classic': '经典', 'Classics': '经典',
    'Family': '家庭', 'Women': '女性', 'Men': '男性', 'Youth': '青年',
    'Teen': '青少年', 'Baby': '婴儿', 'Toddler': '幼儿', 'School': '学校',
    'University': '大学', 'Religion': '宗教', 'Religious': '宗教', 'Church': '教会',
    'Christian': '基督教', 'Catholic': '天主教', 'Islamic': '伊斯兰', 'Muslim': '穆斯林',
    'Hindu': '印度教', 'Buddhist': '佛教', 'Politics': '政治', 'Economy': '经济',
    'Economic': '经济', 'Finance': '财经', 'Financial': '金融', 'Market': '市场',
    'Technology': '科技', 'Tech': '科技', 'Digital': '数字', 'Gaming': '游戏',
    'Game': '游戏', 'Shows': '节目', 'Show': '节目', 'Series': '剧集',
    'Films': '电影', 'Film': '电影', 'Video': '视频', 'Music Video': '音乐视频',
    'Concert': '音乐会', 'Dance': '舞蹈', 'Art': '艺术', 'Arts': '艺术',
    'Design': '设计', 'Home': '家居', 'Garden': '园艺', 'DIY': '手工',
    'Pets': '宠物', 'Animals': '动物', 'Wildlife': '野生动物', 'Ocean': '海洋',
    'Space': '太空', 'Adventure': '冒险', 'Reality': '真人秀', 'Talk': '谈话',
    'Interview': '访谈', 'Debate': '辩论', 'Documentaries': '纪录片',
    'Shopping': '购物', 'Shop': '购物', 'Fashion TV': '时尚电视',
    'Regional': '地方', 'Local': '地方', 'City': '城市', 'Community': '社区',
    'Public': '公共', 'Private': '私人', 'Free': '免费', 'Premium': '优质',
    'Plus': 'Plus', 'Extra': 'Extra', 'Gold': '金色', 'Silver': '银色',
    'Tele': '电视', 'Star': '星空', 'Latino': '拉丁', 'Latina': '拉丁',
    'Central': '中央', 'East': '东', 'West': '西', 'North': '北', 'South': '南',
    'One': '一', 'Two': '二', 'Three': '三', 'Four': '四', 'Five': '五',
    'Six': '六', 'Seven': '七', 'Eight': '八', 'Nine': '九', 'Ten': '十',
    'First': '第一', 'Second': '第二', 'Third': '第三', 'Prime': 'Prime',
    'Max': 'Max', 'Ultra': '超清', 'Prime': 'Prime',
    # languages
    'English': '英语', 'Spanish': '西班牙语', 'French': '法语', 'German': '德语',
    'Italian': '意大利语', 'Portuguese': '葡萄牙语', 'Russian': '俄语',
    'Turkish': '土耳其语', 'Arabic': '阿拉伯语', 'Hindi': '印地语',
    'Bangla': '孟加拉语', 'Bengali': '孟加拉语', 'Tamil': '泰米尔语',
    'Telugu': '泰卢固语', 'Urdu': '乌尔都语', 'Korean': '韩语', 'Japanese': '日语',
    'Persian': '波斯语', 'Punjabi': '旁遮普语', 'Marathi': '马拉地语',
    'Gujarati': '古吉拉特语', 'Malayalam': '马拉雅拉姆语', 'Kannada': '卡纳达语',
    'Odia': '奥里亚语', 'Assamese': '阿萨姆语', 'Nepali': '尼泊尔语',
    'Sinhala': '僧伽罗语', 'Thai': '泰语', 'Vietnamese': '越南语',
    'Indonesian': '印尼语', 'Malay': '马来语', 'Filipino': '菲律宾语',
    'Dutch': '荷兰语', 'Swedish': '瑞典语', 'Norwegian': '挪威语',
    'Danish': '丹麦语', 'Finnish': '芬兰语', 'Polish': '波兰语',
    'Romanian': '罗马尼亚语', 'Hungarian': '匈牙利语', 'Greek': '希腊语',
    'Hebrew': '希伯来语', 'Kurdish': '库尔德语', 'Pashto': '普什图语',
    'Burmese': '缅甸语', 'Khmer': '高棉语', 'Lao': '老挝语',
    'Amharic': '阿姆哈拉语', 'Swahili': '斯瓦希里语', 'Hausa': '豪萨语',
    'Yoruba': '约鲁巴语', 'Igbo': '伊博语', 'Zulu': '祖鲁语', 'Afrikaans': '南非荷兰语',
    'Catalan': '加泰罗尼亚语', 'Basque': '巴斯克语', 'Galician': '加利西亚语',
    'Welsh': '威尔士语', 'Gaelic': '盖尔语', 'Serbian': '塞尔维亚语',
    'Croatian': '克罗地亚语', 'Slovenian': '斯洛文尼亚语', 'Bulgarian': '保加利亚语',
    'Ukrainian': '乌克兰语', 'Belarusian': '白俄罗斯语', 'Lithuanian': '立陶宛语',
    'Latvian': '拉脱维亚语', 'Estonian': '爱沙尼亚语', 'Czech': '捷克语',
    'Slovak': '斯洛伐克语', 'Albanian': '阿尔巴尼亚语', 'Macedonian': '马其顿语',
    'Armenian': '亚美尼亚语', 'Georgian': '格鲁吉亚语', 'Azerbaijani': '阿塞拜疆语',
    'Kazakh': '哈萨克语', 'Uzbek': '乌兹别克语', 'Tatar': '鞑靼语',
    'Mongolian': '蒙古语', 'Tibetan': '藏语', 'Uyghur': '维吾尔语',
    'Mandarin': '普通话', 'Cantonese': '粤语', 'Hokkien': '闽南语',
    # Spanish / Portuguese / French / Italian
    'Noticias': '新闻', 'Deportes': '体育', 'Música': '音乐', 'Musica': '音乐',
    'Películas': '电影', 'Peliculas': '电影', 'Televisión': '电视', 'Television': '电视',
    'Televisão': '电视', 'Télévision': '电视', 'Internacional': '国际',
    'Mundo': '世界', 'Historia': '历史', 'História': '历史', 'Histoire': '历史',
    'Cocina': '美食', 'Cuisine': '美食', 'Culinária': '美食',
    'Viajes': '旅游', 'Voyage': '旅游', 'Viagem': '旅游',
    'Salud': '健康', 'Santé': '健康', 'Saúde': '健康',
    'Fútbol': '足球', 'Futebol': '足球', 'Clima': '天气', 'Météo': '天气',
    'Educación': '教育', 'Educação': '教育', 'Documental': '纪录片',
    'Documentário': '纪录片', 'Documentaire': '纪录片', 'Niños': '儿童',
    'Enfants': '儿童', 'Crianças': '儿童', 'Jeunesse': '青少年',
    'Comedia': '喜剧', 'Comédia': '喜剧', 'Entretenimiento': '娱乐',
    'Entretenimento': '娱乐', 'Notícias': '新闻', 'Esportes': '体育',
    'Filmes': '电影', 'Infos': '资讯', 'Journal': '新闻', 'Cinéma': '影院',
    'Musique': '音乐', 'Chaîne': '频道', 'Télé': '电视', 'Direct': '直播',
    'Monde': '世界', 'Jeunes': '青年',
    # German / Dutch / Nordic
    'Fernsehen': '电视', 'Nachrichten': '新闻', 'Muziek': '音乐',
    'Nieuws': '新闻', 'Kinderen': '儿童', 'Jeugd': '青少年',
    'Geschiedenis': '历史', 'Wetenschap': '科学', 'Natuur': '自然',
    'Koken': '美食', 'Reizen': '旅游', 'Mode': '时尚', 'Gezondheid': '健康',
    'Voetbal': '足球', 'Weer': '天气', 'Cultuur': '文化', 'Onderwijs': '教育',
    'Religie': '宗教', 'Politiek': '政治', 'Economie': '经济',
    'Internationaal': '国际', 'Nationaal': '国家', 'Wereld': '世界',
    'Kinder': '儿童', 'Dokumentar': '纪录片', 'Dokumentär': '纪录片',
    'Historia': '历史', 'Kultur': '文化', 'Mat': '美食', 'Resor': '旅游',
    'Hälsa': '健康', 'Fotboll': '足球', 'Väder': '天气', 'Utbildning': '教育',
    'Världen': '世界', 'Nyheter': '新闻',
    # Turkish
    'Haber': '新闻', 'Spor': '体育', 'Müzik': '音乐', 'Sinema': '影院',
    'Kanal': '频道', 'Televizyon': '电视', 'Belgesel': '纪录片',
    'Çocuk': '儿童', 'Tarih': '历史', 'Kültür': '文化', 'Yemek': '美食',
    'Seyahat': '旅游', 'Sağlık': '健康', 'Futbol': '足球',
    'Eğitim': '教育', 'Dünya': '世界', 'Canlı': '直播', 'Komedi': '喜剧',
    'Dizi': '剧集', 'Eğlence': '娱乐',
    # Russian / Ukrainian (Cyrillic)
    'Новости': '新闻', 'Спорт': '体育', 'Музыка': '音乐', 'Кино': '电影',
    'Канал': '频道', 'Телевидение': '电视', 'ТВ': '电视',
    'Документальный': '纪录片', 'Детский': '儿童', 'История': '历史',
    'Культура': '文化', 'Кухня': '美食', 'Путешествия': '旅游',
    'Здоровье': '健康', 'Футбол': '足球', 'Погода': '天气',
    'Образование': '教育', 'Мир': '世界', 'Комедия': '喜剧',
    'Сериал': '剧集', 'Развлечения': '娱乐', 'Международный': '国际',
    'Национальный': '国家', 'Первый': '第一', 'Второй': '第二',
    # Arabic
    'الأخبار': '新闻', 'الرياضة': '体育', 'الموسيقى': '音乐', 'الأفلام': '电影',
    'السينما': '影院', 'القناة': '频道', 'التلفزيون': '电视',
    'الوثائقي': '纪录片', 'الأطفال': '儿童', 'التاريخ': '历史',
    'الثقافة': '文化', 'الطعام': '美食', 'السفر': '旅游', 'الصحة': '健康',
    'الطقس': '天气', 'التعليم': '教育', 'العالم': '世界', 'مباشر': '直播',
    'الكوميديا': '喜剧', 'الدراما': '剧集', 'الترفيه': '娱乐',
    'الدولي': '国际', 'الوطني': '国家',
    # Chinese provinces / cities
    'Beijing': '北京', 'Shanghai': '上海', 'Guangdong': '广东', 'Zhejiang': '浙江',
    'Jiangsu': '江苏', 'Sichuan': '四川', 'Hunan': '湖南', 'Hubei': '湖北',
    'Shandong': '山东', 'Henan': '河南', 'Hebei': '河北', 'Fujian': '福建',
    'Anhui': '安徽', 'Jiangxi': '江西', 'Shanxi': '山西', 'Shaanxi': '陕西',
    'Yunnan': '云南', 'Guizhou': '贵州', 'Gansu': '甘肃', 'Qinghai': '青海',
    'Liaoning': '辽宁', 'Jilin': '吉林', 'Heilongjiang': '黑龙江', 'Hainan': '海南',
    'Macau': '澳门', 'Chongqing': '重庆', 'Tianjin': '天津', 'Shenzhen': '深圳',
    'Guangzhou': '广州', 'Chengdu': '成都', 'Wuhan': '武汉', 'Nanjing': '南京',
    'Hangzhou': '杭州', "Xi'an": '西安', 'Harbin': '哈尔滨', 'Shenyang': '沈阳',
    'Changsha': '长沙', 'Zhengzhou': '郑州', 'Kunming': '昆明', 'Fuzhou': '福州',
    'Xiamen': '厦门', 'Ningbo': '宁波', 'Suzhou': '苏州', 'Qingdao': '青岛',
    'Jinan': '济南', 'Dalian': '大连', 'Nanchang': '南昌', 'Nanning': '南宁',
    'Hefei': '合肥', 'Taipei': '台北', 'Kaohsiung': '高雄',
    # US states / cities
    'California': '加利福尼亚', 'Texas': '得克萨斯', 'Florida': '佛罗里达',
    'Georgia': '佐治亚', 'Ohio': '俄亥俄', 'Michigan': '密歇根',
    'Illinois': '伊利诺伊', 'Pennsylvania': '宾夕法尼亚', 'Arizona': '亚利桑那',
    'Colorado': '科罗拉多', 'Washington': '华盛顿', 'Oregon': '俄勒冈',
    'Nevada': '内华达', 'Utah': '犹他', 'Virginia': '弗吉尼亚',
    'Tennessee': '田纳西', 'Kentucky': '肯塔基', 'Indiana': '印第安纳',
    'Missouri': '密苏里', 'Kansas': '堪萨斯', 'Oklahoma': '俄克拉荷马',
    'Louisiana': '路易斯安那', 'Alabama': '阿拉巴马', 'Mississippi': '密西西比',
    'Arkansas': '阿肯色', 'Iowa': '艾奥瓦', 'Minnesota': '明尼苏达',
    'Wisconsin': '威斯康星', 'Nebraska': '内布拉斯加', 'Idaho': '爱达荷',
    'Montana': '蒙大拿', 'Wyoming': '怀俄明', 'Alaska': '阿拉斯加',
    'Hawaii': '夏威夷', 'Maine': '缅因', 'Vermont': '佛蒙特',
    'Connecticut': '康涅狄格', 'Delaware': '特拉华', 'Maryland': '马里兰',
    'Chicago': '芝加哥', 'Boston': '波士顿', 'Seattle': '西雅图',
    'Atlanta': '亚特兰大', 'Dallas': '达拉斯', 'Houston': '休斯顿',
    'Denver': '丹佛', 'Phoenix': '菲尼克斯', 'Miami': '迈阿密',
    'Philadelphia': '费城', 'Detroit': '底特律', 'Portland': '波特兰',
    'Austin': '奥斯汀', 'San Diego': '圣迭戈', 'San Antonio': '圣安东尼奥',
    'London': '伦敦', 'Paris': '巴黎', 'Berlin': '柏林', 'Madrid': '马德里',
    'Rome': '罗马', 'Moscow': '莫斯科', 'Istanbul': '伊斯坦布尔',
    'Dubai': '迪拜', 'Doha': '多哈', 'Riyadh': '利雅得', 'Cairo': '开罗',
    'Lagos': '拉各斯', 'Nairobi': '内罗毕', 'Johannesburg': '约翰内斯堡',
    'Sydney': '悉尼', 'Melbourne': '墨尔本', 'Toronto': '多伦多',
    'Vancouver': '温哥华', 'Montreal': '蒙特利尔',
    # misc
    'LatAm': '拉美', 'CEE': '中东欧', 'Asia': '亚洲', 'Europe': '欧洲',
    'Africa': '非洲', 'Arab': '阿拉伯', 'Islam': '伊斯兰',
}
ALL_WORDS = {}
ALL_WORDS.update(PHRASES)
ALL_WORDS.update(COUNTRIES)
ALL_WORDS.update(GENERIC)
# longest keys first so multi-word phrases match before single words
SORTED_KEYS = sorted(ALL_WORDS.keys(), key=lambda k: (-len(k), k))
PATTERN = re.compile(r'\b(' + '|'.join(re.escape(k) for k in SORTED_KEYS) + r')\b',
                     re.IGNORECASE | re.UNICODE)

def lookup(word):
    # case-insensitive lookup preserving dict key casing
    for k in ALL_WORDS:
        if k.lower() == word.lower():
            return ALL_WORDS[k]
    return None

def translate_tokens(base):
    def repl(m):
        t = lookup(m.group(1))
        return t if t is not None else m.group(1)
    out = PATTERN.sub(repl, base)
    # drop leading "The "
    out = re.sub(r'^The\s+', '', out, flags=re.IGNORECASE)
    # collapse multiple spaces
    out = re.sub(r'\s+', ' ', out).strip()
    return out

RES_RE = re.compile(r'(\s*\((?:\d{3,4}[pi]|4K|8K|FHD|UHD|HD|SD)\)\s*|\s*\[[^\]]*\]\s*)+$')

def known_lookup(base):
    """Try KNOWN dict on the base name, tolerating a trailing quality token
    (' HD' / ' 4K') and/or a trailing country paren (' (France)').
    Returns (chinese, extra_suffix) or (None, None)."""
    if norm(base) in KNOWN:
        return KNOWN[norm(base)], ''
    m = re.match(r'^(.*?)\s+(HD|SD|FHD|UHD|4K|8K)$', base)
    if m and norm(m.group(1)) in KNOWN:
        return KNOWN[norm(m.group(1))], ' ' + m.group(2)
    m = re.match(r'^(.*?)\s+\(([^()]*)\)$', base)
    if m and norm(m.group(1)) in KNOWN:
        c = m.group(2)
        ct = PHRASES.get(c) or COUNTRIES.get(c)
        if ct:
            return KNOWN[norm(m.group(1))], ' (' + ct + ')'
    m = re.match(r'^(.*?)\s+\(([^()]*)\)\s+(HD|SD|FHD|UHD|4K|8K)$', base)
    if m and norm(m.group(1)) in KNOWN:
        c = m.group(2)
        ct = PHRASES.get(c) or COUNTRIES.get(c)
        if ct:
            return KNOWN[norm(m.group(1))], ' (' + ct + ') ' + m.group(3)
    return None, None

def split_name(name):
    m = RES_RE.search(name)
    if m:
        return name[:m.start()].strip(), name[m.start():].strip()
    return name.strip(), ''

def main():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    out_lines = []
    stats = collections.Counter()
    samples = []
    known_hits = []
    unchanged_examples = []
    dup_check = collections.Counter()
    for line in lines:
        if line.startswith('#EXTINF'):
            head, name = line.rsplit(',', 1)
            base, suffix = split_name(name)
            stats['total'] += 1
            new_base = None
            via = None
            # already CJK? keep as-is
            if any('\u4e00' <= c <= '\u9fff' for c in base):
                stats['already_chinese'] += 1
            known, known_extra = known_lookup(base)
            if known is not None:
                new_base = known + known_extra
                via = 'known'
                stats['known'] += 1
                known_hits.append((name, new_base))
            else:
                t = translate_tokens(base)
                if t != base:
                    new_base = t
                    via = 'generic'
                    stats['generic'] += 1
                else:
                    stats['unchanged'] += 1
                    if len(unchanged_examples) < 40:
                        unchanged_examples.append(name)
            if new_base is not None:
                new_name = f"{new_base} {suffix} ({base})" if suffix else f"{new_base} ({base})"
                new_name = re.sub(r'\s+', ' ', new_name).strip()
                out_lines.append(f"{head},{new_name}")
                dup_check[new_name] += 1
                if len(samples) < 400:
                    samples.append((name, new_name, via))
            else:
                out_lines.append(line)
                dup_check[name] += 1
        else:
            out_lines.append(line)
    text = '\n'.join(out_lines) + '\n'
    open(DST, 'w', encoding='utf-8').write(text)
    dups = [k for k, v in dup_check.items() if v > 1]
    stats['dup_display_names'] = len(dups)
    stats['changed'] = stats['known'] + stats['generic']
    stats['translated_pct'] = round(100 * stats['changed'] / stats['total'], 2) if stats['total'] else 0
    # verification: URLs and non-EXTINF lines unchanged
    orig = open(SRC, encoding='utf-8').read().splitlines()
    new = open(DST, encoding='utf-8').read().splitlines()
    stats['lines_orig'] = len(orig)
    stats['lines_new'] = len(new)
    stats['url_lines_identical'] = sum(1 for a, b in zip(orig, new)
                                       if not a.startswith('#EXTINF') and a == b)
    stats['non_extinf_total'] = sum(1 for a in orig if not a.startswith('#EXTINF'))
    stats['extinf_count_new'] = sum(1 for l in new if l.startswith('#EXTINF'))
    stats['header_identical'] = (orig[0] == new[0])
    import os
    stats['size_orig'] = os.path.getsize(SRC)
    stats['size_new'] = os.path.getsize(DST)
    # diverse samples: known, generic(country), generic, unchanged
    import random
    random.seed(7)
    known_s = random.sample([s for s in samples if s[2] == 'known'],
                            min(8, len([s for s in samples if s[2] == 'known'])))
    generic_s = random.sample([s for s in samples if s[2] == 'generic'],
                              min(10, len([s for s in samples if s[2] == 'generic'])))
    report = {
        'stats': dict(stats),
        'sample_known': known_s,
        'sample_generic': generic_s,
        'sample_unchanged': unchanged_examples[:20],
        'dup_names': dups[:20],
    }
    open(REPORT, 'w', encoding='utf-8').write(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(dict(stats), ensure_ascii=False, indent=2))
    print('\n--- KNOWN samples ---')
    for a, b, _ in known_s: print(f'{a}  =>  {b}')
    print('\n--- GENERIC samples ---')
    for a, b, _ in generic_s: print(f'{a}  =>  {b}')
    print('\n--- UNCHANGED examples ---')
    for a in unchanged_examples[:20]: print(a)
    print('\nDUPES:', dups[:10])

if __name__ == '__main__':
    main()
