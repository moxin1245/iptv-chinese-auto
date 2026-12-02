# -*- coding: utf-8 -*-
"""Pluto TV 全地区 plutotv_all.m3u -> 中文版 plutotv-chinese.m3u
规则: 只改 #EXTINF 行逗号后的显示名 + group-title 属性;
channel-id / tvg-id / tvg-name / tvg-chno / tvg-logo / URL / #EXTM3U 头全部原样保留.
输出格式: 中文名 (原英文名) —— 中文名里已含原品牌拉丁词时不再重复加括号.
复用 ~/workspace/iptv-freetv/translate.py 的 EXACT 对照表 + 通用模式翻译,
新增: Pluto TV 分类词翻译 + 知名剧名/品牌对照. 无法准确翻译的: 中文国家·原名, 不瞎编.
"""
import re, json, os, sys, importlib.util
from collections import Counter

spec = importlib.util.spec_from_file_location(
    'ft', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'freetv_translate.py'))
ft = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ft)

SRC = 'plutotv-original.m3u'
DST = 'plutotv-chinese.m3u'

# ---- 补分组: Pluto 的 group-title 是国家名, freetv 词典里缺这两个 ----
ft.GROUP_CN['United States'] = '美国'
ft.GROUP_CN['United Kingdom'] = '英国'
ft.COUNTRY_IN_PAREN['United States'] = '美国'
ft.COUNTRY_IN_PAREN['United Kingdom'] = '英国'

