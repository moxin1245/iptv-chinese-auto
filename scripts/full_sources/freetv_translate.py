# -*- coding: utf-8 -*-
"""Free-TV/IPTV playlist.m3u8 -> 中文版 playlist-chinese.m3u8
规则: 只改 #EXTINF 行逗号后的显示名 + group-title 属性;
tvg-name / tvg-id / tvg-logo / tvg-country / tvg-chno / URL / #EXTM3U 头全部原样保留.
输出格式: 中文名 (原名) —— 当中文名里已含原品牌拉丁词时不再重复加括号.
无法准确翻译的: 中文国家/分类·原名 (原名完整保留, 不瞎编).
"""
import re, json
from collections import Counter

SRC = 'playlist.m3u8'
DST = 'playlist-chinese.m3u8'

GROUP_CN = {
 'Albania':'阿尔巴尼亚','Andorra':'安道尔','Argentina':'阿根廷','Armenia':'亚美尼亚',
 'Australia':'澳大利亚','Austria':'奥地利','Azerbaijan':'阿塞拜疆','Belarus':'白俄罗斯',
 'Belgium':'比利时','Bosnia and Herzegovina':'波斯尼亚和黑塞哥维那','Brazil':'巴西',
 'Bulgaria':'保加利亚','Business':'财经','Canada':'加拿大','Chad':'乍得','Chile':'智利',
 'China':'中国','Costa Rica':'哥斯达黎加','Croatia':'克罗地亚','Cyprus':'塞浦路斯',
 'Czech Republic':'捷克','Denmark':'丹麦','Documentaries (AR)':'阿拉伯语纪录片',
 'Documentaries (EN)':'英文纪录片','Dominican Republic':'多米尼加','Egypt':'埃及',
 'Estonia':'爱沙尼亚','Faroe Islands':'法罗群岛','Finland':'芬兰','France':'法国',
 'Georgia':'格鲁吉亚','Germany':'德国','Greece':'希腊','Greenland':'格陵兰',
 'Hong Kong':'中国香港','Hungary':'匈牙利','Iceland':'冰岛','India':'印度',
 'Indonesia':'印度尼西亚','Iran':'伊朗','Iraq':'伊拉克','Ireland':'爱尔兰',
 'Israel':'以色列','Italy':'意大利','Kazakhstan':'哈萨克斯坦','Kenya':'肯尼亚',
 'Korea':'韩国','Kosovo':'科索沃','Latvia':'拉脱维亚','Lebanon':'黎巴嫩',
 'Lithuania':'立陶宛','Luxembourg':'卢森堡','Macau':'中国澳门','Malta':'马耳他',
 'Mexico':'墨西哥','Moldova':'摩尔多瓦','Monaco':'摩纳哥','Mongolia':'蒙古',
 'Montenegro':'黑山','Music (EN)':'英文音乐','Netherlands':'荷兰','News':'新闻',
 'News (AR)':'阿拉伯语新闻','News (ES)':'西班牙语新闻','Nigeria':'尼日利亚',
 'North Korea':'朝鲜','North Macedonia':'北马其顿','Norway':'挪威','Paraguay':'巴拉圭',
 'Peru':'秘鲁','Poland':'波兰','Portugal':'葡萄牙','Qatar':'卡塔尔','Romania':'罗马尼亚',
 'Russia':'俄罗斯','San Marino':'圣马力诺','Saudi Arabia':'沙特阿拉伯','Serbia':'塞尔维亚',
 'Slovakia':'斯洛伐克','Slovenia':'斯洛文尼亚','Somalia':'索马里','Spain':'西班牙',
 'Sweden':'瑞典','Switzerland':'瑞士','Taiwan':'中国台湾','Trinidad':'特立尼达',
 'Turkey':'土耳其','Turkmenistan':'土库曼斯坦','UK':'英国','USA':'美国',
 'Ukraine':'乌克兰','United Arab Emirates':'阿联酋','VOD Italy':'意大利点播',
 'VOD Movies (EN)':'英文电影点播','Venezuela':'委内瑞拉','Weather':'天气',
 '日本 / Japan':'日本',
}
# 分组属于"分类"而非国家(回退前缀用分类名, 不加"·"后的国家概念, 实际一样处理)
CAT_GROUPS = {'News','News (AR)','News (ES)','Business','Weather','Music (EN)',
              'Documentaries (AR)','Documentaries (EN)','VOD Italy','VOD Movies (EN)'}

COUNTRY_IN_PAREN = {'Poland':'波兰','United States':'美国','UK':'英国','USA':'美国',
 'Australia':'澳大利亚','Canada':'加拿大','France':'法国','Germany':'德国',
 'Spain':'西班牙','Italy':'意大利','India':'印度','Brazil':'巴西','Mexico':'墨西哥',
 'Catalunya':'加泰罗尼亚','Canarias':'加那利','Argentina':'阿根廷','Chile':'智利',
 'Portugal':'葡萄牙','Netherlands':'荷兰','Turkey':'土耳其','Russia':'俄罗斯',
 'Korea':'韩国','Japan':'日本','China':'中国','Taiwan':'台湾'}

LANG_CN = {'Hungarian':'匈牙利语','Greek':'希腊语','Romanian':'罗马尼亚语','Bulgarian':'保加利亚语',
 'Georgia':'格鲁吉亚语','Português':'葡萄牙语','Español':'西班牙语','Deutsch':'德语',
 'Français':'法语','Albania':'阿尔巴尼亚语','Arabic':'阿拉伯语','العربية':'阿拉伯语',
 'English':'英语','French':'法语','Spanish':'西班牙语','Russian':'俄语',
 'по-русски':'俄语','Pусский':'俄语','Русский':'俄语','Portuguese':'葡萄牙语',
 'German':'德语','Italian':'意大利语','Turkish':'土耳其语','Persian':'波斯语'}

# ---- 通用后缀词 -> 中文 (按语言, 仅用于可识别的品牌词干后) ----
SUFFIX_WORDS = [
 ('News', '新闻'), ('Noticias', '新闻'), ('Notizie', '新闻'), ('Nachrichten', '新闻'),
 ('Haber', '新闻'), ('Xəbər', '新闻'), ('Notícia', '新闻'), ('Noticias', '新闻'),
 ('Sports', '体育'), ('Sport', '体育'), ('Deportes', '体育'), ('Spor', '体育'),
 ('Movies', '电影'), ('Movie', '电影'), ('Cine', '电影'), ('Cinema', '电影'),
 ('Films', '电影'), ('Film', '电影'),
 ('Kids', '少儿'), ('Children', '少儿'), ('Junior', '少儿'),
 ('Music', '音乐'), ('Música', '音乐'), ('Musica', '音乐'), ('Müzik', '音乐'), ('Muzika', '音乐'),
 ('Documentary', '纪录片'), ('Documentaries', '纪录片'), ('Documentari', '纪录片'),
 ('Weather', '天气'), ('Comedy', '喜剧'), ('Commedia', '喜剧'),
 ('Drama', '剧集'), ('Drammatico', '剧情'), ('Action', '动作'), ('Horror', '恐怖'),
 ('Romance', '爱情'), ('Crime', '罪案'), ('Krimi', '罪案'),
 ('History', '历史'), ('Nature', '自然'), ('Food', '美食'), ('Travel', '旅游'),
 ('Fashion', '时尚'), ('Classics', '经典'), ('Classic', '经典'),
 ('Thriller', '惊悚'), ('Sci-Fi', '科幻'), ('Western', '西部片'), ('Fantastic', '奇幻'),
 ('Family', '家庭'), ('Lifestyle', '生活'), ('Home', '家居'), ('Garden', '园艺'),
 ('Health', '健康'), ('Education', '教育'), ('Culture', '文化'), ('Science', '科学'),
 ('Religion', '宗教'), ('Shopping', '购物'),
]

EXACT = {}
def add(d):
    for k, v in d.items():
        EXACT[k.lower()] = v

add({
 # ---- 国际/新闻 ----
 'cnn':'美国有线电视新闻网','bbc news':'BBC新闻','bbc one':'BBC第一台','bbc two':'BBC第二台',
 'bbc three':'BBC第三台','bbc four':'BBC第四台','bbc alba':'BBC阿尔巴盖尔语频道',
 'bbc scotland':'BBC苏格兰频道','bbc parliament':'BBC议会频道','bbc world service':'BBC环球广播',
 'bbc radio 1':'BBC第一电台','bbc radio 2':'BBC第二电台','bbc radio 3':'BBC第三电台',
 'bbc radio 4':'BBC第四电台','bbc radio 5 live':'BBC第五电台直播',
 'bbc radio 6 music':'BBC第六电台音乐','bbc radio 1xtra':'BBC 1Xtra电台',
 'bbc radio 4 extra':'BBC第四电台Extra','bbc radio 5 sports extra':'BBC第五电台体育Extra',
 'bbc asian network':'BBC亚洲网络电台','bbc food':'BBC美食频道','bbc home':'BBC家居频道',
 'bbc drama':'BBC剧集频道','bbc doctor who':'BBC神秘博士频道',
 'sky news':'天空新闻台','sky news arabia':'天空新闻阿拉伯语频道',
 'sky news (uk)':'天空新闻台（英国）','sky news now (au)':'天空新闻台（澳大利亚）',
 'sky news weather':'天空新闻天气频道','al jazeera':'半岛电视台',
 'al jazeera mubasher':'半岛电视台直播频道','al jazeera 2':'半岛电视台二台',
 'al jazeera العربية':'半岛电视台阿拉伯语频道','al arabiya':'阿拉伯电视台',
 'al arabiya business':'阿拉伯电视台财经频道','al arabiya العربية':'阿拉伯电视台阿拉伯语频道',
 'al hadath':'阿拉伯事件电视台','al hadath العربية':'阿拉伯事件电视台阿拉伯语频道',
 'al araby tv':'阿拉伯电视台','france 24':'法国24电视台','france 24 العربية':'法国24电视台阿拉伯语频道',
 'france 24 español':'法国24电视台西班牙语频道','euronews':'欧洲新闻台',
 'euronews hungarian':'欧洲新闻台匈牙利语频道','euronews greek':'欧洲新闻台希腊语频道',
 'euronews românia':'欧洲新闻台罗马尼亚语频道','euronews bulgaria':'欧洲新闻台保加利亚语频道',
 'euronews georgia':'欧洲新闻台格鲁吉亚语频道','euronews em português':'欧洲新闻台葡萄牙语频道',
 'euronews español':'欧洲新闻台西班牙语频道','euronews deutsch':'欧洲新闻台德语频道',
 'euronews français':'欧洲新闻台法语频道','euronews albania':'欧洲新闻台阿尔巴尼亚语频道',
 'euronews in diretta':'欧洲新闻台直播','dw':'德国之声','dw español':'德国之声西班牙语频道',
 'dw العربية':'德国之声阿拉伯语频道','trt world':'土耳其广播电视台环球频道',
 'rt':'今日俄罗斯','russia today':'今日俄罗斯','rt español':'今日俄罗斯西班牙语频道',
 'rt العربية':'今日俄罗斯阿拉伯语频道','rt documentary english':'今日俄罗斯纪录片英文频道',
 'rt д русский':'今日俄罗斯俄语频道','cgtn':'中国环球电视网','cgtn français':'中国环球电视网法语频道',
 'cgtn español':'中国环球电视网西班牙语频道','cgtn العربية':'中国环球电视网阿拉伯语频道',
 'cgtn pусский':'中国环球电视网俄语频道','cgtn documentary english':'中国环球电视网纪录片英文频道',
 'nhk world japan':'NHK环球电视台','nhk world japan':'NHK环球电视台',
 'wion':'印度WION新闻台','ndtv 24x7':'印度NDTV 24小时新闻台','india today':'印度今日电视台',
 'channel news asia':'亚洲新闻台','cbc news network':'加拿大广播公司新闻台',
 'abc news':'美国广播公司新闻台','abc news live':'美国广播公司新闻直播',
 'abc news (au)':'澳大利亚广播公司新闻台','cbs news':'哥伦比亚广播公司新闻台',
 'nbc news':'全国广播公司新闻台','nbc news now':'全国广播公司新闻直播',
 'cnbc':'美国消费者新闻与商业频道','cnbc europe':'CNBC欧洲台','cnbc indonesia':'CNBC印尼台',
 'cnbc mgl':'CNBC蒙古台','bloomberg tv':'彭博电视台','bloomberg television (us)':'彭博电视台（美国）',
 'bloomberg television (europe)':'彭博电视台（欧洲）','bloomberg tv+':'彭博电视台Plus',
 'bloomberg tv mongolia hd':'彭博电视台蒙古台','reuters':'路透电视台','reuters tv':'路透电视台',
 'the guardian':'卫报电视台','usa today':'今日美国电视台','scripps news':'斯克里普斯新闻台',
 'i24 news':'i24新闻台','sabc news':'南非广播公司新闻台','global news':'环球新闻台',
 'gb news':'英国GB新闻台','talktv':'英国TalkTV','tvc news':'尼日利亚TVC新闻台',
 'channels 24':'尼日利亚频道24台','africanews':'非洲新闻台','arirang world':'阿里郎环球电视台',
 'arirang':'阿里郎电视台','taiwan+':'台湾Plus','ticker news':'Ticker新闻台',
 'livenow from fox':'福克斯直播新闻','fox live now':'福克斯直播新闻',
 'fox weather':'福克斯天气频道','weathernation':'天气国家频道','accuweather now':'AccuWeather直播',
 'the weather network':'天气网络频道','cheddar news':'Cheddar新闻台','cheddar':'Cheddar电视台',
 'yahoo! finance':'雅虎财经','ausbiz':'澳大利亚商业电视台','moconomy':'Moconomy财经频道',
 'newsmax tv':'美国Newsmax电视台','newsmax polska':'波兰Newsmax电视台',
 'news central':'尼日利亚新闻中心台','news18 india':'印度News18频道',
 'cnn-news18':'印度CNN-News18频道','cnn prima news':'捷克CNN Prima新闻台',
 'cnn portugal':'葡萄牙CNN频道','antena 3 cnn':'罗马尼亚天线三台CNN频道',
 'franceinfo:':'法国新闻台franceinfo','lci':'法国LCI新闻台','bfm tv':'法国BFM电视台',
 'cnews':'法国CNews新闻台','sky tg24':'意大利天空TG24新闻台','tgcom 24':'意大利TGCOM 24新闻台',
 'rai news 24':'意大利国家电视新闻24台','tvn':'智利国家电视台','24 horas':'智利24小时新闻台',
 'meganoticias':'智利Mega新闻台','chilevisión noticias':'智利电视台新闻频道',
 'chilevisión deportes':'智利电视台体育频道','deportes13':'智利13体育频道',
 'mundo':'智利世界频道',
 # ---- 意大利 ----
 'rai 1':'意大利国家电视一台','rai 2':'意大利国家电视二台','rai 3':'意大利国家电视三台',
 'rai 4':'意大利国家电视四台','rai 5':'意大利国家电视五台','rai movie':'意大利国家电视电影台',
 'rai premium':'意大利国家电视精品台','rai gulp':'意大利国家电视少儿台',
 'rai yoyo':'意大利国家电视幼儿台','rai storia':'意大利国家电视历史台',
 'rai scuola':'意大利国家电视教育台','rai sport':'意大利国家电视体育台',
 'rete 4':'意大利四台','canale 5':'意大利五台','italia 1':'意大利一台','italia 2':'意大利二台',
 'la7':'意大利七台','la 5':'意大利La5频道','tv8':'意大利TV8频道','nove':'意大利九台',
 '20 mediaset':'Mediaset二十台','iris':'意大利Iris频道','cielo':'意大利天空频道',
 '27 twentyseven':'意大利27台','tv 2000':'意大利TV2000频道','la7 cinema':'意大利七台电影频道',
 'real time':'意大利实时频道','qvc':'QVC购物频道','qvc uk':'英国QVC购物频道',
 'qvc beauty':'英国QVC美妆频道','qvc extra':'英国QVC Extra频道','qvc style':'英国QVC时尚频道',
 'food network':'美食频道','cine34':'意大利电影34台','focus':'意大利焦点频道',
 'rtl 102.5':'意大利RTL 102.5电台电视','discovery channel':'探索频道',
 'giallo':'意大利Giallo频道','top crime':'意大利罪案频道','boing':'Boing少儿频道',
 'cartoonito':'卡通尼托少儿频道','super!':'意大利Super少儿频道','dmax':'DMAX频道',
 'mediaset extra':'Mediaset Extra频道','hgtv – home & garden tv':'HGTV家居园艺频道',
 'turbo':'意大利Turbo频道','sportitalia plus':'意大利体育Plus','sportitalia live24':'意大利体育直播24',
 'travel tv':'旅游电视台','donna tv':'意大利女性频道','supertennis':'意大利超级网球频道',
 'alma tv':'意大利Alma电视台','radio 105 tv':'意大利105电台电视','r101 tv':'意大利R101电台电视',
 'canale europa':'欧洲频道','fashion tv':'时尚电视台','fuel tv':'FUEL电视台',
 'teletubbies':'天线宝宝','ducktv':'小鸭电视台','supertoons tv':'超级卡通电视台',
 'planeta junior':'行星少儿频道','mondo tv kids':'Mondo少儿电视台','vevo pop':'Vevo流行音乐台',
 'radio italia trend':'意大利广播趋势频道','clubbing tv':'Clubbing音乐频道',
 'deluxe lounge hd':'Deluxe休闲高清频道','trace latina':'Trace拉丁音乐台',
 'trace urban':'Trace都市音乐台','full moon':'满月频道','cinema segreto':'意大利秘密电影频道',
 'bizzarro movies':'意大利Bizzarro电影频道','failarmy':'FailArmy搞笑频道',
 'the pet collective':'宠物合集频道','people are awesome':'People Are Awesome频道',
 'yamato animation':'大和动画频道','televisa telenovelas':'Televisa电视剧频道',
 'humanity documentari':'人类纪录片频道','the boat show':'游艇展频道',
 'motor1tv':'Motor1汽车电视台','italian fishing tv':'意大利钓鱼电视台',
 'sportoutdoor.tv':'户外运动电视台','shorts':'短片频道','sofy.tv':'Sofy电视台',
 'risate all\'italiana':'意大利喜剧频道','grande fratello vip regia 1':'意大利老大哥VIP导播一台',
 'grande fratello vip regia 2':'意大利老大哥VIP导播二台',
 "grande fratello vip regia un'ora fa":'意大利老大哥VIP一小时前回放',
 'stories – rakuten tv':'乐天电视·故事','classico – rakuten tv':'乐天电视·经典',
 'thriller – rakuten tv':'乐天电视·惊悚','commedia – rakuten tv':'乐天电视·喜剧',
 'documentari – rakuten tv':'乐天电视·纪录片','family – rakuten tv':'乐天电视·家庭',
 'romance – rakuten tv':'乐天电视·爱情','film top – rakuten tv':'乐天电视·热门电影',
 'drammatico – rakuten tv':'乐天电视·剧情','film d\'azione – rakuten tv':'乐天电视·动作片',
 # ---- 英国 ----
 'itv 1':'英国独立电视一台','itv 2':'英国独立电视二台','itv 3':'英国独立电视三台',
 'itv 4':'英国独立电视四台','stv':'苏格兰电视台','s4c':'威尔士S4C频道',
 'channel 5':'英国五台','cbbc':'英国CBBC少儿频道','cbeebies':'英国CBeebies幼儿频道',
 'tjc':'英国TJC珠宝频道','great! movies':'Great!电影频道','gemstv':'GemsTV珠宝频道',
 'great! romance':'Great!爱情频道','blaze':'Blaze频道','tbn uk':'英国TBN电视台',
 'true crime':'真实罪案频道','jewellery maker':'珠宝制作频道','hobby maker':'手工制作频道',
 'talking pictures tv':'怀旧电影频道','together tv':'Together电视台','pop':'英国Pop少儿频道',
 'now 70s':'Now 70年代金曲','now 70\'s':'Now 70年代金曲','now 80s':'Now 80年代金曲',
 'now 80\'s':'Now 80年代金曲','now rock':'Now摇滚频道',
 # ---- 西班牙 ----
 'la 1':'西班牙电视一台','la 2':'西班牙电视二台','24h':'西班牙电视24小时新闻台',
 'tdp':'西班牙体育频道','clan':'西班牙Clan少儿频道',
 'tve internacional europe-asia':'西班牙电视国际台（欧亚）','atreseries':'Atreseries剧集频道',
 'divinity':'Divinity女性频道','energy':'Energy频道','be mad':'Be Mad频道',
 'paramount network':'派拉蒙电视网','rne para todos':'西班牙国家广播电台电视',
 'el país':'西班牙国家报电视台','negocios':'西班牙商业频道','squirrel':'Squirrel频道',
 'bom cine':'BOM电影频道','antena 3':'西班牙天线三台','cuatro':'西班牙四台',
 'telecinco':'西班牙五台','la sexta':'西班牙六台','neox':'Neox青年频道',
 'mega':'西班牙Mega频道','fdf':'西班牙FDF频道','telemadrid':'马德里电视台',
 'la otra':'马德里La Otra频道','canal sur andalucía':'安达卢西亚运河电视台',
 'la 8 mediterráneo':'地中海八台','televisión canaria':'加那利电视台',
 'ib3 global':'巴利阿里IB3环球台','canal extremadura':'埃斯特雷马杜拉电视台',
 'aragón tv':'阿拉贡电视台','etb1':'巴斯克电视一台','etb2':'巴斯克电视二台',
 'tv3cat':'加泰罗尼亚TV3','3/24':'加泰罗尼亚3/24新闻台','sx3':'加泰罗尼亚SX3少儿频道',
 'el 33':'加泰罗尼亚33台','esport3':'加泰罗尼亚体育三台','à punt tv':'瓦伦西亚À Punt电视台',
 '7 región de murcia':'穆尔西亚七台','canal 4 tenerife':'特内里费四台',
 'la 1 (catalunya)':'西班牙电视一台（加泰罗尼亚）','la 1 (canarias)':'西班牙电视一台（加那利）',
 'la 2 (catalunya)':'西班牙电视二台（加泰罗尼亚）','la 2 (canarias)':'西班牙电视二台（加那利）',
 'euronews español':'欧洲新闻台西班牙语频道','rtve 24h':'西班牙广播电视台24小时频道',
 'el trece':'阿根廷十三台','el nueve':'阿根廷九台','telefe':'阿根廷Telefe电视台',
 'américa':'阿根廷美洲电视台','c5n':'阿根廷C5N新闻台','a24':'阿根廷A24新闻台',
 'tn todo noticias':'阿根廷TN新闻台','televisión pública':'阿根廷公共电视台',
 'encuentro':'阿根廷相遇频道','pakapaka':'阿根廷Pakapaka少儿频道','cine.ar':'阿根廷电影频道',
 'tec tv':'阿根廷科技电视台','deportv':'阿根廷体育电视台','canal 26':'阿根廷26台',
 'crónica tv':'阿根廷纪事电视台','ln+':'阿根廷国家报Plus频道','net tv':'阿根廷Net电视台',
 'tv universidad':'阿根廷大学电视台','barricada tv':'阿根廷街垒电视台',
 'urbana tevé':'阿根廷城市电视台','comarca tv':'阿根廷地区电视台','aunar':'阿根廷Aunar频道',
 'el destape':'阿根廷El Destape频道','+perfil':'阿根廷Perfil Plus频道','telemax':'阿根廷Telemax频道',
 'argentina 12':'阿根廷12台','canal 13':'智利13台','chilevisión':'智利电视台',
 'tv chile':'智利电视台国际频道','tvn 3':'智利国家电视三台','ntv':'智利NTV频道',
 'ucv televisión':'智利UCV电视台','tv+':'智利TV+频道','uchile tv':'智利大学电视台',
 'el pingüino tv':'智利企鹅电视台','solotv':'智利SoloTV频道','bio bio tv':'智利Bio Bio电视台',
 't13 en vivo':'智利13台直播','13 entretención':'智利13台娱乐频道','13 cultura':'智利13台文化频道',
 '13 prime':'智利13台Prime频道','13 kids':'智利13台少儿频道','13 realities':'智利13台真人秀频道',
 '13 teleseries':'智利13台电视剧频道','mega 2':'智利Mega二台',
 # ---- 法国 ----
 'arte':'德法公共文化电视台','lcp':'法国议会频道','public sénat':'法国参议院公共频道',
 'tv5 monde info':'TV5世界资讯台','tv5 monde fbs':'TV5世界台','tv5 monde europe':'TV5世界欧洲台',
 'tv5 monde':'TV5世界台','gulli':'法国Gulli少儿频道','6ter':'法国6ter频道',
 'm6':'法国M6电视台','w9':'法国W9频道','cstar':'法国CStar音乐频道','tf1':'法国一台',
 'france 3':'法国三台','france 4':'法国四台','france 5':'法国五台','tmc':'法国TMC频道',
 'tfx':'法国TFX频道',"l'équipe":'法国队报电视台','france inter':'法国国际广播电台电视',
 'rmc life (ex-chérie 25)':'RMC生活频道','tv mulhouse':'法国米卢斯电视台',
 'tv alsace':'法国阿尔萨斯电视台','handicap tv':'法国残障电视台','air connect tv':'法国Air Connect电视台',
 'arte belgique':'比利时Arte频道','la une':'比利时一台','tipik':'比利时Tipik频道',
 'la trois':'比利时三台','ln24':'比利时LN24新闻台','bx1':'比利时BX1频道',
 'een':'比利时EEN频道','bruzz':'比利时Bruzz频道','rtl-be':'比利时RTL频道',
 # ---- 德国/奥地利/瑞士 ----
 'das erste':'德国第一电视台','zdf':'德国电视二台','3sat':'德国3sat文化台',
 'ard alpha':'德国ARD Alpha教育台','deluxe music':'Deluxe音乐台',
 'deluxe music dance by kontor':'Deluxe舞曲音乐台','deluxe music rap':'Deluxe说唱音乐台',
 'schlager deluxe':'Deluxe金曲音乐台','kika':'德国KiKa少儿频道','one':'德国ONE频道',
 'phoenix':'德国凤凰资讯台','tagesschau24':'德国每日新闻24台','welt':'德国世界电视台',
 'zdfinfo':'德国电视二台资讯频道','zdfneo':'德国电视二台Neo频道',
 'br nord':'巴伐利亚广播电视台（北）','br süd':'巴伐利亚广播电视台（南）',
 'hr':'黑森广播电视台','mdr sachsen':'中德广播电视台（萨克森）',
 'mdr sachsen-anhalt':'中德广播电视台（萨克森-安哈尔特）','mdr thüringen':'中德广播电视台（图林根）',
 'ndr hamburg':'北德广播电视台（汉堡）','ndr mecklenburg-vorpommern':'北德广播电视台（梅前州）',
 'ndr niedersachsen':'北德广播电视台（下萨克森）','ndr schleswig-holstein':'北德广播电视台（石荷州）',
 'radio bremen':'不来梅广播电视台','rbb berlin':'柏林勃兰登堡广播电视台（柏林）',
 'rbb brandenburg':'柏林勃兰登堡广播电视台（勃兰登堡）','sr':'萨尔广播电视台',
 'swr baden-württemberg':'西南广播电视台（巴符州）','swr rheinland-pfalz':'西南广播电视台（莱法州）',
 'wdr':'西德广播电视台','ndr international':'北德广播国际台','orf iii':'奥地利ORF三台',
 'servus tv':'奥地利Servus电视台','oe24':'奥地利oe24新闻台','w24':'奥地利W24频道',
 'p3tv':'奥地利P3TV频道','rtv':'奥地利RTV频道','rts':'奥地利RTS频道',
 'tirol tv':'奥地利蒂罗尔电视台','r9':'奥地利R9频道',
 # ---- 俄罗斯/白俄罗斯/乌克兰 ----
 'первый канал':'俄罗斯第一频道','россия 1':'俄罗斯一台','матч тв':'俄罗斯Match体育台',
 'нтв':'俄罗斯NTV电视台','пятый канал':'俄罗斯第五频道','россия-культура':'俄罗斯文化频道',
 'россия-24':'俄罗斯24新闻台','карусель':'俄罗斯旋转木马少儿频道','отр':'俄罗斯公共电视台',
 'тв центр':'俄罗斯电视中心台','рен тв':'俄罗斯Ren电视台','спас':'俄罗斯救世主频道',
 'стс':'俄罗斯STS电视台','домашний':'俄罗斯家庭频道','тв-3':'俄罗斯TV-3频道',
 'пятница!':'俄罗斯星期五频道','звезда':'俄罗斯红星电视台','мир':'俄罗斯和平电视台',
 'тнт':'俄罗斯TNT电视台','муз-тв':'俄罗斯音乐电视台','рбк':'俄罗斯RBC商业频道',
 'euronews по-русски':'欧洲新闻台俄语频道','ртр-планета':'俄罗斯RTR行星频道',
 'че':'俄罗斯Che频道','ю':'俄罗斯Yu频道','матч! планета':'俄罗斯Match行星体育台',
 'соловьёв live':'索洛维约夫直播','смотрим: мелодрамы':'俄罗斯看电视：情节剧',
 'смотрим: тайны':'俄罗斯看电视：谜团','смотрим: честный детектив':'俄罗斯看电视：诚实侦探',
 '360 новости':'360新闻台','вести фм':'俄罗斯消息FM','север':'俄罗斯北方频道',
 'министерство идей':'俄罗斯创意部频道','небеса тв7':'俄罗斯天堂TV7',
 'москва 24':'莫斯科24台','крым 24':'克里米亚24台','кубань 24':'库班24台',
 'катунь 24':'卡通24台','луганск 24':'卢甘斯克24台','нижний новгород 24':'下诺夫哥罗德24台',
 'самара 24':'萨马拉24台','саратов 24':'萨拉托夫24台','сибирь 24':'西伯利亚24台',
 'тольятти 24':'陶里亚蒂24台','урал 24':'乌拉尔24台','якутия 24':'雅库特24台',
 'башкортостан 24':'巴什科尔托斯坦24台','белгород 24':'别尔哥罗德24台',
 'волгоград 24':'伏尔加格勒24台','арктика 24':'北极24台','архыз 24':'阿尔赫兹24台',
 'астрахан 24':'阿斯特拉罕24台','ветта 24':'韦塔24台','запад 24':'西部24台',
 'мир белогорья':'俄罗斯别尔哥罗德世界频道',
 'первый информацыйнный':'白俄罗斯第一资讯频道','беларусь 1':'白俄罗斯一台',
 'беларусь 2':'白俄罗斯二台','беларусь 3':'白俄罗斯三台','онт':'白俄罗斯ONT电视台',
 'беларусь 5':'白俄罗斯五台','ств':'白俄罗斯STV电视台','беларусь 24':'白俄罗斯24台',
 'беларусь 5 интернет':'白俄罗斯五台网络频道','беларусь 4 vitebsk':'白俄罗斯四台（维捷布斯克）',
 'pershyi':'乌克兰第一频道','1+1 ukraina':'乌克兰1+1频道',
 'suspilne kultura':'乌克兰公共电视文化频道','suspilne sport':'乌克兰公共电视体育频道',
 'ictv2':'乌克兰ICTV2频道','ictv serialy':'乌克兰ICTV剧集频道','inter':'乌克兰Inter电视台',
 'novyi kanal':'乌克兰新频道','tet':'乌克兰TET电视台','2+2':'乌克兰2+2频道',
 'm1':'乌克兰M1音乐频道','m2':'乌克兰M2音乐频道','ntn':'乌克兰NTN电视台',
 'плюсплюс':'乌克兰PlusPlus少儿频道','k1':'乌克兰K1频道','xsport':'乌克兰XSport体育频道',
 'enter-film':'乌克兰Enter电影频道','піксель tv':'乌克兰像素电视台','5 kanal':'乌克兰五台',
 'freeдom':'乌克兰自由电视台','24 kanal':'乌克兰24频道','дім':'乌克兰家园频道',
 'дніпро tv':'第聂伯罗电视台','київ 24':'基辅24台','армія тб':'乌克兰军队电视台',
 'суспільне київ':'乌克兰公共电视基辅频道','суспільне дніпро':'乌克兰公共电视第聂伯罗频道',
 'суспільне житомир':'乌克兰公共电视日托米尔频道','суспільне одеса':'乌克兰公共电视敖德萨频道',
 'суспільне суми':'乌克兰公共电视苏梅频道','суспільне хмельницький':'乌克兰公共电视赫梅利尼茨基频道',
 'суспільне чернівці':'乌克兰公共电视切尔诺夫策频道',
 'суспільне kropyvnytskyi':'乌克兰公共电视克罗皮夫尼茨基频道',
 'суспільне луцьк':'乌克兰公共电视卢茨克频道','суспільне крим':'乌克兰公共电视克里米亚频道',
 'суспільне тернопіль':'乌克兰公共电视捷尔诺波尔频道',
 'суспільне чернігів':'乌克兰公共电视切尔尼戈夫频道','гіт':'乌克兰GIT频道',
 'telekanal rai':'乌克兰RAI频道','тернопіль 1':'捷尔诺波尔一台','ck 1':'乌克兰CK1频道',
 'pervyy gorodskoy odessa':'敖德萨第一城市频道','itv':'乌克兰ITV','ntk tv':'乌克兰NTK电视台',
 'tva':'乌克兰TVA电视台','tv7+':'乌克兰TV7+频道',
 # ---- 日本 ----
 'nhk総合 (東京)':'NHK综合频道（东京）','日本テレビ':'日本电视台','テレビ朝日':'朝日电视台',
 'tbsテレビ':'TBS电视台','テレビ東京':'东京电视台','フジテレビ':'富士电视台',
 'wowowライブ':'WOWOW直播频道','アニマックス':'Animax动画频道',
 'j sports 1':'J SPORTS体育一台','j sports 2':'J SPORTS体育二台',
 'j sports 3':'J SPORTS体育三台','j sports 4':'J SPORTS体育四台',
 'ショップチャンネル':'日本购物频道','gstv':'日本GSTV宝石频道',
 'ウェザーニュースlive':'日本天气新闻直播','tokyo mx チャンネル':'东京MX频道',
 '日テレnews':'日本电视台新闻频道','fnnプライムオンライン':'FNN Prime在线频道',
 'mbsニュース':'每日放送新闻频道',
 # ---- 韩国 ----
 'kbs 1tv':'韩国KBS第一电视台','ebs 1':'韩国EBS教育一台','ebs 2':'韩国EBS教育二台',
 'mbc tv':'韩国MBC电视台','sbs tv':'韩国SBS电视台','knn tv':'韩国KNN电视台',
 'kbc tv':'韩国KBC电视台','tjb tv':'韩国TJB电视台','ubc tv':'韩国UBC电视台',
 'jtv tv':'韩国JTV电视台','cjb tv':'韩国CJB电视台','g1 tv':'韩国G1电视台',
 'jibs tv':'韩国JIBS电视台','obs tv':'韩国OBS电视台','ebs kids':'韩国EBS少儿频道',
 'ebs plus 1':'韩国EBS Plus一台','ebs plus 2':'韩国EBS Plus二台','ebs english':'韩国EBS英语频道',
 'kbs world':'KBS环球电视台','kbs korea':'KBS韩国频道','all the k-pop':'韩国K-Pop频道',
 # ---- 印度 ----
 'ndtv india':'印度NDTV频道','abp news':'印度ABP新闻台','abp ananda':'印度ABP Ananda频道',
 'dd national':'印度DD国家频道','dd news':'印度DD新闻台','dd india':'印度DD印度频道',
 'dd bharati':'印度DD Bharati频道','dd kisan':'印度DD农民频道','dd urdu':'印度DD乌尔都语频道',
 'aaj tak':'印度Aaj Tak新闻台','india tv':'印度电视台','tv9 bharatvarsh':'印度TV9 Bharatvarsh新闻台',
 'tv9 kannada':'印度TV9卡纳达语频道','tv9 telugu':'印度TV9泰卢固语频道',
 'tv9 marathi':'印度TV9马拉地语频道','republic bharat':'印度共和Bharat频道',
 'ndtv profit':'印度NDTV财经频道','asianet news':'印度亚洲网新闻台',
 'asianet suvarna news':'印度亚洲网Suvarna新闻台','asianet news telugu':'印度亚洲网泰卢固语新闻台',
 'news18 kannada':'印度News18卡纳达语频道','news18 telugu':'印度News18泰卢固语频道',
 'news18 marathi':'印度News18马拉地语频道','news18 lokmat':'印度News18 Lokmat频道',
 'news18 up uttarakhand':'印度News18北方邦频道','abp majha':'印度ABP Majha频道',
 'abp ganga':'印度ABP恒河频道','mirror now':'印度Mirror Now新闻台','zee news':'印度ZEE新闻台',
 'news24':'印度News24频道','good news today':'印度好消息今日频道',
 # ---- 中东/阿联酋/沙特/卡塔尔/埃及/黎巴嫩 ----
 'cartoon network arabic':'卡通频道阿拉伯语版','mbc 1':'MBC一台','mbc 2':'MBC二台',
 'mbc 3':'MBC三台','mbc 4':'MBC四台','mbc 5':'MBC五台','mbc action':'MBC动作频道',
 'mbc bollywood':'MBC宝莱坞频道','mbc drama':'MBC剧集频道','mbc max':'MBC Max电影频道',
 'mbc persia':'MBC波斯语频道','mbc masr 1':'MBC埃及一台','mbc masr 2':'MBC埃及二台',
 'wanasah':'Wanasah音乐频道','baynounah tv':'阿联酋Baynounah电视台','ajman tv':'阿治曼电视台',
 'al aan tv':'Al Aan电视台','abu dhabi tv':'阿布扎比电视台','abu dhabi sports 1':'阿布扎比体育一台',
 'abu dhabi sports 2':'阿布扎比体育二台','national geographic abu dhabi':'国家地理阿布扎比频道',
 'dubai tv':'迪拜电视台','dubai one':'迪拜一台','dubai sports 1':'迪拜体育一台',
 'dubai sports 2':'迪拜体育二台','dubai sports 3':'迪拜体育三台',
 'dubai racing 1':'迪拜赛马一台','dubai racing 2':'迪拜赛马二台','dubai racing 3':'迪拜赛马三台',
 'dubai zaman':'迪拜时光频道','sama dubai':'迪拜萨玛频道','noor dubai':'迪拜努尔频道',
 'sharjah tv':'沙迦电视台','sharjah sports':'沙迦体育频道','al wousta':'Al Wousta频道',
 'al saudiya':'沙特电视台','sbc saudi arabia':'沙特SBC电视台','thikrayat':'沙特回忆频道',
 'al ekhbariya':'沙特新闻频道','al saudiya alaan':'沙特直播频道',
 'al quran al kareem tv':'沙特古兰经频道','al sunnah al nabawiyah tv':'沙特圣训频道',
 'rotana cinema ksa':'Rotana电影频道（沙特）','rotana comedy':'Rotana喜剧频道',
 'rotana khalijia':'Rotana海湾频道','rotana drama':'Rotana剧集频道',
 'rotana classic':'Rotana经典频道','rotana ciip':'Rotana Ciip频道',
 'rotana music':'Rotana音乐频道','rotana cinema':'Rotana电影频道',
 'qatar television':'卡塔尔电视台','qatar television 2':'卡塔尔电视二台',
 'qatar television the holy quran':'卡塔尔电视台古兰经频道','al rayyan':'卡塔尔Al Rayyan频道',
 'al rayyan old tv':'卡塔尔Al Rayyan怀旧频道','alkass one':'卡塔尔Alkass体育一台',
 'alkass two':'卡塔尔Alkass体育二台','alkass three':'卡塔尔Alkass体育三台',
 'alkass four':'卡塔尔Alkass体育四台','mtv lebanon':'黎巴嫩MTV','tele liban':'黎巴嫩电视台',
 'al manar':'黎巴嫩灯塔电视台','al mayadeen':'黎巴嫩广场电视台',
 'voice of lebanon':'黎巴嫩之声','noursat':'黎巴嫩Noursat电视台',
 'noursat english':'黎巴嫩Noursat英语频道','al ghad tv':'明日电视台','al ghad plus':'明日电视台Plus',
 'al qahera news':'开罗新闻台','alhayat tv':'生活电视台','coptic tv':'科普特电视台',
 'huda tv':'Huda电视台','koogi tv':'Koogi少儿频道','aghapy tv':'Aghapy电视台',
 'watan tv':'祖国电视台','aliman tv':'Aliman电视台','al ittihad':'Al Ittihad频道',
 'charitytv':'慈善电视台','falestinona channel':'巴勒斯坦频道','alwifak news tv':'Alwifak新闻台',
 'arabica tv':'Arabica电视台','nour al koddas':'Nour Al Koddas频道','nour al sharq':'Nour Al Sharq频道',
 'al-alam news network':'伊朗Al-Alam新闻台','press tv':'伊朗Press TV',
 'press tv french':'伊朗Press TV法语频道','iranpress':'伊朗IranPress频道',
 # ---- 伊朗 ----
 'irib tv1':'伊朗IRIB一台','irib tv2':'伊朗IRIB二台','irib tv3':'伊朗IRIB三台',
 'irib tv4':'伊朗IRIB四台','irib tv5/tehran tv':'伊朗IRIB五台/德黑兰电视台',
 'irinn':'伊朗IRINN新闻台','irib amoozesh':'伊朗IRIB教育台','irib quran':'伊朗IRIB古兰经频道',
 'irib mostanad':'伊朗IRIB纪录片频道','irib namayesh':'伊朗IRIB电影频道',
 'irib ofogh':'伊朗IRIB地平线频道','irib varzesh':'伊朗IRIB体育频道',
 'irib pooya & nahal':'伊朗IRIB少儿频道','irib salamat':'伊朗IRIB健康频道',
 'irib nasim':'伊朗IRIB微风频道','irib omid':'伊朗IRIB希望频道','irib tamasha':'伊朗IRIB综艺频道',
 'ifilm':'伊朗iFilm频道','ifilm 2':'伊朗iFilm二台','ifilm arabic':'伊朗iFilm阿拉伯语频道',
 'ifilm english':'伊朗iFilm英语频道','irib uhd-hdr':'伊朗IRIB超高清频道',
 # ---- 土耳其/希腊/罗马尼亚/葡萄牙/荷兰/北欧 ----
 'trt 1':'土耳其广播电视一台','trt 2':'土耳其广播电视二台','trt haber':'土耳其广播电视新闻台',
 'trt spor':'土耳其广播电视体育台','trt spor 2':'土耳其广播电视体育二台',
 'trt çocuk':'土耳其广播电视少儿台','trt müzik':'土耳其广播电视音乐台',
 'trt belgesel':'土耳其广播电视纪录片台','trt avaz':'土耳其广播电视Avaz台',
 'trt kurdî':'土耳其广播电视库尔德语台','trt arabi':'土耳其广播电视阿拉伯语台',
 'trt türk':'土耳其广播电视突厥语台','trt eba ilkokul':'土耳其广播电视EBA小学频道',
 'trt eba ortaokul':'土耳其广播电视EBA初中频道','trt eba lise':'土耳其广播电视EBA高中频道',
 'ert 1':'希腊ERT一台','ert 2':'希腊ERT二台','ert 3':'希腊ERT三台','ert news':'希腊ERT新闻台',
 'ert cosmos':'希腊ERT世界频道','ert sports 1':'希腊ERT体育一台','ert sports 2':'希腊ERT体育二台',
 'ert sports 3':'希腊ERT体育三台','ert sports 4':'希腊ERT体育四台','ert kids':'希腊ERT少儿频道',
 'vouli tv':'希腊议会电视台','rik sat':'塞浦路斯RIK卫星频道','mega news':'希腊Mega新闻台',
 'ant1':'希腊ANT1电视台','star':'希腊Star频道','star international':'希腊Star国际频道',
 'alphatv':'希腊Alpha电视台','skai tv':'希腊Skai电视台','open tv':'希腊Open电视台',
 'mak tv':'希腊MAK电视台','action24':'希腊Action24频道','alert':'希腊Alert频道',
 'blue sky':'希腊蓝天频道','high tv':'希腊High电视台','kontra':'希腊Kontra频道',
 'mad':'希腊Mad音乐台','naftemporiki tv':'希腊商报电视台','one channel':'希腊One频道',
 'tvr 1':'罗马尼亚TVR一台','tvr 2':'罗马尼亚TVR二台','tvr 3':'罗马尼亚TVR三台',
 'tvr info':'罗马尼亚TVR资讯台','tvr international':'罗马尼亚TVR国际台',
 'pro tv':'罗马尼亚Pro电视台','românia tv':'罗马尼亚电视台','telestar1':'罗马尼亚Telestar1频道',
 'tvr cluj':'罗马尼亚TVR克卢日频道','tvr craiova':'罗马尼亚TVR克拉约瓦频道',
 'tvr iași':'罗马尼亚TVR雅西频道','tvr timișoara':'罗马尼亚TVR蒂米什瓦拉频道',
 'tvr tîrgu-mureș':'罗马尼亚TVR特尔古穆列什频道',
 'rtp1':'葡萄牙RTP一台','rtp2':'葡萄牙RTP二台','rtp3':'葡萄牙RTP三台','sic':'葡萄牙SIC电视台',
 'tvi':'葡萄牙TVI电视台','rtp açores':'葡萄牙RTP亚速尔频道','rtp madeira':'葡萄牙RTP马德拉频道',
 'rtp notícias':'葡萄牙RTP新闻频道','rtp memória':'葡萄牙RTP回忆频道','rtp mundo':'葡萄牙RTP世界频道',
 'porto canal':'葡萄牙波尔图频道','adtv':'葡萄牙ADtv频道','rtp áfrica':'葡萄牙RTP非洲频道',
 'yle tv1':'芬兰Yle一台','yle tv2':'芬兰Yle二台','mtv3':'芬兰MTV3频道','nelonen':'芬兰Nelonen频道',
 'yle teema fem':'芬兰Yle文化频道','mtv sub':'芬兰MTV Sub频道','tv5 finland':'芬兰TV5频道',
 'liv':'芬兰Liv频道','jim':'芬兰Jim频道','kutonen':'芬兰Kutonen频道',
 'tlc finland':'芬兰TLC频道','star channel finland':'芬兰星空频道','mtv ava':'芬兰MTV Ava频道',
 'hero':'芬兰Hero频道','frii':'芬兰Frii频道','alfa':'芬兰Alfa频道',
 'national geographic finland':'芬兰国家地理频道','viaplay tv':'芬兰Viaplay电视台',
 'onnitv':'芬兰OnniTV频道','taivas tv7':'芬兰天空TV7','himlen tv7':'芬兰Himlen TV7',
 'mtv uutiset live':'芬兰MTV新闻直播','nopola news':'芬兰Nopola新闻台','ylex studio live':'芬兰YleX直播',
 'svt 1':'瑞典SVT一台','svt 2':'瑞典SVT二台','svt 24':'瑞典SVT 24频道',
 'kunskapskanalen':'瑞典知识频道','expressen tv':'瑞典快报电视台','kanal 10 sverige':'瑞典十台',
 'di tv':'瑞典Di电视台','mrt1':'北马其顿MRT一台','mrt2':'北马其顿MRT二台',
 'mrt sobraniski kanal':'北马其顿MRT议会频道','mrt3':'北马其顿MRT三台','mrt4':'北马其顿MRT四台',
 'mrt5':'北马其顿MRT五台','kanal 5':'北马其顿五台','alsat m':'北马其顿Alsat M频道',
 'sitel':'北马其顿Sitel频道','mrt sat':'北马其顿MRT卫星频道','mrt 2 sat':'北马其顿MRT二台卫星频道',
 'tv 21':'北马其顿TV21频道','cool tv':'北马其顿Cool电视台','folk tv':'北马其顿民俗电视台',
 'jazz tv':'北马其顿爵士电视台','love tv':'北马其顿爱情电视台','rock tv':'北马其顿摇滚电视台',
 'sky folk':'北马其顿天空民俗频道','folk club tv':'北马其顿民俗俱乐部频道',
 'hrt 1':'克罗地亚HRT一台','hrt 2':'克罗地亚HRT二台','hrt 3':'克罗地亚HRT三台',
 'hrt 4':'克罗地亚HRT四台','rtl':'克罗地亚RTL电视台','nova tv':'克罗地亚Nova电视台',
 'rtl 2':'克罗地亚RTL二台','sportska televizija':'克罗地亚体育电视台',
 'rtl kockica':'克罗地亚RTL少儿频道','cmc tv':'克罗地亚CMC音乐台',
 'n1 hrvatska':'克罗地亚N1新闻台','kanal ri':'克罗地亚Kanal Ri频道',
 'tv jadran':'克罗地亚亚得里亚电视台','libertas tv':'克罗地亚自由电视台',
 'rts 1':'塞尔维亚RTS一台','rts 2':'塞尔维亚RTS二台','red tv':'塞尔维亚Red电视台',
 'kurir tv':'塞尔维亚信使电视台','blic tv':'塞尔维亚Blic电视台','rts svet':'塞尔维亚RTS世界频道',
 'idj tv':'塞尔维亚IDJ音乐台','rtv 1':'塞尔维亚RTV一台','rtv 2':'塞尔维亚RTV二台',
 'bnt1':'保加利亚BNT一台','bnt2':'保加利亚BNT二台','bnt3':'保加利亚BNT三台',
 'bnt4':'保加利亚BNT四台','tv1':'保加利亚TV1频道',
 'aztv':'阿塞拜疆AZTV','baku tv':'阿塞拜疆巴库电视台','cbc sport':'阿塞拜疆CBC体育频道',
 'kanal s':'阿塞拜疆Kanal S频道','mədəniyyət tv':'阿塞拜疆文化电视台',
 'xəzər xəbər':'阿塞拜疆里海新闻台','i̇ctimai tv':'阿塞拜疆公共电视台',
 'muz tv':'阿塞拜疆音乐电视台','real tv':'阿塞拜疆Real电视台','mtv azerbaijan':'阿塞拜疆MTV',
 'first channel (1tv)':'格鲁吉亚第一频道','first channel /education/ (2tv)':'格鲁吉亚第一频道教育台',
 'imedi tv':'格鲁吉亚Imedi电视台','rustavi 2':'格鲁吉亚Rustavi二台',
 'mtavari arkhi':'格鲁吉亚Mtavari频道','gds':'格鲁吉亚GDS频道','tv pirveli':'格鲁吉亚TV Pirveli频道',
 'formula':'格鲁吉亚Formula频道','pos tv':'格鲁吉亚Pos电视台','obieqtivi':'格鲁吉亚客观频道',
 # ---- 波兰/捷克/匈牙利 ----
 'belsat':'白俄罗斯Belsat电视台','axn poland':'AXN波兰频道','axn black (poland)':'AXN Black频道（波兰）',
 'axn white (poland)':'AXN White频道（波兰）','canal+ 360':'波兰Canal+ 360频道',
 'canal+ domo':'波兰Canal+家居频道','canal+ kuchnia':'波兰Canal+美食频道',
 'cbeebies (poland)':'波兰CBeebies幼儿频道','disney channel (poland) hd':'迪士尼频道（波兰）高清',
 'disney xd (poland)':'迪士尼XD频道（波兰）','fox (poland)':'福克斯频道（波兰）',
 'hbo 2 (poland)':'HBO二台（波兰）','hbo 3 (poland)':'HBO三台（波兰）',
 'history (poland)':'历史频道（波兰）','national geographic (poland)':'国家地理频道（波兰）',
 'nat geo people':'国家地理人物频道','eleven sports 1':'Eleven体育一台',
 'eleven sports 2':'Eleven体育二台','eleven sports 3':'Eleven体育三台',
 'eleven sports 4':'Eleven体育四台','eska tv':'波兰Eska电视台','eska rock tv':'波兰Eska摇滚电视台',
 'eska tv extra':'波兰Eska电视台Extra','euronews (720p)':'欧洲新闻台',
 'fokus tv':'波兰焦点电视台','fightbox poland':'波兰FightBox频道',
 'filmbox+ action':'FilmBox+动作频道','filmbox+ comedy':'FilmBox+喜剧频道',
 'filmbox+ emotion':'FilmBox+情感频道','filmbox+ festival poland':'FilmBox+电影节频道（波兰）',
 'filmbox+ hits':'FilmBox+热门频道','disco polo music':'波兰迪斯科音乐频道',
 'crime + investigation polsat':'波兰罪案调查频道','echo24':'波兰Echo24频道',
 '4 fun tv':'波兰4Fun电视台','4 fun dance':'波兰4Fun舞蹈频道','4 fun kids':'波兰4Fun少儿频道',
 'american crime channel':'美国罪案频道','buzzfeed unsolved':'Buzzfeed未解之谜',
 'car city adventures':'汽车城冒险频道','dr g medical examiner':'G医生法医频道',
 'glory kickboxing poland':'波兰Glory踢拳频道','hard knocks fighting championship':'硬汉格斗锦标赛',
 'lone star poland':'波兰孤星频道','monster jam':'怪兽卡车频道','newsworld':'世界新闻频道',
 'mango (poland)':'波兰Mango频道','bigtime':'波兰Bigtime频道','grjngo':'波兰Grjngo频道',
 'čt :d':'捷克ČT少儿频道','čt sport plus':'捷克ČT体育Plus','tv nova':'捷克TV Nova电视台',
 'nova cinema':'捷克Nova电影频道','nova action':'捷克Nova动作频道','nova fun':'捷克Nova娱乐频道',
 'nova gold':'捷克Nova金牌频道','nova lady':'捷克Nova女性频道','tn live':'捷克TN直播',
 'prima krimi':'捷克Prima罪案频道','prima max':'捷克Prima Max频道',
 'joj family':'斯洛伐克JOJ家庭频道','joj cinema':'斯洛伐克JOJ电影频道',
 'cs film':'捷克CS电影频道','cs history':'捷克CS历史频道','cs mystery':'捷克CS悬疑频道',
 'óčko':'捷克Óčko音乐台','óčko star':'捷克Óčko明星频道','óčko expres':'捷克Óčko快线频道',
 'šlágr originál':'捷克Šlágr原创频道','šlágr muzika':'捷克Šlágr音乐频道',
 'šlágr premium':'捷克Šlágr精品频道','retro music tv':'复古音乐电视台',
 'praha tv':'捷克布拉格电视台','východoceská tv':'捷克东波希米亚电视台','utv':'捷克UTV频道',
 'm1':'匈牙利M1频道','m2 / petőfi tv':'匈牙利M2/裴多菲频道','duna tv':'匈牙利多瑙电视台',
 'm4 sport':'匈牙利M4体育频道','m5 hungary':'匈牙利M5频道','duna world / m4+ sport':'匈牙利多瑙世界/M4+体育',
 'rtl klub':'匈牙利RTL俱乐部频道','tv2':'匈牙利TV2频道','atv':'匈牙利ATV频道',
 'hír tv':'匈牙利新闻电视台','erdélytv':'匈牙利特兰西瓦尼亚电视台','tv4':'匈牙利TV4频道',
 'cool':'匈牙利Cool频道','spektrum':'匈牙利光谱频道','spektrum home':'匈牙利光谱家居频道',
 'galaxy4':'匈牙利银河四台','dtv':'匈牙利DTV频道','sport1':'匈牙利体育一台','sport2':'匈牙利体育二台',
 'viasat3.':'匈牙利Viasat三台','story4.':'匈牙利故事四台','minimax.':'匈牙利Minimax少儿频道',
 'rtl kettő':'匈牙利RTL二台','fem3 (tv2 klub)':'匈牙利FEM3女性频道','viasat 6':'匈牙利Viasat六台',
 'viasat explore':'匈牙利Viasat探索频道','viasat history':'匈牙利Viasat历史频道',
 'viasat nature':'匈牙利Viasat自然频道','eurosport1':'欧洲体育一台','max4.':'匈牙利Max4频道',
 'nat geo':'国家地理频道','film+':'匈牙利Film+电影频道','izaura tv':'匈牙利Izaura电视台',
 'film4':'匈牙利Film4频道','mozi+':'匈牙利Mozi+电影频道','amc':'AMC频道',
 'tv paprika':'匈牙利TV Paprika美食频道','rtl három':'匈牙利RTL三台','sorozat+':'匈牙利剧集Plus频道',
 'ewtn tv':'EWTN天主教电视台','ewtn poland':'波兰EWTN天主教电视台','apostol tv':'匈牙利使徒电视台',
 'oxygen music':'匈牙利氧气音乐台','dance tv':'匈牙利舞蹈电视台','dikhtv':'匈牙利Dikh电视台',
 'balaton tv':'匈牙利巴拉顿电视台','komlos tv':'匈牙利科姆洛电视台',
 # ---- 美国/加拿大/澳大利亚 ----
 'buzzr':'美国Buzzr怀旧频道','retro tv':'美国复古电视台','stadium':'美国体育场频道',
 'biz tv':'美国商业电视台','heartland':'美国腹地频道',"rev'n":'美国Rev\'n频道',
 'bloomberg':'彭博电视台','nasa tv media':'美国NASA电视台','docurama':'美国纪录片频道',
 'drybar comedy':'Drybar喜剧频道','music channel':'音乐频道','stryk tv':'Stryk电视台',
 'court tv':'美国法庭电视台','america\'s voice':'美国之声电视台',
 'america teve':'美国America TeVe频道','botflix tv':'Botflix电视台','botflix radioo':'Botflix电台',
 'cbc news network':'加拿大广播公司新闻台',
 '10 hd':'澳大利亚十台高清','abc':'澳大利亚广播公司','sbs':'澳大利亚SBS电视台',
 'seven':'澳大利亚七台','nine':'澳大利亚九台','10 peach':'澳大利亚十台Peach频道',
 '10 bold':'澳大利亚十台Bold频道','10 shake':'澳大利亚十台Shake频道','tvsn':'澳大利亚TVSN购物频道',
 'abc kids':'澳大利亚ABC少儿频道','abc me':'澳大利亚ABC Me少儿频道','m4tv':'澳大利亚M4TV频道',
 # ---- 蒙古/其他 ----
 'mnb hd':'蒙古MNB高清频道','mnb sport':'蒙古MNB体育频道','mnb international':'蒙古MNB国际频道',
 'mn25':'蒙古MN25频道','tv5':'蒙古TV5频道','tv8 hd':'蒙古TV8高清频道','tv9':'蒙古TV9频道',
 'ntv':'蒙古NTV电视台','eagle news hd':'蒙古鹰眼新闻高清频道','ubs':'蒙古UBS电视台',
 'sbn':'蒙古SBN电视台','c1':'蒙古C1频道','central hd':'蒙古中央高清频道',
 'moviebox':'蒙古电影盒频道','asianbox':'蒙古亚洲盒频道','education tv':'蒙古教育电视台',
 'etv':'蒙古ETV频道','n sports':'蒙古N体育频道','channel 11':'蒙古11频道',
 'gandan tv':'蒙古甘丹电视台','soyon geegerulch':'蒙古索永格格鲁尔奇频道',
 'tanin mehehgui tv':'蒙古塔宁电视台','tenger tv':'蒙古腾格尔电视台','ulzii':'蒙古UlZii频道',
 'malchin tv':'蒙古牧民电视台','parliament tv':'蒙古议会电视台','star tv':'蒙古星空电视台',
 'suld tv':'蒙古苏勒德电视台','seven channel':'蒙古七台','aist global':'蒙古Aist环球频道',
 'mnc':'蒙古MNC频道','bantan':'蒙古Bantan频道','auto tv':'蒙古汽车电视台',
 'cinema':'蒙古电影频道','mongolian plus1':'蒙古Plus1频道','mongolia music':'蒙古音乐频道',
 'mongol tv':'蒙古电视台',
 # ---- VOD/点播 ----
 'filmrise movies':'FilmRise电影频道','filmrise sci-fi':'FilmRise科幻频道',
 'pluto tv spotlight':'Pluto TV焦点频道','pluto tv action':'Pluto TV动作片',
 'pluto tv comedy':'Pluto TV喜剧片','pluto tv drama':'Pluto TV剧情片',
 'pluto tv fantastic':'Pluto TV奇幻片','pluto tv romance':'Pluto TV爱情片',
 'pluto tv crime movies':'Pluto TV罪案片','pluto tv thrillers':'Pluto TV惊悚片',
 'pluto tv horror':'Pluto TV恐怖片','pluto tv terror':'Pluto TV恐怖惊悚片',
 'black cinema':'黑人电影频道','pluto tv staff picks':'Pluto TV精选',
 'pluto tv documentaries':'Pluto TV纪录片','90s throwback':'90年代怀旧频道',
 '80s rewind':'80年代怀旧频道','70s cinema':'70年代电影频道',
 'paramount movie channel':'派拉蒙电影频道','pluto tv westerns':'Pluto TV西部片',
 'classic movies':'经典电影频道','pluto tv cult films':'Pluto TV邪典电影',
 'flicks of fury':'怒火电影频道','the asylum':'Asylum电影频道','film detective':'电影侦探频道',
 'action hollywood movies':'好莱坞动作电影频道',
 'vh1+ girl power! – pluto tv':'Pluto TV·VH1女孩力量','car chase – pluto tv':'Pluto TV·飞车追逐',
 'monster jam – pluto tv':'Pluto TV·怪兽卡车','macgyver – pluto tv':'Pluto TV·麦吉弗',
 'settimo cielo – pluto tv':'Pluto TV·第七天堂','bbc drama – pluto tv':'Pluto TV·BBC剧集',
 'le sorelle mcleod – pluto tv':'Pluto TV·麦克劳德姐妹',
 'autostop per il cielo – pluto tv':'Pluto TV·搭便车上天堂','renegade – pluto tv':'Pluto TV·叛逆者',
 'serie – pluto tv':'Pluto TV·剧集',
 # ---- 非洲/拉美/其他 ----
 'channels tv':'尼日利亚频道电视台','itv news':'尼日利亚ITV新闻台',
 'silverbird news 24':'尼日利亚银鸟新闻24台','soundcity tv':'尼日利亚Soundcity音乐台',
 'superscreen tv':'尼日利亚超级屏幕电视台','waffi tv':'尼日利亚Waffi电视台',
 'wazobia max tv nigeria':'尼日利亚Wazobia Max电视台',
 'wazobia max tv port harcourt':'尼日利亚Wazobia Max电视台（哈科特港）',
 'advocate broadcasting network':'尼日利亚倡导者广播网','itage tv':'尼日利亚Itage电视台',
 'rave tv':'尼日利亚Rave电视台','sahan tv':'索马里Sahan电视台','shabelle tv':'索马里Shabelle电视台',
 'somali national tv':'索马里国家电视台','somaliland national tv':'索马里兰国家电视台',
 'sntv daljir':'索马里SNTV Daljir频道','somali cable tv':'索马里有线电视台',
 'horn cable tv':'索马里之角有线电视台','puntland tv':'索马里邦特兰电视台',
 'jubbaland tv':'索马里朱巴兰电视台','galmudug tv':'索马里加尔穆杜格电视台',
 'hirshabelle tv':'索马里希尔谢贝利电视台','banaadir tv':'索马里巴纳迪尔电视台',
 'bulsho tv':'索马里布尔绍电视台','dacwa tv':'索马里Dacwa电视台','kgs tv':'索马里KGS电视台',
 'mm somali tv':'索马里MM电视台','rejo tv':'索马里Rejo电视台','saab tv':'索马里Saab电视台',
 'sbc somalia':'索马里SBC电视台',
 'ktn news tv':'肯尼亚KTN新闻台','citizen tv':'肯尼亚公民电视台','ntv kenya':'肯尼亚NTV电视台',
 'ktn home':'肯尼亚KTN家庭频道','k24 tv':'肯尼亚K24电视台',
 'rthk tv 31':'香港电台电视31','rthk tv 32':'香港电台电视32','hoy tv':'香港HOY电视台',
 'tvb news channel':'无线新闻台','tvb finance (sports & information channel)':'无线财经体育资讯台',
 'tdm ou mun':'澳门电视台（澳视）','canal macau':'澳门Canal Macau频道','tdm sport':'澳门电视台体育频道',
 'tdm information':'澳门电视台资讯频道','tdm entertainment':'澳门电视台娱乐频道',
 'congress channel 1':'台湾国会频道一台','congress channel 2':'台湾国会频道二台',
 'taiwanplus':'台湾Plus',
})