# ---- 新增知名剧名/品牌对照 (仅限有公认中文名的, 精确匹配才生效) ----
ft.add({
 'mission impossible': '碟中谍', 'mission: impossible': '碟中谍',
 'south park': '南方公园',
 'south park: cartman collection': '南方公园：卡特曼合集',
 'south park: kenny collection': '南方公园：肯尼合集',
 'south park: kyle collection': '南方公园：凯尔合集',
 'south park: stan collection': '南方公园：斯坦合集',
 'south park: butters collection': '南方公园：巴特斯合集',
 'top gear': '疯狂汽车秀', 'bbc top gear': 'BBC疯狂汽车秀',
 'bbc earth': 'BBC地球频道', 'bbc series': 'BBC剧集频道',
 'naruto': '火影忍者', 'naruto shippuden': '火影忍者疾风传',
 'boruto: naruto next generations': '博人传：火影忍者新时代',
 'one piece': '海贼王', 'pokémon': '宝可梦', 'yu-gi-oh!': '游戏王',
 'inuyasha': '犬夜叉', 'death note': '死亡笔记', 'hunter x hunter': '全职猎人',
 "jojo’s bizarre adventure": 'JOJO的奇妙冒险',
 "jojo's bizarre adventure": 'JOJO的奇妙冒险',
 'inazuma eleven': '闪电十一人', 'las tortugas ninja': '忍者神龟',
 'los pitufos': '蓝精灵', "bob l'éponge": '海绵宝宝',
 'garfield and friends': '加菲猫和朋友们', 'paw patrol': '汪汪队立大功',
 'hey arnold!': '阿诺德', 'henry danger': '亨利·丹杰', 'icarly': '爱卡莉',
 'nickelodeon icarly': '尼克爱卡莉', 'daria': '黛莉亚',
 'beavis and butt-head': '瘪四与大头蛋',
 'teenage mutant ninja turtles': '忍者神龟', 'totally turtles': '忍者神龟总动员',
 'star trek': '星际迷航', 'star trek: the next generation': '星际迷航：下一代',
 'star trek: deep space nine': '星际迷航：深空九号',
 'star trek: voyager': '星际迷航：航海家号',
 'star trek: enterprise': '星际迷航：进取号',
 'star trek: the original series': '星际迷航：初代', 'stargate': '星际之门',
 'andromeda': '仙女座', 'farscape': '遥远星际', 'z nation': '僵尸国度',
 'scorpion': '天蝎', 'macgyver': '百战天龙', 'ncis': '海军罪案调查处',
 'ncis: los angeles': '海军罪案调查处：洛杉矶', 'jag': '执法悍将',
 'csi: miami': '犯罪现场调查：迈阿密', 'csi': '犯罪现场调查',
 'the x-files': 'X档案', 'the twilight zone': '阴阳魔界',
 'the outer limits': '外星界限', 'xena: warrior princess': '女战士西娜',
 '21 jump street': '龙虎少年队', 'renegade': '亡命天涯',
 'the lone ranger': '独行侠', 'the fbi': '联邦调查局',
 'the andy griffith show': '安迪·格里菲斯秀', 'i love lucy': '我爱露西',
 "three's company": '三人行', 'cheers': '干杯酒吧', 'frasier': '弗雷泽',
 'happy days': '快乐时光', '7th heaven': '七重天', 'family ties': '家庭纽带',
 'touched by an angel': '天使的抚摸', 'highway to heaven': '通往天堂之路',
 'little house on the prairie': '草原小屋', 'dr. quinn medicine woman': '女医生',
 'diagnosis murder': '诊断谋杀', 'murder she wrote': '女作家与谋杀案',
 'matlock': '马特洛克', 'perry mason': '梅森探案',
 'the love boat': '爱情船', 'love boat': '爱情船',
 'melrose place': '梅尔罗斯广场', 'dynasty': '豪门恩怨', 'dallas': '达拉斯',
 'bonanza': '博南扎', 'rawhide': '生皮鞭', 'walker texas ranger': '德州骑警',
 "hogan's heroes": '霍根的英雄', 'becker': '贝克医生',
 'doctor who': '神秘博士', 'doctor who: christmas': '神秘博士：圣诞特辑',
 'mr. bean': '憨豆先生', 'arthur': '亚瑟小子', 'survivor': '幸存者',
 'the challenge': '挑战', 'tna wrestling': 'TNA摔角',
 'ufc': '终极格斗冠军赛', 'fifa+': '国际足联Plus', 'pga tour': '美巡赛',
 'world poker tour': '世界扑克巡回赛', 'cops': '警察',
 'cbs news 24/7': 'CBS新闻24小时', 'cnn headlines international': 'CNN国际头条',
 'world of love island': '爱情岛世界', 'love island': '爱情岛',
 'paradise hotel': '天堂酒店', 'are you the one?': '你是那个吗',
 'game show central': '游戏节目中心', 'bar rescue': '酒吧救援',
 'hardcore pawn': '硬核当铺', 'tiny house nation': '小房子大梦想',
 'mayday: air disaster': '空中浩劫', 'midsomer murders': '骆驼郡奇案',
 'los asesinatos de midsomer': '骆驼郡奇案',
 'antiques road trip': '古董路演', 'antiques roadshow uk': '英国古董路演',
 'antiques road show uk': '英国古董路演', 'escape to the country': '逃离城市',
 'horse & country': '马与乡村', 'smithsonian channel selects': '史密森频道精选',
 'qello concerts': 'Qello演唱会', 'stingray holidayscapes': 'Stingray节日风光',
 'rookie blue': '菜鸟警探', 'flashpoint': '闪点', 'nikita': '尼基塔',
 'nip/tuck': '整形春秋', 'narcos': '毒枭', 'nash bridges': '纳什警探',
 'tosh.0': '托什.0',
 "chappelle's show": '查普尔秀', 'key & peele': '基和皮尔',
 'broad city': '大城市', 'everybody hates chris': '人人都恨克里斯',
 'house of lies': '谎言之屋', 'iron chef': '铁人料理',
 'el capo': '大毒枭', 'la familia del barrio': '街区一家人', 'celia': '西莉亚',
 'inter 24/7': '国际米兰24小时', 'barça 24h': '巴萨24小时',
 'dazn ringside': 'DAZN拳击场边', 'hit sitcoms': '热门情景喜剧',
 'tv land sitcoms': 'TV Land情景喜剧', 'nickelodeon teen': '尼克青少年频道',
 'nickelodeon toons': '尼克卡通频道', 'nick jr. club': '尼克少儿俱乐部',
 'dating naked uk': '英国裸体约会', 'archivos forenses': '法医档案',
 'los archivos del fbi': '联邦调查局档案', 'empeños a lo bestia': '疯狂典当',
 'beauty and the beast': '美女与野兽', 'barbie & friends': '芭比和朋友们',
 'naturetime': '自然时光', 'nonstop kung fu': '功夫不停',
 'on the case': '破案实录', 'i survived': '我活下来了',
 'from dusk till dawn: the series': '杀出个黎明：剧集',
 'flipper: the new adventures': '海豚弗利普：新冒险',
 'ghost dimension': '幽灵维度', 'crime scene solvers': '犯罪现场解谜',
 'dallas cowboys cheerleaders': '达拉斯牛仔啦啦队',
 'american gladiators': '美国角斗士', 'american pickers': '美国拾荒者',
 "america's next top model": '全美超模大赛',
 "britain's next top model": '英国超模大赛',
 "america's funniest home videos": '全美最搞笑家庭视频',
 "america's test kitchen": '美国测试厨房',
 "america's voice news": '美国之声新闻',
 'judge judy': '朱迪法官', 'forensic files': '法医档案',
 'unsolved mysteries': '未解之谜', 'river monsters': '河中巨怪',
 'ice road truckers': '冰路卡车司机', 'ghost hunters': '幽灵猎人',
 'modern marvels': '现代奇迹', 'auction hunters': '拍卖猎人',
 'bondi rescue': '邦迪救援', 'the graham norton show': '格雷厄姆·诺顿秀',
 'come dine with me': '来我家吃饭吧', 'dance moms': '舞蹈妈妈',
 'blue bloods': '警察世家', 'medium': '灵媒', 'degrassi': '德格拉西',
 'doc martin': '马丁医生', 'catfish': '鲶鱼', 'jersey shore': '泽西海岸',
 'jersey shore family vacation': '泽西海岸家庭度假',
 'teen mom': '少女妈妈', 'geordie shore': '纽卡斯尔海岸',
 'ex on the beach': '前任海滩', 'best of dr. phil': '菲尔博士精选',
 'best of the drew barrymore show': '德鲁·巴里摩尔秀精选',
 'crime 360': '罪案360', 'fbi files': '联邦调查局档案',
 'the new detectives': '新侦探', '48 hours': '48小时',
 '60 minutes': '60分钟', '60 days in jail': '监狱60天',
 'anger management': '愤怒管理', 'just for laughs gags': '笑一笑',
 'mtv reality': 'MTV真人秀', 'mtv ridiculousness': 'MTV笑料百出',
 'mtv ink master': 'MTV纹身大师', 'mtv teen mom': 'MTV少女妈妈',
 'mtv catfish': 'MTV鲶鱼', 'mtv biggest pop': 'MTV最流行',
 'mtv flow latino': 'MTV拉丁风潮', 'mtv drag': 'MTV变装秀',
 'mtv rocks': 'MTV摇滚', 'yo! mtv': 'MTV说唱', 'best of mtv': 'MTV精选',
 'comedy central south park': '喜剧中心·南方公园',
 'pimp my ride': '改装车王', 'ancient aliens': '远古外星人',
 'anthony bourdain: parts unknown': '安东尼·波登：未知之境',
 'alien files unsealed': '外星人档案解密', 'all my children': '我的孩子们',
 'acapulco shore': '阿卡普尔科海岸', 'al salir de clase': '放学后',
 'alaska y mario': '阿拉斯加与马里奥', 'alerte cobra': '眼镜蛇警报',
 'alerte à malibu': '海滩警报', 'alice nevers': '爱丽丝·内维尔',
 'a caçadora de relíquias': '寻宝猎人', 'a feiticeira': '女巫',
 'a haunting': '闹鬼', 'a new life in the sun': '阳光下的新生活',
 'a&e crime 360': 'A&E罪案360',
 'a&e live pd: greatest shifts': 'A&E现场警务：经典班次',
 'a&e’s alaska state troopers': 'A&E阿拉斯加州警',
 'abc news live': 'ABC新闻直播', 'adn noticias': 'ADN新闻',
 'allblk gems': 'ALLBLK珍品', 'amc reality': 'AMC真人秀',
 'anime x hidive': '动漫×HIDIVE', 'actualidad 360': '时事360',
 'acumuladores obsessivos': '囤积狂', 'adjugé vendu !': '成交！售出',
 'adorocinema': '爱电影', 'adrenalina pura tv': '纯肾上腺素电视',
 'affare fatto': '成交', 'akiba anime': '秋叶原动漫',
 'ana y los 7': '安娜与七个孩子', 'el reino infantil': '儿童王国',
 'hell\'s kitchen': '地狱厨房', 'gordon ramsay\'s hell\'s kitchen': '戈登·拉姆齐的地狱厨房',
 'project runway': '天桥风云', 'dog the bounty hunter': '赏金猎人',
 'duck dynasty': '鸭子王朝', 'wicked tuna': '金枪鱼大战',
 'space live': '太空直播', 'modus super series darts': 'MODUS超级飞镖系列赛',
 "that's 80s": '80年代金曲', "that's 90s00s": '90/00年代金曲',
 "that's christmas": '圣诞金曲', "that's rock": '摇滚金曲',
})