# ================= 翻译引擎 =================
CIRCLED = 'ⓈⓎⓉⒼⓄⓋⒹ'
RES_RE = re.compile(r'^\(\d{3,4}[pi]\)$')

def split_extinf(line):
    """引号感知的第一个逗号分隔: 返回 (attrs, display)。"""
    in_q = False
    for i, ch in enumerate(line):
        if ch == '"':
            in_q = not in_q
        elif ch == ',' and not in_q:
            return line[:i], line[i+1:]
    return line, ''

def strip_suffix(name):
    """剥离末尾的圈字标记 / 分辨率 / 方括号备注, 返回 (core, suffix)。"""
    suffix_parts = []
    cur = name.strip()
    while True:
        m = re.search(r'\s+([%s])\s*$' % re.escape(CIRCLED), cur)
        if m:
            suffix_parts.insert(0, m.group(1)); cur = cur[:m.start()].rstrip(); continue
        m = re.search(r'\s+(\[[^\]]+\])\s*$', cur)
        if m:
            suffix_parts.insert(0, m.group(1)); cur = cur[:m.start()].rstrip(); continue
        m = re.search(r'\s+(\(\d{3,4}[pi]\))\s*$', cur)
        if m:
            suffix_parts.insert(0, m.group(1)); cur = cur[:m.start()].rstrip(); continue
        break
    suffix = (' ' + ' '.join(suffix_parts)) if suffix_parts else ''
    return cur, suffix

def norm(s):
    return re.sub(r'\s+', ' ', s.strip().lower())

def has_cjk(s):
    return any('\u4e00' <= ch <= '\u9fff' for ch in s)

def has_kana(s):
    return any('\u3040' <= ch <= '\u30ff' for ch in s)

def has_cyrillic(s):
    return any('\u0400' <= ch <= '\u04ff' for ch in s)

def finish(cn, core):
    """中文名若不含原名拉丁词, 追加 (原名); 已含则不追加。"""
    if not cn:
        return None
    latin_tokens = re.findall(r'[A-Za-z]{2,}', core)
    cn_low = cn.lower()
    if any(t.lower() in cn_low for t in latin_tokens):
        return cn
    # 数字型原名(如 Rai 1)中文里无拉丁词 -> 追加原名
    return f'{cn} ({core})'

PLUTO_GENRE = {
 'film':'电影','film azione':'动作片','film thriller':'惊悚片','horror':'恐怖片',
 'western':'西部片','film classici':'经典电影','cinema italiano':'意大利电影',
 'totò':'托托','film romantici':'爱情片','christmas':'圣诞','film drama':'剧情片',
 'film commedia':'喜剧片','east is east':'东就是东','the asylum':'Asylum电影',
 'star trek: the original series':'星际迷航：初代','doctor who':'神秘博士',
 'sci-fi':'科幻','mutant x':'变种X','andromeda':'仙女座','sanctuary':'庇护所',
 'forensic files':'法医档案','squadra speciale cobra 11':'眼镜蛇11特警队',
 'crime':'罪案','mai dire sì':'绝不说行','consulenze illegali':'非法咨询',
 'il banco dei pugni':'拳头银行','affare fatto':'成交','catfish':'鲶鱼',
 'il testimone':'证人','case pazzesche':'疯狂房产','geordie shore':'纽卡斯尔海岸',
 'ex on the beach':'前任海滩',"#riccanza":'炫富生活','the hills':'山丘',
 'reality':'真人秀','made':'改造','16 anni e incinta':'16岁怀孕','teen mom':'少女妈妈',
 'jersey shore':'泽西海岸','top gear':'疯狂汽车秀','pimp my ride':'改装车王',
 'world poker tour':'世界扑克巡回赛','pfl mma':'PFL综合格斗',
 'robot wars by mech+':'机器人大战','ultimate classic wrestling':'终极经典摔角',
 'the boat show':'游艇展','unbeaten sports':'不败体育','sport':'体育',
 'ridiculousness':'笑料百出','scherzi e risate':'玩笑与欢笑','fail army':'FailArmy搞笑',
 'people are awesome':'People Are Awesome','the pet collective':'宠物合集',
 'just for laughs':'笑一笑','south park':'南方公园','super! spongebob':'海绵宝宝',
 'due fantagenitori':'神奇父母','yu-gi-oh!':'游戏王','anime':'动画','avatar':'阿凡达',
 'inazuma eleven':'闪电十一人','super! rugrats':'淘气小兵兵',
 'teenage mutant ninja turtles':'忍者神龟','super! icarly':'爱卡莉',
 'super! victorious':'胜利之歌','super! zoey 101':'佐伊101','super! pop':'流行',
 'super! gaming':'游戏','super! girl power':'女孩力量','super! intervallo':'课间',
 'super! spyders':'间谍','kids':'少儿','kids ukraine':'乌克兰少儿','super! star':'明星',
 'super! risate':'欢笑','super! brothers and sisters':'兄弟姐妹',
 'vh1+ music legends':'VH1音乐传奇',"vh1+ back to 90's":'VH1回到90年代',
 'vh1+ rock!':'VH1摇滚','vh1+ canzoni italiane':'VH1意大利歌曲',
 'vh1+ hip hop & rap':'VH1嘻哈说唱','deluxe lounge hd':'Deluxe休闲高清',
 'k-pop':'K-Pop','fireplace':'壁炉','cbs news':'CBS新闻','cucina':'美食',
 'real life':'真实生活','naturescape':'自然风光','natura':'自然','storia':'历史',
 'documentari':'纪录片','viaggi':'旅游','house of docs':'纪录片之家',
 'le vite degli altri':'他人生活','euronews':'欧洲新闻台',
}
RAKUTEN_GENRE = {'stories':'故事','classico':'经典','thriller':'惊悚','commedia':'喜剧',
 'documentari':'纪录片','family':'家庭','romance':'爱情','film top':'热门电影',
 'drammatico':'剧情',"film d'azione":'动作片'}