# ---- Pluto TV 分类: 短语优先, 再逐词 (英/西/葡/法/意/德/丹/瑞/挪) ----
PLUTO_PHRASES = {
 'anime movies': '动漫电影', "90s hit comedy": '90年代热门喜剧',
 "80's action": '80年代动作', 'american true crime': '美国真实罪案',
 'true crime': '真实罪案', 'cine acción': '动作电影', 'cine terror': '恐怖电影',
 'cine comedia': '喜剧电影', 'cine drama': '剧情电影', 'cine crimen': '罪案电影',
 'cine familia': '家庭电影', 'cine família': '家庭电影',
 'cine clásico': '经典电影', 'cine clásicos': '经典电影',
 'cine clásico': '经典电影', 'cine romántico': '爱情电影',
 'cine comédia romântica': '浪漫喜剧电影', 'cine suspenso': '悬疑电影',
 'cine estelar': '明星电影', 'cine navidad': '圣诞电影',
 'cine navideño': '圣诞电影', 'cine de autor': '作者电影',
 'cinema italiano': '意大利电影', 'cinema orientale': '东方电影',
 'film azione': '动作片', 'film romantici': '爱情片', 'film storici': '历史片',
 'filmes aventura': '冒险电影', 'filmes ação': '动作电影',
 'filmes nacionais': '国产电影', 'filmes de luta': '格斗电影',
 'action movies': '动作电影', 'action drama': '动作剧集',
 'adult animation': '成人动画', 'classic tv': '经典电视',
 'classic tv families': '经典电视家庭剧', 'classic tv variety': '经典电视综艺',
 'game shows': '游戏节目', 'stand up': '单口喜剧', 'real life': '真实生活',
 'sci-fi series': '科幻剧集', 'horror-serien': '恐怖剧集',
 'western serien': '西部剧集', 'polizeiserien': '警匪剧集',
 'dramas coreanos': '韩剧', 'dramas coreanos teen': '韩剧·青少年',
 'series latinas': '拉丁剧集', 'series retro': '怀旧剧集',
 'series de acción': '动作剧集', 'series de aventura y fantasía': '冒险奇幻剧集',
 'series de comedia': '喜剧剧集', 'series de crimen': '罪案剧集',
 'series de terror y suspenso': '恐怖悬疑剧集',
 'series de otros continentes': '其他大洲剧集', 'series criminales': '罪案剧集',
 'séries ação': '动作剧集', 'séries comédia': '喜剧剧集',
 'séries criminais': '罪案剧集', 'séries família': '家庭剧集',
 'séries fantastiques': '奇幻剧集', 'séries novelescas': '言情剧集',
 'telenovelas clásicas': '经典电视剧', 'novelas de méxico': '墨西哥电视剧',
 'novelas de venezuela': '委内瑞拉电视剧',
 'novelas de otros continentes': '其他大洲电视剧',
 'comédies cultes': '经典喜剧', 'comedia made in spain': '西班牙喜剧',
 'british comedy': '英国喜剧', 'britische serien': '英国剧集',
 'family movie club': '家庭电影俱乐部', 'festive fireplace': '节日壁炉',
 'crackling fireplace': '噼啪作响的壁炉', 'franchise favorites': '系列精选',
 'french collection': '法国合集', 'recent releases': '新片速递',
 'trending now': '热门精选', 'tough jobs': '硬核职业', 'wild west': '狂野西部',
 'alien invasion': '外星入侵', 'invasión alien': '外星入侵',
 'advent calendar': '圣诞倒数日历', 'a la mexicana': '墨西哥风情',
 'amor y mentiras': '爱情与谎言', 'britain at war': '战火中的英国',
 'brigade criminelle': '刑侦大队', 'bud & terence': '巴德与特伦斯',
 'body bags': '尸袋', 'scherzi e risate': '玩笑与欢笑',
 'cartoni animati': '动画片', 'desenhos clássicos': '经典动画',
 'klassiske tegnefilm': '经典动画片', 'klassiske tegnefilmer': '经典动画片',
 'tec knade klassiker': '经典动画', 'tegnefilm': '动画片',
 'retro toons': '怀旧卡通', 'retro kid': '怀旧少儿', 'kids club': '少儿俱乐部',
 'kids collection': '少儿合集', 'teen club': '青少年俱乐部',
 'juniorklubben': '少儿俱乐部', 'ungdomsserier': '青少年剧集',
 'danske klassikere': '丹麦经典', 'de bedste julespecials': '最佳圣诞特辑',
 'de beste julespesialene': '最佳圣诞特辑', 'julehygge': '圣诞温馨',
 'julekos': '圣诞温馨', 'julmys': '圣诞温馨',
 'heiße nächte retro': '火热之夜·怀旧', 'heiße nächte': '火热之夜',
 'sanfte berührungen': '轻柔触摸', 'notti di passione': '激情之夜',
 'gore & slasher': '血腥砍杀', 'terror trash': '恐怖烂片',
 'crime thrillers': '罪案惊悚', 'shows por stingray': 'Stingray节目',
 'paisagens por stingray': 'Stingray风光', 'negócio fechado': '成交',
 'ficção científica': '科幻', 'comédias românticas': '浪漫喜剧',
 'natal em família': '家庭圣诞', 'romance de natal': '圣诞爱情',
 'espírito de natal': '圣诞精神', 'estilo de vida': '生活方式',
 'vida real': '真实生活', 'harlequin': '哈乐昆言情',
 'john wayne': '约翰·韦恩', 'alberto sordi': '阿尔贝托·索尔迪',
 'totò': '托托', 'sherlock': '夏洛克', 'paranormal': '超自然',
 'misterios': '悬疑', 'mistérios': '悬疑', 'conspiracy': '阴谋',
 'investiga': '调查', 'investigation': '调查', 'investigação': '调查',
 'urbex': '城市探险', 'reaction': '反应', 'inside': '内幕', 'icons': '偶像',
 'impacto': '冲击', 'explore': '探索', 'fishing': '钓鱼',
 'e-sports': '电竞', 'handboll highlights': '手球集锦',
 'handboll live': '手球直播', 'håndbold highlights': '手球集锦',
 'håndbold live': '手球直播', 'petrolheads': '车迷',
 'velocidad': '速度', 'kumite': '格斗', 'turbo': '极速',
 'fútbol': '足球', 'novelas': '电视剧', 'snooker 900': '斯诺克900',
 'mistletoe': '槲寄生', 'polar': '极地', 'pride': '骄傲',
 'psycho': '心理惊悚', 'lives': '直播', 'military': '军事',
 'fbi': '联邦调查局', 'sitcoms': '情景喜剧', 'series': '剧集',
 'serie': '剧集', 'netmovies': 'Netmovies电影', 'eros': '情欲',
 'erotica': '情色', 'spicy': '火辣', 'zombies': '僵尸',
 'star trek: animation': '星际迷航：动画版',
 'star trek: picards scharfsinn': '星际迷航：皮卡德的睿智',
 'stimulierende dokus': '启发性纪录片', 'overnaturlig': '超自然',
 'verdenskrigene': '世界大战', 'världskrigen': '世界大战',
 'k-food': '韩国美食', 'k-drama': '韩剧', 'anime go!': '动漫GO',
 'anime retro': '怀旧动漫', 'anime ação': '动作动漫',
 'anime': '动漫', 'space': '太空', 'shore': '海岸', 'motor': '汽车',
 'backcountry': '荒野', 'bang bang': '砰砰', 'aliens': '外星人',
 'teen': '青少年', 'competencias': '竞赛', 'competition': '竞赛',
 'esportes': '体育', 'catástrofes': '灾难', 'peis': '壁炉',
 'pejs': '壁炉', 'eldstad': '壁炉', 'fireplace': '壁炉',
 'cine': '电影', 'cocina': '美食', 'cozinha': '美食', 'cucina': '美食',
 'cuisine': '美食', 'documentales': '纪录片', 'dokumentar': '纪录片',
 'dokumentär': '纪录片', 'storia': '历史', 'historia': '历史',
 'história': '历史', 'histoire': '历史', 'natura': '自然',
 'naturaleza': '自然', 'natureza': '自然', 'viagens': '旅游',
 'viaggi': '旅游', 'arte': '艺术', 'aventura': '冒险',
 'aventure': '冒险', 'adventure': '冒险', 'animals': '动物',
 'animaux': '动物', 'animales': '动物', 'animais': '动物',
 'animation': '动画', 'comedy': '喜剧', 'comédie': '喜剧',
 'komedi': '喜剧', 'komedie': '喜剧', 'humor': '幽默',
 'christmas': '圣诞', 'reality': '真人秀', 'téléréalité france': '法国真人秀',
}