def pattern_translate(core, group):
    """通用模式翻译, 返回中文名(未加括号)或 None。"""
    low = norm(core)
    gcn = GROUP_CN.get(group, group)
    # Pluto TV / Rakuten TV 点播: "X – Pluto TV" -> Pluto TV·X(中文)
    m = re.match(r'^(.+?)\s+–\s+Pluto TV$', core)
    if m:
        part = m.group(1).strip()
        cn = PLUTO_GENRE.get(norm(part))
        return f'Pluto TV·{cn or part}'
    m = re.match(r'^(.+?)\s+–\s+Rakuten TV$', core)
    if m:
        part = m.group(1).strip()
        cn = RAKUTEN_GENRE.get(norm(part))
        return f'乐天电视·{cn or part}'
    # Rai / Mediaset 国际版
    m = re.match(r'^Rai Italia\s+(.+)$', core, re.I)
    if m:
        region = {'asia e australia':'亚洲及澳大利亚','europa e africa':'欧洲及非洲',
                  'nord america':'北美','sud america':'南美'}.get(norm(m.group(1)), m.group(1))
        return f'意大利国家电视台·{region}'
    m = re.match(r'^Mediaset Italia\s*-\s*(.+)$', core, re.I)
    if m:
        region = {'america':'美洲','australia e asia':'澳大利亚及亚洲',
                  'europa e africa':'欧洲及非洲'}.get(norm(m.group(1)), m.group(1))
        return f'Mediaset意大利台·{region}'
    # 数字台: Canale 21 / Rete 55 / Italia 7 / TV 100
    m = re.match(r'^(?:Canale|Rete|Italia|TV|Tv)\s+(\d+)$', core)
    if m:
        return f'{gcn}{m.group(1)}台'
    # News 24 式
    m = re.match(r'^News\s+(\d+)$', core, re.I)
    if m:
        return f'{gcn}{m.group(1)}新闻台'
    # 国家名 + 数字: Armenia 1 -> 亚美尼亚1台
    group_en = group if group in GROUP_CN else None
    m = re.match(r'^(.+?)\s+(\d+)$', core)
    if m and group_en and norm(m.group(1)) == norm(group_en):
        return f'{gcn}{m.group(2)}台'
    # 通用词尾: X TV -> X电视台 / X Channel -> X频道 / X Television -> X电视台
    m = re.match(r'^(.+?)\s+(?:TV|Tv)$', core)
    if m:
        return f'{m.group(1).strip()}电视台'
    m = re.match(r'^(.+?)\s+Channel$', core, re.I)
    if m:
        return f'{m.group(1).strip()}频道'
    m = re.match(r'^(.+?)\s+Television$', core, re.I)
    if m:
        return f'{m.group(1).strip()}电视台'
    # Radio X -> Radio X电台
    m = re.match(r'^Radio\s+(.+)$', core, re.I)
    if m:
        return f'Radio {m.group(1).strip()}电台'
    # 台湾括号中文: "CTV News Channel (中視新聞台)" -> 中文在前
    m = re.match(r'^(.+?)\s*\(([\u4e00-\u9fff][^)]*)\)$', core)
    if m and has_cjk(m.group(2)):
        return f'{m.group(2).strip()} ({m.group(1).strip()})'
    # 国际台 + 语言后缀: Euronews X / DW X / CGTN X / RT X / France 24 X / Al Jazeera X
    for brand, cn_brand in [('euronews', '欧洲新闻台'), ('dw', '德国之声'),
                            ('cgtn', '中国环球电视网'), ('rt', '今日俄罗斯'),
                            ('france 24', '法国24电视台'), ('al jazeera', '半岛电视台'),
                            ('al arabiya', '阿拉伯电视台'), ('sky news', '天空新闻台'),
                            ('nhk world', 'NHK环球电视台'), ('kbs world', 'KBS环球电视台'),
                            ('trt world', '土耳其广播电视台环球频道')]:
        if low.startswith(brand + ' ') or low.startswith(brand + '　'):
            rest = core[len(brand):].strip()
            lang = LANG_CN.get(rest, LANG_CN.get(rest.title(), None))
            if lang:
                return f'{cn_brand}{lang}频道'
            if rest:
                return f'{cn_brand}·{rest}'
            return cn_brand
    # 语言词单独处理: "Press TV French" -> 伊朗Press TV法语频道 (仅作前缀保留, 交给后缀规则)
    # "X News / X Sports N / X Movies ..." 通用后缀词
    for word, cn_word in SUFFIX_WORDS:
        mm = re.match(r'^(.+?)\s+' + re.escape(word) + r'(\s+\d+)?$', core, re.I)
        if mm:
            stem, num = mm.group(1).strip(), (mm.group(2) or '').strip()
            # 词干为纯通用词时不翻, 如 "News 24"
            if norm(stem) in ('news', 'tv', 'channel'):
                continue
            stem_cn = stem
            # 词干本身是已知品牌缩写时保留拉丁
            return f'{stem_cn} {cn_word}{(" " + num) if num else ""}'.strip()
        mm = re.match(r'^(.+?)\s+' + re.escape(word) + r'\s+(HD|FHD|4K)$', core, re.I)
        if mm:
            return f'{mm.group(1).strip()} {cn_word}高清'
    # "X (国家)" 括号国家 -> 中文括号
    m = re.match(r'^(.+?)\s+\(([^)]+)\)$', core)
    if m and m.group(2) in COUNTRY_IN_PAREN:
        inner = COUNTRY_IN_PAREN[m.group(2)]
        stem = m.group(1).strip()
        stem_cn = EXACT.get(norm(stem))
        if stem_cn:
            return f'{stem_cn}（{inner}）'
        return f'{stem}（{inner}）'
    # "X HD" -> X高清
    m = re.match(r'^(.+?)\s+HD$', core, re.I)
    if m and len(m.group(1).strip()) >= 2:
        stem = m.group(1).strip()
        stem_cn = EXACT.get(norm(stem))
        return (stem_cn or stem) + '高清'
    # "X 1/2/3 ..." 数字台: 保留品牌 + 数字, 仅当词干是已知缩写时由 EXACT 覆盖, 这里不处理
    return None