GENRE_WORDS = {
 'hit': '热门', 'hits': '热门', 'american': '美国', 'british': '英国',
 'french': '法国', 'german': '德国', 'italian': '意大利',
 'spanish': '西班牙', 'mexican': '墨西哥', 'korean': '韩国',
 'japanese': '日本', 'chinese': '中国',
 'action': '动作', 'acción': '动作', 'ação': '动作', 'azione': '动作',
 'adventure': '冒险', 'aventura': '冒险', 'aventure': '冒险',
 'animation': '动画', 'animación': '动画', 'animação': '动画',
 'anime': '动漫', 'animals': '动物', 'animaux': '动物',
 'animales': '动物', 'animais': '动物', 'animali': '动物',
 'tiere': '动物', 'dyr': '动物', 'arte': '艺术', 'art': '艺术',
 'kunst': '艺术', 'christmas': '圣诞', 'navidad': '圣诞',
 'natal': '圣诞', 'noël': '圣诞', 'natale': '圣诞',
 'weihnachten': '圣诞', 'jul': '圣诞', 'xmas': '圣诞',
 'classics': '经典', 'classic': '经典', 'clásico': '经典',
 'clássicos': '经典', 'clássico': '经典', 'classico': '经典',
 'classici': '经典', 'classiques': '经典', 'klassiker': '经典',
 'klassiske': '经典', 'klassiska': '经典', 'klassisk': '经典',
 'comedy': '喜剧', 'comedia': '喜剧', 'comédia': '喜剧',
 'comédie': '喜剧', 'commedia': '喜剧', 'komedie': '喜剧',
 'komedi': '喜剧', 'komödie': '喜剧', 'crime': '罪案',
 'crimen': '罪案', 'krimi': '罪案', 'policial': '警匪',
 'documentary': '纪录片', 'documentaries': '纪录片',
 'documentales': '纪录片', 'documentari': '纪录片',
 'documentaire': '纪录片', 'documentaires': '纪录片',
 'dokumentar': '纪录片', 'dokumentär': '纪录片',
 'dokumentation': '纪录片', 'dokus': '纪录片',
 'drama': '剧情', 'dramas': '剧集', 'family': '家庭',
 'familia': '家庭', 'família': '家庭', 'famille': '家庭',
 'famiglia': '家庭', 'familie': '家庭', 'familj': '家庭',
 'fantasy': '奇幻', 'fantasía': '奇幻', 'fantasia': '奇幻',
 'fantastique': '奇幻', 'fantastiques': '奇幻',
 'fantascienza': '科幻', 'food': '美食', 'cooking': '美食',
 'cocina': '美食', 'cozinha': '美食', 'cucina': '美食',
 'cuisine': '美食', 'kochen': '美食', 'mad': '美食', 'mat': '美食',
 'history': '历史', 'historia': '历史', 'história': '历史',
 'histoire': '历史', 'storia': '历史', 'geschichte': '历史',
 'historie': '历史', 'horror': '恐怖', 'terror': '恐怖',
 'kids': '少儿', 'children': '少儿', 'niños': '少儿',
 'crianças': '少儿', 'enfants': '少儿', 'bambini': '少儿',
 'kinder': '少儿', 'børn': '少儿', 'barn': '少儿',
 'love': '爱情', 'romance': '爱情', 'romantik': '爱情',
 'romantikk': '爱情', 'amor': '爱情', 'amour': '爱情',
 'movies': '电影', 'movie': '电影', 'cinema': '电影', 'cine': '电影',
 'film': '电影', 'filme': '电影', 'films': '电影', 'filmes': '电影',
 'music': '音乐', 'música': '音乐', 'musica': '音乐',
 'musique': '音乐', 'musik': '音乐', 'musikk': '音乐',
 'mystery': '悬疑', 'misterio': '悬疑', 'mistero': '悬疑',
 'mysterium': '悬疑', 'nature': '自然', 'natura': '自然',
 'naturaleza': '自然', 'natureza': '自然', 'natur': '自然',
 'news': '新闻', 'noticias': '新闻', 'notícias': '新闻',
 'notizie': '新闻', 'nachrichten': '新闻', 'nyheder': '新闻',
 'nyheter': '新闻', 'reality': '真人秀', 'romantic': '浪漫',
 'romántica': '浪漫', 'romântico': '浪漫', 'romantici': '浪漫',
 'romantique': '浪漫', 'sci-fi': '科幻', 'science-fiction': '科幻',
 'science': '科学', 'ciencia': '科学', 'ciência': '科学',
 'sports': '体育', 'sport': '体育', 'deportes': '体育',
 'esportes': '体育', 'teen': '青少年', 'teens': '青少年',
 'thriller': '惊悚', 'travel': '旅游', 'viajes': '旅游',
 'viaggi': '旅游', 'viagens': '旅游', 'voyage': '旅游',
 'reisen': '旅游', 'resor': '旅游', 'rejser': '旅游',
 'war': '战争', 'guerra': '战争', 'krig': '战争',
 'western': '西部片', 'west': '西部', 'space': '太空',
 'espacio': '太空', 'espaço': '太空', 'espace': '太空',
 'spazio': '太空', 'weltraum': '太空', 'cars': '汽车',
 'motor': '汽车', 'autos': '汽车', 'coches': '汽车',
 'carros': '汽车', 'voitures': '汽车', 'biler': '汽车',
 'fishing': '钓鱼', 'pesca': '钓鱼', 'outdoor': '户外',
 'fashion': '时尚', 'moda': '时尚', 'style': '时尚',
 'estilo': '时尚', 'beauty': '美妆', 'health': '健康',
 'salud': '健康', 'saúde': '健康', 'santé': '健康',
 'culture': '文化', 'cultura': '文化', 'kultur': '文化',
 'education': '教育', 'educación': '教育', 'educação': '教育',
 'éducation': '教育', 'bildung': '教育', 'women': '女性',
 'mujeres': '女性', 'mulheres': '女性', 'femmes': '女性',
 'donne': '女性', 'frauen': '女性', 'kvinder': '女性',
 'club': '俱乐部', 'collection': '合集', 'top': '热门',
 'best': '精选', 'mejor': '最佳', 'melhor': '最佳',
 'meilleur': '最佳', 'beste': '最佳', 'bedste': '最佳',
 'live': '直播', 'shows': '节目', 'show': '节目',
 'program': '节目', 'programs': '节目', 'programa': '节目',
 'programas': '节目', 'programme': '节目', 'series': '剧集',
 'serie': '剧集', 'serien': '剧集', 'séries': '剧集',
 'sitcom': '情景喜剧', 'sitcoms': '情景喜剧',
 'telenovela': '电视剧', 'telenovelas': '电视剧',
 'novela': '电视剧', 'novelas': '电视剧', 'soap': '肥皂剧',
 'channel': '频道', 'tv': '电视', 'television': '电视台',
 'network': '电视网', 'international': '国际台', 'world': '环球',
 'mundo': '世界', 'monde': '世界', 'mondo': '世界', 'welt': '世界',
 'verden': '世界', 'världen': '世界', 'global': '环球',
 'national': '国家台', 'nacional': '国家台', 'nationale': '国家台',
 'nazionale': '国家台', 'regional': '地方台', 'local': '本地台',
 'prime': '黄金档', 'original': '原创', 'originals': '原创剧',
 'humor': '幽默', 'funny': '搞笑', 'gracioso': '搞笑',
 'divertido': '搞笑', 'drôle': '搞笑', 'lustig': '搞笑',
 'sjov': '搞笑', 'rolig': '搞笑', 'morsom': '搞笑',
 'jokes': '笑话', 'stand-up': '单口喜剧', 'cooking': '美食',
 'dance': '舞蹈', 'baile': '舞蹈', 'dança': '舞蹈', 'danse': '舞蹈',
 'rock': '摇滚', 'pop': '流行', 'jazz': '爵士', 'latin': '拉丁',
 'hip': '嘻哈', 'hop': '嘻哈', 'rap': '说唱', 'country': '乡村',
 'gospel': '福音', 'classical': '古典', 'opera': '歌剧',
 'soul': '灵魂乐', 'blues': '蓝调', 'reggae': '雷鬼',
 'electro': '电子', 'disco': '迪斯科', 'punk': '朋克',
 'metal': '金属', 'indie': '独立', 'folk': '民谣',
 'salsa': '萨尔萨', 'tango': '探戈', 'flamenco': '弗拉门戈',
 'ballet': '芭蕾', 'theatre': '戏剧', 'teatro': '戏剧',
 'théâtre': '戏剧', 'opera': '歌剧', 'musical': '音乐剧',
 'concert': '演唱会', 'concerts': '演唱会', 'concierto': '演唱会',
 'concerto': '演唱会', 'live': '直播', 'tour': '巡演',
 'festival': '音乐节', 'party': '派对', 'fiesta': '派对',
 'festa': '派对', 'fête': '派对', 'celebration': '庆典',
 'wedding': '婚礼', 'boda': '婚礼', 'casamento': '婚礼',
 'mariage': '婚礼', 'hochzeit': '婚礼', 'birthday': '生日',
 'cumpleaños': '生日', 'aniversário': '生日',
 'anniversaire': '生日', 'geburtstag': '生日',
 'holiday': '节日', 'holidays': '节日', 'vacation': '假期',
 'vacaciones': '假期', 'férias': '假期', 'vacances': '假期',
 'urlaub': '假期', 'ferie': '假期', 'semester': '假期',
 'summer': '夏季', 'verano': '夏季', 'verão': '夏季',
 'été': '夏季', 'estate': '夏季', 'sommer': '夏季',
 'winter': '冬季', 'invierno': '冬季', 'inverno': '冬季',
 'hiver': '冬季', 'inverno': '冬季', 'vinter': '冬季',
 'spring': '春季', 'primavera': '春季', 'printemps': '春季',
 'frühling': '春季', 'forår': '春季', 'vår': '春季',
 'autumn': '秋季', 'otoño': '秋季', 'outono': '秋季',
 'automne': '秋季', 'herbst': '秋季', 'efterår': '秋季',
 'høst': '秋季', 'night': '夜晚', 'noche': '夜晚', 'noite': '夜晚',
 'nuit': '夜晚', 'notte': '夜晚', 'nacht': '夜晚', 'nat': '夜晚',
 'natt': '夜晚', 'day': '白天', 'día': '白天', 'dia': '白天',
 'jour': '白天', 'giorno': '白天', 'tag': '白天', 'dag': '白天',
 'morning': '早晨', 'mañana': '早晨', 'manhã': '早晨',
 'matin': '早晨', 'mattina': '早晨', 'morgen': '早晨',
 'evening': '傍晚', 'tarde': '傍晚', 'noite': '夜晚',
 'soir': '傍晚', 'sera': '傍晚', 'abend': '傍晚', 'aften': '傍晚',
 'kväll': '傍晚', 'afternoon': '下午', 'tarde': '下午',
 'après-midi': '下午', 'pomeriggio': '下午',
 'nachmittag': '下午', 'eftermiddag': '下午',
 'ettermiddag': '下午', 'midnight': '午夜',
 'medianoche': '午夜', 'meia-noite': '午夜', 'minuit': '午夜',
 'mezzanotte': '午夜', 'mitternacht': '午夜', 'midnat': '午夜',
 'midnatt': '午夜',
}


def genre_translate(rest):
    """翻译 Pluto TV 后面的分类词, 返回中文(可含未译原词)或 None。"""
    low = ft.norm(rest)
    if low in PLUTO_PHRASES:
        return PLUTO_PHRASES[low]
    if low in ft.EXACT:
        return ft.EXACT[low]
    # 短语: 从左到右最长匹配
    out, i, hit = [], 0, False
    toks = rest.split(' ')
    while i < len(toks):
        matched = False
        for n in (4, 3, 2):
            if i + n <= len(toks):
                phrase = ' '.join(toks[i:i + n])
                cn = PLUTO_PHRASES.get(ft.norm(phrase))
                if cn:
                    out.append(cn)
                    i += n
                    matched, hit = True, True
                    break
        if matched:
            continue
        t = toks[i]
        cn = GENRE_WORDS.get(t.lower())
        if cn:
            out.append(cn)
            hit = True
        else:
            out.append(t)
        i += 1
    if not hit:
        return None
    res = ' '.join(out)
    # 去掉 "Cine X" 逐词翻成的 "电影 动作" 这种倒装: "电影 X" -> "X电影"
    m = re.match(r'^电影\s+(.+)$', res)
    if m and ft.has_cjk(m.group(1)):
        res = m.group(1) + '电影'
    return res