def translate(core, group):
    """返回 (中文显示名core部分, 方式) 方式: exact/pattern/chinese/fallback。"""
    if not core:
        return core, 'fallback'
    # 已是中文(含 CCTV/民視等): 原样保留
    if has_cjk(core) and not re.match(r'^[A-Za-z0-9 ]+\s*\(', core):
        return core, 'chinese'
    gcn = GROUP_CN.get(group, group)
    # 台名末尾自带国家词 ("ABC News Albania" / "FailArmy Poland"): 先剥离, 译完再补中文国家
    trail = None
    m = re.search(r'\s+(Albania|Poland|Polska)$', core, re.I)
    if m:
        trail = {'albania': '阿尔巴尼亚', 'poland': '波兰', 'polska': '波兰'}[m.group(1).lower()]
        core_work = core[:m.start()].strip()
    else:
        core_work = core
    # 台湾 "英文 (中文)" 已在 pattern 里处理, 但先走 EXACT
    key = norm(core_work)
    if key in EXACT:
        cn = EXACT[key]
        if trail and trail not in cn:
            cn = f'{cn}（{trail}）'
        out = finish(cn, core)
        return out, 'exact'
    p = pattern_translate(core_work, group)
    if p:
        if trail and trail not in p:
            p = f'{p}（{trail}）'
        # pattern 结果若已含中文括号形式(如台湾)直接返回
        if has_cjk(p) and '(' in p and '（' not in p:
            return p, 'pattern'
        out = finish(p, core)
        return out, 'pattern'
    # 回退: 中文国家/分类·原名
    return f'{gcn}·{core}', 'fallback'