def translate_pluto(core, group):
    """返回 (中文显示名, 方式): pluto / exact / pattern / chinese / fallback。"""
    m = re.match(r'^Pluto TV\s+(.+)$', core, re.I)
    if m:
        rest = m.group(1).strip()
        cn = genre_translate(rest)
        if cn and ft.has_cjk(cn):
            return ft.finish(f'Pluto TV·{cn}', core), 'pluto'
        return ft.translate(core, group)
    m = re.match(r'^(.+?)\s+Pluto TV$', core, re.I)
    if m:
        stem = m.group(1).strip()
        cn, how = ft.translate(stem, group)
        if how in ('exact', 'pattern'):
            return ft.finish(cn, core), how
        return ft.translate(core, group)
    return ft.translate(core, group)


def main():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    out_lines = []
    stats = Counter()
    samples = []
    group_before = Counter()
    group_after = Counter()
    for line in lines:
        if not line.startswith('#EXTINF'):
            out_lines.append(line)
            continue
        attrs, disp = ft.split_extinf(line)
        gm = re.search(r'group-title="([^"]*)"', attrs)
        group = gm.group(1) if gm else ''
        group_before[group] += 1
        gcn = ft.GROUP_CN.get(group)
        if gcn and group != gcn:
            attrs = attrs.replace(f'group-title="{group}"', f'group-title="{gcn}"')
        group_after[gcn or group] += 1
        core, suffix = ft.strip_suffix(disp)
        new_core, how = translate_pluto(core, group)
        stats[how] += 1
        if len(samples) < 500:
            samples.append((group, disp, new_core + suffix, how))
        out_lines.append(f'{attrs},{new_core}{suffix}')
    open(DST, 'w', encoding='utf-8').write('\n'.join(out_lines) + '\n')
    total = sum(stats.values())
    translated = stats['exact'] + stats['pattern'] + stats['pluto']
    print(json.dumps({'total': total, **dict(stats)}, ensure_ascii=False))
    print(f"已翻译(exact+pattern+pluto): {translated}  "
          f"已是中文: {stats['chinese']}  回退(中文国家·原名): {stats['fallback']}")
    print(f"翻译覆盖率(出中文名): {(translated + stats['chinese']) / total * 100:.1f}%")
    print(f"显示名含中文: 见校验")
    print('\n--- 分组对照 ---')
    for g in sorted(group_before, key=lambda x: -group_before[x]):
        print(f'{g} ({group_before[g]}) -> {ft.GROUP_CN.get(g, g)}')
    print('\n--- 抽查对照(每种方式各取) ---')
    seen = Counter()
    for group, old, new, how in samples:
        if seen[how] < 8:
            seen[how] += 1
            print(f'[{how}][{group}] {old}  ->  {new}')
    print('\n--- 回退最多的原名 TOP20 ---')
    fb = Counter()
    for group, old, new, how in samples:
        if how == 'fallback':
            fb[old] += 1
    for n, c in fb.most_common(20):
        print(f'{c}  {n}')
    report = {
        'total': total, 'stats': dict(stats),
        'groups_before': dict(group_before), 'groups_after': dict(group_after),
        'samples': [{'group': g, 'old': o, 'new': n, 'how': h}
                    for g, o, n, h in samples],
    }
    open('translate-report.json', 'w', encoding='utf-8').write(
        json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