def main():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    out_lines = []
    stats = Counter()
    samples = []
    group_stats = Counter()
    for line in lines:
        if not line.startswith('#EXTINF'):
            out_lines.append(line)
            continue
        attrs, disp = split_extinf(line)
        gm = re.search(r'group-title="([^"]*)"', attrs)
        group = gm.group(1) if gm else ''
        gcn = GROUP_CN.get(group)
        if gcn and group != gcn:
            attrs = attrs.replace(f'group-title="{group}"', f'group-title="{gcn}"')
        core, suffix = strip_suffix(disp)
        new_core, how = translate(core, group)
        stats[how] += 1
        group_stats[(group, how)] += 1
        if len(samples) < 400:
            samples.append((group, disp, new_core + suffix, how))
        out_lines.append(f'{attrs},{new_core}{suffix}')
    open(DST, 'w', encoding='utf-8').write('\n'.join(out_lines) + '\n')
    total = stats['exact'] + stats['pattern'] + stats['chinese'] + stats['fallback']
    print(json.dumps({'total': total, **dict(stats)}, ensure_ascii=False))
    print(f"已翻译(exact+pattern): {stats['exact']+stats['pattern']}  "
          f"已是中文: {stats['chinese']}  回退(中文国家/分类·原名): {stats['fallback']}")
    print(f"翻译覆盖率(出中文名): {(stats['exact']+stats['pattern']+stats['chinese'])/total*100:.1f}%")
    # 抽查: 每种方式各取若干
    seen = Counter()
    print('\n--- 抽查对照(原名 -> 新名) ---')
    for group, old, new, how in samples:
        if seen[how] < 6:
            seen[how] += 1
            print(f'[{how}][{group}] {old}  ->  {new}')
    # 回退最多的分组
    print('\n--- 回退最多的分组 TOP15 ---')
    fb = Counter()
    for (g, h), n in group_stats.items():
        if h == 'fallback':
            fb[g] += n
    for g, n in fb.most_common(15):
        print(f'{g}: {n}')

add({
 # ---- 第二批: 爱尔兰/加拿大/伊拉克/墨西哥/荷兰/丹麦/澳大利亚/波黑/阿尔巴尼亚 ----
 'tg4':'爱尔兰TG4频道','houses of the oireachtas channel':'爱尔兰议会频道',
 'today fm':'爱尔兰Today FM','98fm':'爱尔兰98FM','fm104':'爱尔兰FM104',
 'radio nova':'爱尔兰Nova电台','spin 103.8':'爱尔兰Spin 103.8电台','newstalk':'爱尔兰Newstalk电台',
 "dublin's q102":'都柏林Q102电台','classic hits':'爱尔兰经典金曲电台','sunshine 106.8':'爱尔兰阳光106.8电台',
 'rté one':'爱尔兰国家电视一台','rté2':'爱尔兰国家电视二台',
 'virgin media 1':'维珍传媒一台','virgin media 2':'维珍传媒二台',
 'virgin media 3':'维珍传媒三台','virgin media 4':'维珍传媒四台',
 'cbc toronto':'加拿大广播公司多伦多频道','ctv toronto':'加拿大CTV多伦多频道',
 'ctv 2':'加拿大CTV二台','chch':'加拿大CHCH电视台',
 'global news saskatoon':'环球新闻萨斯卡通频道','global news winnipeg':'环球新闻温尼伯频道',
 'cpac (en)':'加拿大议会频道（英文）','cpac (fr)':'加拿大议会频道（法文）',
 'ici rdi':'加拿大法语新闻频道','noovo':'加拿大Noovo频道','télé québec':'魁北克电视台',
 'savoir média':'加拿大知识媒体频道','ici montreal':'加拿大法语蒙特利尔频道',
 'toronto 360 tv':'多伦多360电视台',
 'al-hurra iraq':'伊拉克自由电视台','al-hurra':'自由电视台','al-iraqiya':'伊拉克电视台',
 'al-rafidain':'两河电视台','al-rasheed':'拉希德电视台','al-sharqiya':'东方电视台',
 'dijlah tarab':'底格里斯音乐频道','dijlah tv':'底格里斯电视台','inews':'伊拉克iNEWS新闻台',
 'iraq future':'伊拉克未来电视台','turkmeneli tv':'土库曼电视台','zagros tv':'扎格罗斯电视台',
 'alabbassia tv':'阿拔斯电视台',
 'las estrellas':'墨西哥明星频道','canal 6 multimedios':'墨西哥六台','canal once':'墨西哥十一台',
 'quiero tv':'墨西哥Quiero电视台','méxico travel tv':'墨西哥旅游电视台',
 'estrella tv':'美国Estrella电视台','tele 10 nayarit':'墨西哥纳亚里特十台',
 'teleformula':'墨西哥TeleFormula频道','nrt 4 monclova':'墨西哥NRT四台',
 'rcg 3 saltillo':'墨西哥RCG三台','mvm noticias':'墨西哥MVM新闻台',
 'hipodromo de las americas':'美洲赛马场频道','alcarria tv':'墨西哥Alcarria电视台',
 'omrop fryslân':'荷兰弗里斯兰广播电视台','rtv noord':'荷兰北部广播电视台',
 'rtv drenthe':'荷兰德伦特广播电视台','rtv oost':'荷兰东部广播电视台',
 'omroep gelderland':'荷兰海尔德兰广播电视台','rtv utrecht':'荷兰乌得勒支广播电视台',
 'omroep flevoland':'荷兰弗莱福兰广播电视台','nh nieuws':'荷兰北荷兰新闻台',
 'rtv rijnmond':'荷兰莱茵蒙德广播电视台','omroep west':'荷兰西部广播电视台',
 'omroep zeeland':'荷兰泽兰广播电视台','omroep brabant':'荷兰北布拉邦广播电视台',
 'l1':'荷兰L1频道',
 'dr1':'丹麦DR一台','dr2':'丹麦DR二台','dr ramasjang':'丹麦DR少儿频道',
 'folketinget tv':'丹麦议会电视台','tv syd+':'丹麦南电视台',
 'tv 2/fyn':'丹麦二台菲英频道','tv 2/øst':'丹麦二台东频道','tv 2/nord':'丹麦二台北频道',
 'tv/midt-vest':'丹麦中西电视台','tv 2/østjylland':'丹麦二台东日德兰频道',
 'tv 2/bornholm':'丹麦二台博恩霍尔姆频道','kanal hovedstaden':'丹麦首都频道',
 'sbs viceland':'澳大利亚SBS Viceland频道','nitv':'澳大利亚原住民电视台',
 '7two':'澳大利亚七台Two频道','7mate':'澳大利亚七台Mate频道','7flix':'澳大利亚七台Flix频道',
 'racing.com':'澳大利亚赛马频道','9gem':'澳大利亚九台Gem频道','9go!':'澳大利亚九台Go频道',
 '9life':'澳大利亚九台Life频道','9rush':'澳大利亚九台Rush频道','c31 melbourne':'澳大利亚墨尔本C31频道',
 'sbs world movies':'SBS环球电影频道','sbs food':'SBS美食频道','record news':'巴西Record新闻台',
 'bht 1':'波黑BHT一台','televizija republike srpske (rtrs)':'塞族共和国电视台',
 'rtrs plus':'塞族共和国电视台Plus','n1 bosna i hercegovina':'波黑N1新闻台',
 'rtv hb':'波黑RTV HB频道','rtv bn':'波黑RTV BN频道','televizija 5':'波黑五台',
 'supertv':'波黑SuperTV','newsmax balkans':'巴尔干Newsmax频道','rtv ze':'波黑RTV ZE频道',
 'kanali 7':'阿尔巴尼亚七台','a2 cnn':'阿尔巴尼亚A2 CNN频道','abc news albania':'阿尔巴尼亚ABC新闻台',
 'albkanale music tv':'阿尔巴尼亚音乐电视台','alpo tv':'阿尔巴尼亚Alpo电视台',
 'cna':'阿尔巴尼亚CNA频道','panorama tv':'阿尔巴尼亚全景电视台',
 'report tv':'阿尔巴尼亚报道电视台','syri':'阿尔巴尼亚Syri电视台',
 'tropoja':'阿尔巴尼亚特罗波亚电视台','tv 7 albania':'阿尔巴尼亚七台',
 'tv apollon':'阿尔巴尼亚阿波罗电视台','vizion plus':'阿尔巴尼亚Vizion Plus电视台',
 'телевизија здравкин':'北马其顿健康电视台','орбис':'北马其顿Orbis频道',
 'm»net':'北马其顿M-Net频道','m»net info':'北马其顿M-Net资讯频道',
 'mtm 1 скопска':'北马其顿MTM一台','тв нова 12':'北马其顿新星12台',
 'зона м1 тв':'北马其顿M1地带频道','наша тв':'北马其顿我们的电视台',
 'хуго 2':'北马其顿Hugo二台','intv':'北马其顿INTV频道','вистел':'北马其顿Vistel频道',
 # ---- 波兰 TVP / Polsat ----
 'tvp abc':'波兰电视台ABC少儿频道','tvp historia':'波兰电视台历史频道',
 'tvp info':'波兰电视台资讯频道','tvp kultura':'波兰电视台文化频道',
 'tvp polonia':'波兰电视台波兰频道','tvp rozrywka':'波兰电视台娱乐频道',
 'tvp seriale':'波兰电视台剧集频道','tvp world':'波兰电视台环球频道',
 'polsat jimjam':'Polsat JimJam少儿频道','polsat news polityka':'Polsat新闻政治频道',
 'polsat viasat explore':'Polsat Viasat探索频道','super polsat':'超级Polsat频道',
 'tv puls':'波兰Puls电视台','puls 2':'波兰Puls二台','polonia 1':'波兰Polonia一台',
 'tv republika':'波兰共和国电视台','tv trwam':'波兰Trwam电视台','zoom tv':'波兰Zoom电视台',
 'tele5':'波兰Tele5频道','stopklatka tv':'波兰Stopklatka电视台','stars tv':'波兰Stars电视台',
 'nowa tv':'波兰Nowa电视台','tv okazje':'波兰TV Okazje购物频道','romance tv':'波兰Romance电视台',
 'vox music tv':'波兰VOX音乐电视台','w polsce pl':'波兰W Polsce频道',
 'wydarzenia 24':'波兰事件24台','top movies polska':'波兰Top电影频道',
 'pfl mma':'PFL综合格斗','tna wrestling channel':'TNA摔角频道',
 'strongman champions league':'大力士冠军联赛','world billiards':'世界台球频道',
 'racer international':'RACER国际频道','red carpet tv international':'红毯电视台国际频道',
 'remonty tv':'波兰装修电视台','super express tv':'波兰超级快报电视台',
 'telewizja biznesowa':'波兰商业电视台','telewizja ittv':'波兰iTTV电视台',
 'telewizja jaslo':'波兰雅斯沃电视台','telewizja luban':'波兰卢班电视台',
 'telewizja regionalna zary':'波兰扎雷地区电视台','telewizja relax':'波兰Relax电视台',
 'tv asta':'波兰ASTA电视台','tv kujawy':'波兰库亚维电视台',
 'tv regionalna lubin':'波兰卢宾地区电视台','tv torun':'波兰托伦电视台',
 'tvk stella':'波兰Stella电视台','twoja.tv':'波兰Twoja电视台','wedotv auta':'wedotv汽车频道',
 'newtv':'波兰NewTV频道','now 90s00s':'90/00年代金曲频道','rakuten viki poland':'乐天Viki频道（波兰）',
 'rakuten viki':'乐天Viki频道','axn black (united states)':'AXN Black频道（美国）',
 'axn white (united states)':'AXN White频道（美国）','failarmy poland':'FailArmy搞笑频道（波兰）',
 # ---- 希腊地方台 ----
 'kriti 1':'克里特一台','kriti tv':'克里特电视台','creta':'克里特频道','corfu':'科孚频道',
 'epirus tv 1':'伊庇鲁斯电视一台','ionian channel':'爱奥尼亚频道','mesogeios tv':'地中海电视台',
 'thessalia':'色萨利频道','astra':'希腊Astra频道','best tv':'希腊Best电视台',
 'center tv':'希腊Center电视台','delta evros':'埃夫罗斯三角洲频道','samiaki tv':'萨摩斯电视台',
 'syros tv1':'锡罗斯电视一台','nea':'希腊NEA频道','vergina':'维尔吉纳频道','pella':'佩拉频道',
 'pontos':'本都频道','egnatia':'埃格纳蒂亚频道','dion':'希腊DION频道','gnomi':'希腊Gnomi频道',
 'hlektra':'希腊Hlektra频道','lepanto':'勒班陀频道','lychnos':'希腊Lychnos频道',
 'epsilon':'希腊Epsilon频道','91nrg':'希腊91NRG频道','acheloos':'阿克洛奥斯频道',
 'art tv':'希腊ART电视台','trt':'希腊TRT频道','4e':'希腊4E频道','euro':'希腊Euro频道',
 # ---- 意大利国家/知名 ----
 'senato tv':'意大利参议院电视台','camera dei deputati':'意大利众议院电视台',
 'rai 4k':'意大利国家电视4K频道','class cnbc':'意大利Class CNBC财经频道',
 'gambero rosso':'意大利Gambero Rosso美食频道','tg norba 24':'诺尔巴24新闻台',
 'telenorba':'诺尔巴电视台','top calcio 24':'意大利足球24台',
 'sportitalia solocalcio':'意大利体育·足球频道','rai world premium':'意大利国家电视环球精品频道',
 'radio montecarlo tv':'意大利蒙特卡洛电台电视','virgin radio tv':'意大利维珍电台电视',
 'deejay tv':'意大利Deejay电视台','radioitaliatv':'意大利广播电视台',
 'radio kiss kiss tv':'意大利Kiss Kiss电台电视','rai radio 2 visual radio':'意大利国家电台二台可视广播',
 'rtl 102.5 traffic':'意大利RTL交通频道','man-ga':'意大利漫画频道',
 'radio24-ilsole24oretv':'意大利24小时太阳报电台电视','bejoy.kids':'意大利BeJoy少儿频道',
 'radiofreccia':'意大利箭牌电台','rds social tv':'意大利RDS社交电视台',
 'radio zeta':'意大利ZETA电台','radio tv serie a':'意大利甲级联赛电台电视',
 'uninettuno university tv':'意大利UniNettuno大学电视台',
 # ---- 匈牙利电台/议会 ----
 'kossuth rádió':'匈牙利科苏特广播电台','petőfi rádió':'匈牙利裴多菲广播电台',
 'bartók rádió':'匈牙利巴托克广播电台','dankó rádió':'匈牙利丹科广播电台',
 'rádió1':'匈牙利第一电台','retró rádió':'匈牙利复古电台','90.9 jazzy fm':'匈牙利90.9爵士FM',
 'juventus rádió':'匈牙利尤文图斯电台','hír fm':'匈牙利新闻FM','spirit fm':'匈牙利Spirit FM',
 'sláger fm':'匈牙利金曲FM','parlamenti közvetítés':'匈牙利议会直播',
 'parlamenti tab közvetítés':'匈牙利议会直播（TAB）','pannon rtv':'匈牙利潘农电视台',
 'budapest európa tv':'布达佩斯欧洲电视台',
})

if __name__ == '__main__':
    main()
