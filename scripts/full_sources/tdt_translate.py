# -*- coding: utf-8 -*-
import re, collections

SRC='tvradio-original.m3u'
DST='tvradio-chinese.m3u'

EXACT={
'La 1':'西班牙电视一台','La 2':'西班牙电视二台','La 1 Canarias':'西班牙电视一台·加那利','La 1 Catalunya':'西班牙电视一台·加泰罗尼亚','La 2 Canarias':'西班牙电视二台·加那利','La 2Cat':'西班牙电视二台·加泰罗尼亚',
'24h':'24小时新闻台','24h Canarias':'24小时新闻台·加那利','24h Catalunya':'24小时新闻台·加泰罗尼亚',
'Antena 3':'天线三台','Cuatro':'四台','Telecinco':'电视五台','laSexta':'第六台',
'Clan':'少年频道','Teledeporte':'体育电视台','TVE Internacional Europa':'西班牙国际电视台·欧洲','TVE Internacional Asia y Pacífico GEO':'西班牙国际电视台·亚太',
'Star TVE Europa':'西班牙国际电视台·欧洲','Canal Parlamento':'议会频道','Congreso de los Diputados':'众议院频道','Senado':'参议院频道',
'Canal Sur Andalucía':'南方频道·安达卢西亚','Canal Sur 2 Accesible':'南方二台·无障碍','Canal Sur Radio':'南方电台','Canal Sur Más Noticias':'南方新闻频道',
'TV3 CAT':'加泰罗尼亚三台','TV3 HD':'加泰罗尼亚三台·高清','TV3 GEO CAT':'加泰罗尼亚三台','TV3 CAT GEO':'加泰罗尼亚三台',
'À Punt':'瓦伦西亚公共电视台','À Punt Ràdio':'瓦伦西亚公共电台','TVG':'加利西亚电视台','TVG 2':'加利西亚二台',
'ETB 1':'巴斯克电视一台','ETB 2':'巴斯克电视二台','ETB Deportes (Kirolak 360)':'巴斯克体育台','Euskadi Irratia':'巴斯克电台','Radio Euskadi':'巴斯克电台','Gaztea':'巴斯克青年电台','EITB Musika':'巴斯克音乐电台','EITB Euskal Kantak':'巴斯克歌曲电台',
'IB3 Ràdio':'巴利阿里三台电台','IB3 Música':'巴利阿里音乐电台','IB3 Ràdio 2':'巴利阿里三台二台电台','IB3 Ràdio Menorca':'巴利阿里电台·梅诺卡','IB3 Ràdio Pitiüses':'巴利阿里电台·皮蒂乌萨斯',
'TV Canaria (RTVC)':'加那利电视台','TV Canaria Net':'加那利电视台·网络版','Canarias Radio':'加那利电台',
'Canal Extremadura':'埃斯特雷马杜拉频道','Canal Extremadura Radio':'埃斯特雷马杜拉电台',
'Aragón Radio':'阿拉贡电台','Catalunya Ràdio':'加泰罗尼亚电台','Catalunya Música':'加泰罗尼亚音乐电台','Ràdio 4':'加泰罗尼亚四台电台','RAC1':'加泰罗尼亚一台电台','RAC 105':'加泰罗尼亚105电台','iCat':'加泰罗尼亚音乐电台','SX3 GEO':'加泰罗尼亚儿童三台','Esport3 GEO':'加泰罗尼亚体育三台','3CatInfo':'加泰罗尼亚新闻台','33TV':'加泰罗尼亚33台',
'Radio Nacional':'西班牙国家电台','Radio 5':'西班牙国家电台五台','Radio 3 RNE':'西班牙国家电台三台','Radio 3 España':'西班牙国家电台三台','Radio Clásica RNE':'西班牙国家古典音乐电台','Radio Exterior':'西班牙对外广播电台','RNE Accesible':'西班牙国家电台·无障碍版','Radio 5 RNE':'西班牙国家电台五台','Ràdio 4 RNE':'西班牙国家电台四台',
'Cadena SER':'SER广播网','Cadena 100':'百台广播','Cadena Dial':'音乐台广播','LOS40':'洛斯40音乐电台','LOS40 Classic':'洛斯40经典音乐电台','LOS40 Dance':'洛斯40舞曲电台','LOS40 Urban':'洛斯40都市音乐电台',
'COPE':'COPE电台','Onda Cero':'零点电台','esRadio':'自由电台','Radio Marca':'马卡体育电台','Europa FM':'欧洲调频电台','Kiss FM':'吻电台','Rock FM':'摇滚调频电台','Hit FM':'热门调频电台','Melodía FM':'旋律调频电台','MegaStar FM':'巨星调频电台','Loca FM':'疯狂调频电台','Flaix FM':'弗莱克斯调频电台','Flaixbac':'弗莱克斯怀旧电台','Ràdio Estel':'星光电台','Catalunya Ràdio Exclusiu':'加泰罗尼亚电台·独家版',
'CNN Internacional':'CNN国际新闻台','BBC News':'BBC新闻台','Euronews':'欧洲新闻台','Al Jazeera Catar AR':'半岛电视台·卡塔尔·阿拉伯语','Al Jazeera Catar EN':'半岛电视台·卡塔尔·英语','DW Alemania':'德国之声','DW Alemania EN':'德国之声·英语','CGTN News China EN':'中国环球电视网新闻·英语','CGTN Documentary China EN':'中国环球电视网纪录片·英语','NHK World Japón EN':'NHK国际台·日本·英语','France 24':'法国24小时新闻台','TV5Monde Francia FR':'法国TV5世界台·法语','Sky News Reino Unido EN':'天空新闻台·英国·英语','GB News Reino Unido EN':'GB新闻台·英国·英语','CBS News USA EN':'CBS新闻·美国·英语','ABC News Australia EN':'ABC新闻·澳大利亚·英语','TRT World Turquía EN':'土耳其广播电视台国际频道·英语','Channel NewsAsia Singapur EN':'亚洲新闻台·新加坡·英语',
'Real Madrid TV':'皇家马德里电视台','Real Madrid TV EN':'皇家马德里电视台·英语','Real Betis Radio':'皇家贝蒂斯电台','Sevilla FC Radio':'塞维利亚足球俱乐部电台','Valencia CF Radio':'瓦伦西亚足球俱乐部电台','UD Almería Radio':'阿尔梅里亚足球俱乐部电台',
'Fashion TV':'时尚电视台','Bloomberg Europe EN':'彭博电视台·欧洲·英语','Bloomberg USA EN':'彭博电视台·美国·英语','EWTN USA':'永恒之言电视网·美国','HispanTV Irán':'西班牙语电视台·伊朗','TeleSUR Venezuela':'南方电视台·委内瑞拉','Cubavisión TV Cuba':'古巴视野电视台','Ecuador TV':'厄瓜多尔电视台','Señal Colombia':'哥伦比亚信号台','Canal Once México':'墨西哥十一频道','Canal 6 Multimedios México':'墨西哥六频道多媒体台','Azteca TV':'阿兹特克电视台',
'TRECE':'十三台','BOM Cine':'BOM电影台','Squirrel':'松鼠电视台','Squirrel2':'松鼠二台','El Toro TV':'公牛电视台','Distrito TV':'地区电视台','Negocios TV':'商业电视台','Déjate de Historias TV':'别讲故事电视台','Tastemade':'美食电视台','Tastemade EN':'美食电视台·英语','Red Bull TV EN':'红牛电视台·英语','Nautical Channel':'航海频道','Horse TV':'赛马电视台','Court TV USA EN':'法庭电视台·美国·英语','WeatherNation USA EN':'天气国家台·美国·英语','Newsmax2 USA EN':'新闻极限二台·美国·英语','Cheddar USA EN':'切达新闻·美国·英语','LiveNOW from FOX USA EN':'福克斯直播新闻·美国·英语',
'Radio Francia Internacional':'法国国际广播电台','Radio Swiss Jazz':'瑞士爵士电台','Radio Montecarlo Mónaco':'蒙特卡洛电台·摩纳哥','RÚV Islandia':'冰岛国家广播电视台','ARD Das Erste Alemania DE':'德国电视一台·德语','Tagesschau24 Alemania DE':'德国每日新闻24台·德语','WDR Westdeutscher Alemania DE':'西德广播电台·德语','BR Bayerischer Alemania DE':'巴伐利亚广播电台·德语','NDR Niedersachsen Alemania DE':'北德广播电台·德语','HR Hessenschau Alemania DE':'黑森广播电台·德语','SR Saarland Alemania DE':'萨尔广播电台·德语',
'BFM TV Francia FR':'BFM电视台·法国·法语','TV5Monde Francia FR':'TV5世界台·法国·法语','Rinse FM Francia':'Rinse电台·法国','Jazz Radio Francia':'爵士电台·法国',
'RTL 102.5 Italia IT':'RTL102.5电台·意大利·意大利语','Radio Italia':'意大利电台','Radio Italia TV IT':'意大利电台电视版·意大利语','La7 Italia IT':'意大利七台·意大利语','San Marino RTV IT':'圣马力诺广播电视台·意大利语','RDS Social TV Italia IT':'RDS社交电视台·意大利·意大利语','Sportitalia IT':'意大利体育台','m2o Italia IT':'m2o电台·意大利·意大利语',
'RTP Internacional':'葡萄牙国际电视台','RDP Int. Portugal':'葡萄牙国际电台','Radio Comercial Portugal':'葡萄牙商业电台','RFM Portugal':'葡萄牙RFM电台','On TV Portugal PT':'葡萄牙On电视台·葡萄牙语',
'QMusic Países Bajos':'Q音乐电台·荷兰','QMusic Países Bajos NL':'Q音乐电台·荷兰·荷兰语',
'1Muz Bielorrusia HD':'白俄罗斯1音乐台·高清','1Muz Bielorrusia SD':'白俄罗斯1音乐台·标清','Channel 24 Ucrania':'乌克兰24频道','Digi24 Rumanía RO':'罗马尼亚Digi24台·罗马尼亚语','Expres Chequia':'捷克快车电台','Ocko Chequia':'捷克Ocko电视台','Retro Music TV Chequia':'捷克怀旧音乐电视台','Star Chequia':'捷克明星台','N1 Croacia':'克罗地亚N1台','CMC Croacia':'克罗地亚CMC音乐台','RTCG SAT Montenegro':'黑山广播电视台卫星频道','VizionPlus Albania':'阿尔巴尼亚视觉加电视台','Sky Folk Macedonia del Norte':'北马其顿天空民谣台','Number1 TV Turquía':'土耳其第一电视台','Power TV Turquía':'土耳其力量电视台','TRT Haber Turquía':'土耳其广播电视台新闻频道','Kronehit Austria DE':'奥地利王冠热曲电台·德语','NRG91 Grecia':'希腊NRG91电台','Retro Plus TV Chile':'智利怀旧加电视台','Portal Foxmix Chile':'智利狐狸混合门户台','EnerGeek Radio Chile HD':'智利极客能量电台·高清','EnerGeek Radio Chile SD':'智利极客能量电台·标清','EnerGeek Fan HD':'极客能量粉丝台·高清','EnerGeek Fan SD':'极客能量粉丝台·标清','EnerGeek Retro HD':'极客能量怀旧台·高清','EnerGeek Retro SD':'极客能量怀旧台·标清',
'Aaj Tak India':'印度今日新闻台','India Today EN':'印度今日新闻·英语','New Delhi TV 24x7 India EN':'新德里电视台24小时·印度·英语','Republic World TV India EN':'印度共和国世界电视台·英语','Arirang TV Corea del Sur EN':'阿里郎电视台·韩国·英语','Al Arabiya Emiratos Árabes Unidos AR':'阿拉伯电视台·阿联酋·阿拉伯语','Medi1 TV Marruecos AR':'摩洛哥Medi1电视台·阿拉伯语','Oman TV AR':'阿曼电视台·阿拉伯语','HispanTV Irán':'伊朗西班牙语电视台',
'3ABN USA':'三天使广播网·美国','3ABN USA EN':'三天使广播网·美国·英语','EWTN USA EN':'永恒之言电视网·美国·英语','CBN News':'CBN新闻台','TBN España':'TBN电视台·西班牙','Solidaria TV':'团结电视台','RTV Vida España':'生命电视台·西班牙','María Visión España y México':'玛利亚视野台·西班牙与墨西哥','Radio María':'玛利亚电台','RTV Diocesana Toledo España':'托莱多教区电视台·西班牙',
'Parlamento de Andalucía':'安达卢西亚议会频道','Parlamento de Galicia':'加利西亚议会频道','Parlamento de La Rioja':'拉里奥哈议会频道','Parlamento de Navarra':'纳瓦拉议会频道','Cortes de Castilla y León':'卡斯蒂利亚-莱昂议会频道','Corts Valencianes':'瓦伦西亚议会频道','Junta General del Principado de Asturias':'阿斯图里亚斯公国全体会议频道','Junta de Castilla y León':'卡斯蒂利亚-莱昂政府频道','Eusko Legebiltzarra':'巴斯克议会频道','Xunta de Galicia':'加利西亚政府频道','Consejo de Gobierno de la Región de Murcia':'穆尔西亚地区政府会议频道',
'Int. Table Soccer Federation':'国际桌式足球联合会频道','Current Time TV':'现时电视台','Classic Arts Showcase EN':'经典艺术展播·英语','Fashion TV':'时尚电视台','Tomorrowland Radio':'明日世界电台','Stadium USA EN':'体育场电视台·美国·英语','V2Beat TV EN':'V2Beat电视台·英语','AKC TV Dogs EN':'美国养犬俱乐部狗狗电视台·英语','Dance TV Estonia':'爱沙尼亚舞蹈电视台','30A Music USA EN':'美国30A音乐台·英语','70-80\'s Italia IT':'意大利七八十年代音乐台·意大利语','4FUN TV Polonia PL':'波兰4FUN电视台·波兰语','7 TeleValencia':'瓦伦西亚七台',
'El País':'国家报','El Confidencial':'机密报','Onda Madrid':'马德里电台','Onda Madrid Deportes':'马德里体育电台','Onda Regional de Murcia':'穆尔西亚地区电台','Onda Regional Música':'穆尔西亚地区音乐电台','Onda Vasca':'巴斯克电台','Radio Galega':'加利西亚电台','Radio Galega Música':'加利西亚音乐电台','Canal Fiesta Radio':'节日频道电台','Flamenco Radio':'弗拉门戈电台','Andalucía Cocina':'安达卢西亚美食台','Canal Sur Radio Música':'南方音乐电台','Radio Andalucía Información':'安达卢西亚新闻电台','Radio 5 Andalucía':'国家电台五台·安达卢西亚','Radio Nacional Andalucía':'国家电台·安达卢西亚','Radio 5 Aragón':'国家电台五台·阿拉贡','Radio Nacional Aragón':'国家电台·阿拉贡','Radio 5 Asturias':'国家电台五台·阿斯图里亚斯','Radio Nacional Asturias':'国家电台·阿斯图里亚斯','Radio 5 Canarias - Las Palmas':'国家电台五台·加那利·拉斯帕尔马斯','Radio 5 Canarias - Santa Cruz de Tenerife':'国家电台五台·加那利·圣克鲁斯','Radio Nacional Canarias':'国家电台·加那利','Radio 5 Cantabria':'国家电台五台·坎塔布里亚','Radio Nacional Cantabria':'国家电台·坎塔布里亚','Radio 5 Castilla y León':'国家电台五台·卡斯蒂利亚-莱昂','Radio Nacional Castilla y León':'国家电台·卡斯蒂利亚-莱昂','Radio 5 Castilla-La Mancha':'国家电台五台·卡斯蒂利亚-拉曼查','Radio Nacional Castilla-La Mancha':'国家电台·卡斯蒂利亚-拉曼查','Radio 5 Catalunya':'国家电台五台·加泰罗尼亚','Radio Nacional Catalunya':'国家电台·加泰罗尼亚','Radio 5 Ceuta':'国家电台五台·休达','Radio Nacional Ceuta':'国家电台·休达','Radio 5 Comunidad Valenciana':'国家电台五台·瓦伦西亚自治区','Radio Nacional Comunidad Valenciana':'国家电台·瓦伦西亚自治区','Radio 5 Extremadura':'国家电台五台·埃斯特雷马杜拉','Radio Nacional Extremadura':'国家电台·埃斯特雷马杜拉','Radio 5 Galicia':'国家电台五台·加利西亚','Radio Nacional Galicia':'国家电台·加利西亚','Radio 5 Islas Baleares':'国家电台五台·巴利阿里群岛','Radio Nacional Islas Baleares':'国家电台·巴利阿里群岛','Radio 5 La Rioja':'国家电台五台·拉里奥哈','Radio Nacional La Rioja':'国家电台·拉里奥哈','Radio 5 Madrid':'国家电台五台·马德里','Radio Nacional Madrid':'国家电台·马德里','Radio 5 Melilla':'国家电台五台·梅利利亚','Radio Nacional Melilla':'国家电台·梅利利亚','Radio 5 Murcia':'国家电台五台·穆尔西亚','Radio Nacional Murcia':'国家电台·穆尔西亚','Radio 5 Navarra':'国家电台五台·纳瓦拉','Radio Nacional Navarra':'国家电台·纳瓦拉','Radio 5 País Vasco':'国家电台五台·巴斯克','Radio Nacional País Vasco':'国家电台·巴斯克','Radio Nacional Perú':'秘鲁国家电台','Radio Nacional de Andorra':'安道尔国家电台','Ràdio Nacional d\'Andorra':'安道尔国家电台',
'Ràdio 4':'加泰罗尼亚四台电台','Ràdio 4 RNE':'国家电台四台','Radio 4':'四台电台',
'Cadena 100 Barcelona':'百台广播·巴塞罗那','Doraemon':'哆啦A梦',
'SER Andorra':'SER电台·安道尔','SER Levante':'SER电台·莱万特','SER Lucena':'SER电台·卢塞纳','SER Luna':'SER电台·卢纳','SER Morón':'SER电台·莫龙','SER Nordés':'SER电台·诺尔德斯','SER Penedès-Garraf':'SER电台·佩内德斯-加拉夫','SER Peñafiel':'SER电台·佩尼亚菲耶尔','SER Principal Monforte':'SER主台·蒙福特','SER Principal Vilalba':'SER主台·比利亚尔瓦','SER Puertollano':'SER电台·普埃尔托利亚诺','SER Rioja':'SER电台·拉里奥哈','SER Roquetas':'SER电台·罗克塔斯','SER Tafalla':'SER电台·塔法利亚','SER Talavera':'SER电台·塔拉韦拉','SER Tarancón':'SER电台·塔兰孔','SER Tierra de Barros':'SER电台·巴罗斯之地','SER Torrelavega':'SER电台·托雷拉韦加','SER Valdepeñas':'SER电台·巴尔德佩尼亚斯','SX3 GEO CAT':'加泰罗尼亚儿童三台','SX3 GEO':'加泰罗尼亚儿童三台','ServusTV WetterPanorama':'Servus电视台·天气全景','Surco Manzanares':'苏尔科电台·曼萨纳雷斯','Surco Tomelloso':'苏尔科电台·托梅略索','TAC 12':'TAC12电视台','TEF':'TEF电视台','TELE 10 Nayarit México':'墨西哥纳亚里特十频道','TG7':'TG7电视台','TVG Cativ@s':'加利西亚电视台·儿童','TVG Mociñ@s':'加利西亚电视台·青年','TVG Pequerrech@s':'加利西亚电视台·幼儿','TVG Universo Castelao':'加利西亚电视台·卡斯特劳宇宙','TVG Xabarin':'加利西亚电视台·沙巴林','TVK Camboya':'柬埔寨电视台','Taronja ràdio':'塔龙哈电台','Teleantioquia Colombia':'安蒂奥基亚电视台·哥伦比亚','Telepacífico Colombia':'太平洋电视台·哥伦比亚','Tevecan 9':'Tevecan九频道','Une Vinalopó':'乌内电台·维纳洛波','Urola TB':'乌罗拉电视台','VOTV':'VOTV电视台','WTV Nicaragua':'W电视台·尼加拉瓜','Xaloa Telebista':'沙洛阿电视台','amb2FM':'amb2调频电台','betevé':'巴塞罗那电视台','betevé ràdio':'巴塞罗那电台','esRadio Arnedo':'自由电台·阿尔内多','etv':'ETV电视台','iPROtv':'iPRO电视台','scannerFM':'扫描调频电台','tvA':'tvA电视台','¡HOLA! Play':'你好!Play频道','ATV Andorra':'安道尔电视台','Antena CEMU':'CEMU天线电台','Beachgrooves':'海滩律动电台','Can10FM':'Can10调频电台','CanalCosta':'海岸频道','Comboi':'Comboi电视台','Condavisión':'孔达维西翁电视台','EsTuTele':'你的电视台','Futsalmafer.tv':'五人制足球电视台','GUKA TB':'GUKA电视台','Motiva':'Motiva电台','Peperadio':'Pepe电台','RAP107':'RAP107电台','Radiogolex':'Radiogolex电台',

'RTL 102.5 Best Italia IT':'RTL102.5最佳台·意大利·意大利语','RTL 102.5 Bro&Sis Italia IT':'RTL102.5兄弟姐妹台·意大利·意大利语','RTL 102.5 Caliente Italia IT':'RTL102.5热辣台·意大利·意大利语','RTL 102.5 Disco Italia IT':'RTL102.5迪斯科台·意大利·意大利语','RTL 102.5 Napulè Italia IT':'RTL102.5那不勒斯台·意大利·意大利语','RTL 102.5 Traffic Italia IT':'RTL102.5路况台·意大利·意大利语','RTL Zeta Italia IT':'RTL泽塔台·意大利·意大利语','RTL 102.5 Italia IT':'RTL102.5电台·意大利·意大利语',
'Redevida Brasil PT':'Rede Vida电视台·巴西·葡萄牙语','Radioacktiva Colombia':'Radioacktiva电台·哥伦比亚','CBN Contemporary':'CBN当代音乐台','COPE Onda Naranja':'COPE电台·橙色电波','COPE Villalba':'COPE电台·比利亚尔瓦','COPE Yecla':'COPE电台·耶克拉','La Jungla Yecla':'丛林电台·耶克拉','Radiolé':'Radiolé音乐电台','RockStar':'摇滚明星电视台','RPA':'阿斯图里亚斯公国电台','RTVCE':'休达广播电视台','LokuraFM':'疯狂调频电台','Antenita':'小天线电视台','Radiofusión':'融合电台','Al cielo con ella (RTVE)':'与她一起上天堂·RTVE剧集','Cuéntame (RTVE)':'告诉我·RTVE剧集','La Promesa (RTVE)':'承诺·RTVE剧集','La Revuelta (RTVE)':'反抗·RTVE节目','RTVE 70 años (RTVE)':'RTVE70周年','Onda Aragonesa':'阿拉贡电波电台','Onda Aranjuez':'阿兰胡埃斯电波电台','Onda Cieza':'锡耶萨电波电台','Onda Fuenlabrada':'丰拉夫拉达电波电台','Onda Medina':'梅迪纳电波电台','Onda Occidental':'西部电波电台','Onda Peñes':'佩涅斯电波电台','Onda Vallekana':'巴列卡斯电波电台','RTV Cardedeu':'卡尔德德乌广播电视台','RTV Mogán':'莫甘广播电视台','Anda Onda Lerma':'莱尔马电波电台','Azuaga Radiofm':'阿苏亚加电台',

'ETB 1 On':'巴斯克电视一台·在线版','ETB 2 On':'巴斯克电视二台·在线版','Esport3':'加泰罗尼亚体育三台','Esport3 GEO':'加泰罗尼亚体育三台','Esport3 GEO CAT':'加泰罗尼亚体育三台',
'NPR USA':'美国国家公共电台','Globovisión Venezuela':'环球视野电视台·委内瑞拉','BFBS Gibraltar':'英军广播电视台·直布罗陀','Das Inselradio':'岛屿电台','DelSol Uruguay':'太阳电台·乌拉圭','America TeVe USA':'美洲电视台·美国','Agrotendencia':'农业趋势电视台','Babyradio':'宝贝电台','MuyBuena':'非常好电台','La 8 Mediterráneo':'八台·地中海','La Flamenca':'弗拉门戈电视台','La Indie':'独立音乐电台','La Que Suena':'流行音乐电台','La Mega Mundial USA':'Mega全球电台·美国','Fórmula Fun':'方程式趣味电台','Fórmula Hit':'方程式热门电台','Factoría de Carnaval':'狂欢节工厂电视台','Inforadio UCM':'马德里康普顿斯大学新闻电台','Paterna Ahora':'帕特纳今日电视台','NORTEvisión':'北方视野电视台','Litoral Oro':'海岸金曲电台','Goiena Eus':'戈耶纳电视台·巴斯克语','28 Kanala':'28频道','Oizmendi TB':'奥伊斯门迪电视台','CBN Cross Country':'CBN乡村音乐台','CBN Praise':'CBN赞美音乐台','CBN Selah':'CBN塞拉音乐台','CBN Superbook':'CBN超级宝贝台','Dial Baladas':'音乐台·民谣','ECO Leganés':'ECO电台·莱加内斯','Ecclesia COPE España':'教会电台·西班牙','Ona La Torre':'Ona电台·拉托雷','Ona Mediterrània':'Ona电台·地中海','Punt 3 Vall Uixó':'三点电视台·巴利乌伊索','Bloomberg Originals EN':'彭博原创·英语','Este Canal TV':'埃斯特频道电视台','La Mueve':'La Mueve电台',
'COPE Axarquía':'COPE电台·阿克萨基亚','COPE Espuña':'COPE电台·埃斯普尼亚','COPE Gran Canaria':'COPE电台·大加那利岛','COPE Jaca':'COPE电台·哈卡','COPE Jumilla':'COPE电台·胡米利亚','COPE Lorca':'COPE电台·洛尔卡','COPE Orense':'COPE电台·奥伦塞','COPE Pirineos':'COPE电台·比利牛斯山','COPE Ribadeo':'COPE电台·里瓦德奥','LOS40 Indalo':'洛斯40音乐电台·因达洛','LOS40 Poniente':'洛斯40音乐电台·蓬尼恩特','RM La Manchuela':'RM电台·拉曼丘埃拉','RM Quintanar del Rey':'RM电台·金塔纳尔德尔雷','RM Requena Utiel':'RM电台·雷克纳-乌铁尔','Onda Algeciras TV':'Onda电视台·阿尔赫西拉斯','Frecuencia Murcia Intereconomía':'穆尔西亚经济电台','Canal 33 Madrid':'33频道·马德里','Radio Carnaval Tenerife':'狂欢节电台·特内里费','Global Radio':'环球电台','Telemiño':'米尼奥电视台','Teleonuba':'韦尔瓦电视台','Telemotril':'莫特里尔电视台','TeleElx':'埃尔切电视台','TeleBilbao':'毕尔巴鄂电视台','TeleGranada':'格拉纳达电视台','TeleToledo':'托莱多电视台','TeleVigo':'维戈电视台','Teleganés':'莱加内斯电视台',
'Cadena 100 Benidorm':'百台广播·贝尼多姆','Cadena 100 Campo de Gibraltar':'百台广播·直布罗陀营地','Cadena 100 Estella':'百台广播·埃斯特利亚','Cadena 100 Gipuzkoa':'百台广播·吉普斯夸','Cadena 100 Vegas Altas':'百台广播·上维加斯',
}

# phrase / word dictionaries, longest first
PHRASES={
'España y México':'西班牙与墨西哥','Castilla y León':'卡斯蒂利亚-莱昂','Castilla-La Mancha':'卡斯蒂利亚-拉曼查','Islas Baleares':'巴利阿里群岛','Illes Balears':'巴利阿里群岛','País Vasco':'巴斯克','C. Valenciana':'瓦伦西亚自治区','Comunidad Valenciana':'瓦伦西亚自治区','C. de Madrid':'马德里自治区','C. Foral de Navarra':'纳瓦拉','R. de Murcia':'穆尔西亚','Costa del Sol':'太阳海岸','Costa Tropical':'热带海岸','Campo de Gibraltar':'直布罗陀营地','Sierra Norte':'北山','Vegas Altas':'上维加斯','Estados Unidos':'美国','Reino Unido':'英国','Corea del Sur':'韩国','Costa Rica':'哥斯达黎加','Puerto Rico':'波多黎各','Emiratos Árabes Unidos':'阿联酋','Guinea Ecuatorial':'赤道几内亚','Macedonia del Norte':'北马其顿','Países Bajos':'荷兰','Nueva Delhi':'新德里','América Latina':'拉丁美洲','Latinoamérica':'拉丁美洲',
'Andalucía':'安达卢西亚','Cataluña':'加泰罗尼亚','Catalunya':'加泰罗尼亚','Galicia':'加利西亚','Aragón':'阿拉贡','Asturias':'阿斯图里亚斯','Cantabria':'坎塔布里亚','Extremadura':'埃斯特雷马杜拉','Canarias':'加那利群岛','Murcia':'穆尔西亚','Navarra':'纳瓦拉','La Rioja':'拉里奥哈','Ceuta':'休达','Melilla':'梅利利亚','Baleares':'巴利阿里群岛','Euskadi':'巴斯克','Andorra':'安道尔','Mónaco':'摩纳哥',
'España':'西班牙','México':'墨西哥','Francia':'法国','Alemania':'德国','Italia':'意大利','Portugal':'葡萄牙','Brasil':'巴西','Argentina':'阿根廷','Colombia':'哥伦比亚','Perú':'秘鲁','Chile':'智利','Venezuela':'委内瑞拉','Cuba':'古巴','Ecuador':'厄瓜多尔','Honduras':'洪都拉斯','Uruguay':'乌拉圭','Paraguay':'巴拉圭','Nicaragua':'尼加拉瓜','Bolivia':'玻利维亚','China':'中国','Japón':'日本','India':'印度','Turquía':'土耳其','Rumanía':'罗马尼亚','Polonia':'波兰','Chequia':'捷克','Croacia':'克罗地亚','Austria':'奥地利','Grecia':'希腊','Ucrania':'乌克兰','Montenegro':'黑山','Albania':'阿尔巴尼亚','Islandia':'冰岛','Catar':'卡塔尔','Irán':'伊朗','Marruecos':'摩洛哥','Estonia':'爱沙尼亚','Singapur':'新加坡','Camboya':'柬埔寨','Bielorrusia':'白俄罗斯','Macau':'澳门','San Marino':'圣马力诺','Gibraltar':'直布罗陀',
# cities
'Madrid':'马德里','Barcelona':'巴塞罗那','Sevilla':'塞维利亚','Valencia':'瓦伦西亚','Málaga':'马拉加','Bilbao':'毕尔巴鄂','Zaragoza':'萨拉戈萨','Granada':'格拉纳达','Córdoba':'科尔多瓦','Alicante':'阿利坎特','Cádiz':'加的斯','Huelva':'韦尔瓦','Jaén':'哈恩','Almería':'阿尔梅里亚','Palma':'帕尔马','Girona':'赫罗纳','Lleida':'莱里达','Tarragona':'塔拉戈纳','Salamanca':'萨拉曼卡','Valladolid':'巴利亚多利德','Vigo':'维戈','Vitoria':'维多利亚','Zamora':'萨莫拉','Ávila':'阿维拉','Burgos':'布尔戈斯','León':'莱昂','Soria':'索里亚','Segovia':'塞戈维亚','Toledo':'托莱多','Teruel':'特鲁埃尔','Cuenca':'昆卡','Guadalajara':'瓜达拉哈拉','Logroño':'洛格罗尼奥','Pamplona':'潘普洛纳','Oviedo':'奥维耶多','Gijón':'希洪','Santander':'桑坦德','San Sebastián':'圣塞瓦斯蒂安','Donostia':'圣塞瓦斯蒂安','Murcia':'穆尔西亚','Cartagena':'卡塔赫纳','Elche':'埃尔切','Castellón':'卡斯特利翁','Albacete':'阿尔瓦塞特','Badajoz':'巴达霍斯','Cáceres':'卡塞雷斯','Mérida':'梅里达','Huesca':'韦斯卡','Lugo':'卢戈','Ourense':'奥伦塞','Pontevedra':'蓬特韦德拉','Coruña':'拉科鲁尼亚','Ferrol':'费罗尔','Santiago':'圣地亚哥','Palencia':'帕伦西亚','Avilés':'阿维莱斯','Jerez':'赫雷斯','Marbella':'马贝拉','Alcoy':'阿尔科伊','Benidorm':'贝尼多姆','Denia':'德尼亚','El Ejido':'埃尔埃希多','Motril':'莫特里尔','Linares':'利纳雷斯','Úbeda':'乌贝达','Andújar':'安杜哈尔','Ronda':'龙达','Antequera':'安特克拉','Jódar':'霍达尔','Baza':'巴萨','Guadix':'瓜迪斯','Loja':'洛哈','Mijas':'米哈斯','Estepona':'埃斯特波纳','Fuengirola':'丰希罗拉','Torremolinos':'托雷莫利诺斯','Manilva':'马尼尔瓦','Vélez':'贝莱斯','Málaga':'马拉加','Tenerife':'特内里费','Las Palmas':'拉斯帕尔马斯','Mallorca':'马略卡岛','Menorca':'梅诺卡岛','Ibiza':'伊维萨岛','Formentera':'福门特拉岛','Lanzarote':'兰萨罗特岛','Fuerteventura':'富埃特文图拉岛','La Palma':'拉帕尔马岛','La Gomera':'拉戈梅拉岛','El Hierro':'耶罗岛',
'Tudela':'图德拉','Estella':'埃斯特利亚','Haro':'阿罗','Calahorra':'卡拉奥拉','Miranda':'米兰达','Aranda':'阿兰达','Bierzo':'比耶尔索','Ponferrada':'蓬费拉达','Vega Baja':'下维加','Sagunto':'萨贡托','Gandia':'甘迪亚','Xàtiva':'哈蒂瓦','Alzira':'阿尔西拉','Ontinyent':'翁蒂年特','Orihuela':'奥里韦拉','Villena':'比列纳','Elda':'埃尔达','Alcoy':'阿尔科伊','Benidorm':'贝尼多姆','Torrevieja':'托雷维耶哈','Vinaròs':'比纳罗斯','Reus':'雷乌斯','Terrassa':'特拉萨','Sabadell':'萨瓦德尔','Mataró':'马塔罗','Granollers':'格拉诺列尔斯','Manresa':'曼雷萨','Vic':'维克','Olot':'奥洛特','Figueres':'菲格雷斯','Badalona':'巴达洛纳','Lleida':'莱里达','Tortosa':'托尔托萨','Vendrell':'本德雷利','Tarragona':'塔拉戈纳','Sitges':'锡切斯','Vilanova':'比拉诺瓦','Vilafranca':'比拉弗兰卡','Igualada':'伊瓜拉达','Ripoll':'里波利','Ripollet':'里波列特','Mollet':'莫列特','Cerdanyola':'塞尔达尼奥拉','Sant Boi':'圣包伊','Vallès':'巴列斯','Empordà':'恩波尔达','Girona':'赫罗纳','Lleida':'莱里达',
'Lorca':'洛尔卡','Orense':'奥伦塞','Ourense':'奥伦塞','Jaca':'哈卡','Jumilla':'胡米利亚','Axarquía':'阿克萨基亚','Espuña':'埃斯普尼亚','Gran Canaria':'大加那利岛','Pirineos':'比利牛斯山','Ribadeo':'里瓦德奥','Poniente':'蓬尼恩特','Indalo':'因达洛','Algeciras':'阿尔赫西拉斯','Leganés':'莱加内斯','Caravaca':'卡拉瓦卡','Mediterráneo':'地中海','Mediterrània':'地中海','Originals':'原创','TeVe':'电视','America':'美洲','Kanala':'频道','Manchuela':'拉曼丘埃拉','Uixó':'乌伊索','Vall':'山谷','Eus':'巴斯克语','On':'在线版','Barça':'巴萨','Mundial':'全球','Fun':'趣味','Hit':'热门','Oro':'金曲','Norte':'北部',
'Alcázar':'阿尔卡萨尔','Arosa':'阿罗萨','Asón':'阿松','Azul':'阿苏尔','Baixo Miño':'下米尼奥','Barbastro':'巴尔瓦斯特罗','Calatayud':'卡拉塔尤德','Castilla':'卡斯蒂利亚','Castro Urdiales':'卡斯特罗-乌尔迪亚莱斯','Comarca':'县区','Dénia':'德尼亚','Ebre':'埃布罗','Eibar':'埃瓦尔','Henares':'埃纳雷斯','Irun':'伊伦','Janda':'汉达','Motilla':'莫蒂利亚','Villalba':'比利亚尔瓦','Yecla':'耶克拉','Aranjuez':'阿兰胡埃斯','Cieza':'锡耶萨','Fuenlabrada':'丰拉夫拉达','Medina':'梅迪纳','Occidental':'西部','Peñes':'佩涅斯','Vallekana':'巴列卡斯','Aragonesa':'阿拉贡','Aljarafe':'阿尔哈拉费','Arcos':'阿尔科斯','Rota':'罗塔','San Fernando':'圣费尔南多','Chiclana':'奇克拉纳','Cardedeu':'卡尔德德乌','Mogán':'莫甘','Lerma':'莱尔马','Azuaga':'阿苏亚加','Andorra':'安道尔','Jungla':'丛林','Onda':'电波',
'Puertollano':'普埃尔托利亚诺','Chill Out':'舒缓音乐',
# generic words
'Televisión':'电视','Televisió':'电视','Radio':'电台','Ràdio':'电台','Irratia':'电台','Noticias':'新闻','Notícies':'新闻','Música':'音乐','Musika':'音乐','Deportes':'体育','Cine':'电影','Cocina':'美食','Infantil':'儿童','Religioso':'宗教','Religiosos':'宗教','Informativos':'新闻','Musicales':'音乐','Generalistas':'综合','Deportivos':'体育','Internacional':'国际','Internacionales':'国际','Nacional':'国家','Regional':'地区','Local':'地方','Cultural':'文化','Cultura':'文化','Clásica':'古典','Clásico':'经典','Classic':'经典','Dance':'舞曲','Urban':'都市','Latino':'拉丁','Latina':'拉丁','Pop':'流行','Rock':'摇滚','Jazz':'爵士','Flamenco':'弗拉门戈','Fiesta':'节日','Eventos':'活动','Parlamento':'议会','Gobierno':'政府','Universidad':'大学','Universitaria':'大学','Universitario':'大学','Municipal':'市政','Comarcal':'县区','Costa':'海岸','Sierra':'山区','Mar':'海','Islas':'群岛','Isla':'岛','Norte':'北部','Sur':'南部','Este':'东部','Oeste':'西部','Central':'中央','Capital':'首都','Ciudad':'城市','Pueblo':'小镇','Villa':'镇','Valle':'山谷','Río':'河','Lago':'湖','Monte':'山','Playa':'海滩','Puerto':'港口','Aeropuerto':'机场','Fútbol':'足球','Baloncesto':'篮球','Tenis':'网球','Motor':'赛车','Toros':'斗牛','Salud':'健康','Economía':'经济','Negocios':'商业','Política':'政治','Historia':'历史','Documental':'纪录片','Documentary':'纪录片','Series':'剧集','Novelas':'小说','Humor':'幽默','Entretenimiento':'娱乐','Ocio':'休闲','Viajes':'旅行','Travel':'旅行','Naturaleza':'自然','Ciencia':'科学','Tecnología':'科技','Educación':'教育','Infantil':'儿童','Juvenil':'青少年','Familiar':'家庭','Moda':'时尚','Belleza':'美容','Salud':'健康','Cocina':'美食','Recetas':'食谱','Jardín':'园艺','Mascotas':'宠物','Animales':'动物','Coches':'汽车','Motos':'摩托','Deporte':'体育','Aventura':'冒险','Misterio':'神秘','Terror':'恐怖','Comedia':'喜剧','Drama':'剧情','Acción':'动作','Romance':'爱情','Fantasía':'奇幻','Animación':'动画','Anime':'动漫','Dibujos':'动画','Cuentos':'故事','Nanas':'摇篮曲','Navidad':'圣诞','Christmas':'圣诞','Gospel':'福音','Cristiano':'基督教','Católico':'天主教','Iglesia':'教会','Biblia':'圣经','Oración':'祈祷','Misa':'弥撒','Evangelio':'福音','Alabanza':'赞美','Adoración':'敬拜',
'Canal':'频道','Canales':'频道','Cadena':'广播网','Emisora':'电台','Estación':'电台','Frecuencia':'频率','Señal':'信号','Red':'网络','Grupo':'集团','Media':'传媒','Tele':'电视','TV':'电视','FM':'调频','AM':'中波','DAB':'数字广播','HD':'高清','SD':'标清','GEO':'地区限定','CAT':'加泰罗尼亚语','EN':'英语','FR':'法语','DE':'德语','IT':'意大利语','PT':'葡萄牙语','AR':'阿拉伯语','NL':'荷兰语','PL':'波兰语','RO':'罗马尼亚语','ES':'西班牙语','EU':'巴斯克语','GL':'加利西亚语','CA':'加泰罗尼亚语','VA':'瓦伦西亚语',
'USA':'美国','UK':'英国','EEUU':'美国',
'De':'','Del':'','En':'','Con':'与','Para':'为','Por':'·',
'Uno':'一','Dos':'二','Tres':'三','Cuatro':'四','Cinco':'五','Seis':'六','Siete':'七','Ocho':'八','Nueve':'九','Diez':'十','Once':'十一','Doce':'十二',
'Primera':'一','Segunda':'二','Tercera':'三','Primero':'一','Segundo':'二','Tercero':'三',
'1':'1','2':'2','3':'3','4':'4','5':'5','6':'6','7':'7','8':'8','9':'9','10':'10',
'News':'新闻','Music':'音乐','Sports':'体育','Movies':'电影','Kids':'儿童','Documentary':'纪录片','Live':'直播','Channel':'频道','Radio':'电台','Television':'电视','International':'国际','National':'国家','World':'世界','Today':'今日','Now':'现在','Plus':'加','Extra':'额外','Classic':'经典','Gold':'金曲','Hits':'热曲','Oldies':'怀旧金曲','Retro':'怀旧','Remember':'怀旧','Love':'爱情','Dance':'舞曲','House':'浩室','Techno':'电子','Trance':'迷幻','Chill':'舒缓','Ambient':'氛围','Deep':'深层','Hard':'硬核','Latin':'拉丁','Fiesta':'派对','Party':'派对','Summer':'夏日','Winter':'冬日','Night':'夜晚','Day':'白天','Morning':'早晨','Evening':'傍晚','Weekend':'周末',
}

GROUP_MAP={
'Generalistas':'综合台','C. Foral de Navarra':'纳瓦拉','Cantabria':'坎塔布里亚','La Rioja':'拉里奥哈','Melilla':'梅利利亚','P. de Asturias':'阿斯图里亚斯','R. de Murcia':'穆尔西亚','Radio_Ceuta':'休达电台','Radio_Deportivas':'体育电台','Radio_Infantiles':'儿童电台','Radio_Melilla':'梅利利亚电台','Deportivos Int.':'国际体育台','Int. África':'国际·非洲','Informativos':'新闻台','Deportivos':'体育台','Musicales':'音乐台','Infantiles':'儿童台','Religiosos':'宗教台','Eventuales':'临时活动台',
'Andalucía':'安达卢西亚','Cataluña':'加泰罗尼亚','Galicia':'加利西亚','País Vasco':'巴斯克地区','C. Valenciana':'瓦伦西亚自治区','Castilla y León':'卡斯蒂利亚-莱昂','Castilla-La Mancha':'卡斯蒂利亚-拉曼查','C. de Madrid':'马德里自治区','Canarias':'加那利群岛','Illes Balears':'巴利阿里群岛','Extremadura':'埃斯特雷马杜拉','Aragón':'阿拉贡','Radio_Andalucía':'安达卢西亚电台','Radio_C. Valenciana':'瓦伦西亚自治区电台','Radio_Cataluña':'加泰罗尼亚电台','Radio_Castilla y León':'卡斯蒂利亚-莱昂电台','Radio_C. de Madrid':'马德里自治区电台','Radio_Internacional':'国际电台','Radio_Galicia':'加利西亚电台','Radio_País Vasco':'巴斯克电台','Radio_Musicales':'音乐电台','Radio_Castilla-La Mancha':'卡斯蒂利亚-拉曼查电台','Radio_Aragón':'阿拉贡电台','Radio_Canarias':'加那利电台','Radio_R. de Murcia':'穆尔西亚电台','Radio_P. de Asturias':'阿斯图里亚斯电台','Radio_Cantabria':'坎塔布里亚电台','Radio_Extremadura':'埃斯特雷马杜拉电台','Radio_Illes Balears':'巴利阿里群岛电台','Radio_Populares':'大众电台','Radio_C. Foral de Navarra':'纳瓦拉电台','Radio_La Rioja':'拉里奥哈电台','Int. América':'国际·美洲','Int. Europa':'国际·欧洲','Int. Asia':'国际·亚洲','Int. Otros':'国际·其他',
}

def translate(name):
    if name in EXACT:
        return EXACT[name]
    # prefix brands
    if name.startswith('3Cat '):
        rest=name[4:].strip()
        base='加泰罗尼亚3Cat'
        if rest:
            sub=translate(rest) if rest not in ('GEO','CAT') else None
            if sub: base=base+'·'+sub
            else:
                r2=rest
                for p in sorted(PHRASES.keys(), key=len, reverse=True):
                    if PHRASES[p]: r2=re.sub(r'(?<!\w)'+re.escape(p)+r'(?!\w)', PHRASES[p], r2)
                r2=re.sub(r'\s+',' ',r2).strip(' ·')
                if any('\u4e00'<=c<='\u9fff' for c in r2): base=base+'·'+r2
        return base
    if name.startswith('Onda Cero'):
        rest=name[len('Onda Cero'):].strip()
        base='零点电台'
        if rest:
            r2=rest
            for p in sorted(PHRASES.keys(), key=len, reverse=True):
                if PHRASES[p]: r2=re.sub(r'(?<!\w)'+re.escape(p)+r'(?!\w)', PHRASES[p], r2)
            r2=re.sub(r'\s+',' ',r2).strip(' ·')
            if r2: base=base+'·'+r2
        return base
    if name in ('33 GEO','33 GEO CAT','33TV'):
        return '加泰罗尼亚33台'
    if name.startswith('Esport3'):
        return '加泰罗尼亚体育三台'
    m=re.match(r'^(\d+)TV\s+(.+)$', name)
    if m:
        place=m.group(2)
        p2=place
        for ph in sorted(PHRASES.keys(), key=len, reverse=True):
            if PHRASES[ph]: p2=re.sub(r'(?<!\w)'+re.escape(ph)+r'(?!\w)', PHRASES[ph], p2)
        p2=re.sub(r'\s+',' ',p2).strip(' ·')
        if p2 and p2!=place: return m.group(1)+'台·'+p2
        if any('\u4e00'<=c<='\u9fff' for c in p2): return m.group(1)+'台·'+p2
        return m.group(1)+'台·'+place
    # split trailing geo/lang/quality tokens
    tokens=name.split()
    suffix_notes=[]
    core=tokens[:]
    # peel trailing tokens that are in suffix sets
    while core:
        t=core[-1]
        if t in ('GEO','CAT','HD','SD','EN','FR','DE','IT','PT','AR','NL','PL','RO'):
            suffix_notes.insert(0, PHRASES.get(t,t))
            core.pop()
        elif t in ('USA','México','Francia','Alemania','Italia','Portugal','Brasil','Argentina','Colombia','Perú','Chile','Venezuela','Cuba','Ecuador','Honduras','Costa Rica','Puerto Rico','Uruguay','Paraguay','Nicaragua','China','Japón','India','Turquía','Rumanía','Polonia','Chequia','Croacia','Austria','Grecia','Ucrania','Montenegro','Albania','Islandia','Catar','Irán','Marruecos','Estonia','Singapur','Camboya','Bielorrusia','Andorra','Mónaco','San Marino','Gibraltar','España'):
            suffix_notes.insert(0, PHRASES.get(t,t))
            core.pop()
        else:
            break
    core_str=' '.join(core)
    if core_str in EXACT:
        base=EXACT[core_str]
        if suffix_notes:
            base=base+'·'+'·'.join(suffix_notes)
        return base
    # phrase replacement longest first, whole-word/phrase only (\b) to avoid breaking Yecla/Puertollano etc.
    result=core_str
    for phrase in sorted(PHRASES.keys(), key=len, reverse=True):
        if not PHRASES[phrase]:
            continue
        result=re.sub(r'(?<!\w)'+re.escape(phrase)+r'(?!\w)', PHRASES[phrase], result)
    # clean empty article leftovers / double spaces
    result=re.sub(r'\s+',' ',result).strip()
    # remove leading '·' etc
    result=result.strip(' ·')
    has_cn=any('\u4e00'<=c<='\u9fff' for c in result)
    if not has_cn:
        return None
    # add type suffix if original indicates radio/tv and result lacks it
    low=name
    if ('Radio' in low or 'Ràdio' in low or 'Irratia' in low or re.search(r'\bFM\b',low) or 'FM' in low) and '电台' not in result and '广播' not in result:
        result=result+'电台'
    elif ('TV' in low or 'Televisión' in low or 'Televisió' in low) and '电视' not in result:
        result=result+'电视台'
    elif 'Canal' in low and '频道' not in result and '台' not in result:
        result=result+'频道'
    if suffix_notes:
        # avoid duplicating if already in result
        extra=[s for s in suffix_notes if s not in result]
        if extra:
            result=result+'·'+'·'.join(extra)
    # tidy: remove "·电台" weird, collapse
    result=result.replace('··','·').strip('· ')
    return result

lines=open(SRC,encoding='utf-8').read().splitlines()
out=[]
translated=0; kept=0; distinct_trans=set(); distinct_kept=set()
samples=[]
for line in lines:
    if line.startswith('#EXTINF'):
        # group-title translate
        def repl_group(m):
            g=m.group(1)
            return 'group-title="%s"'%GROUP_MAP.get(g,g)
        line2=re.sub(r'group-title="([^"]*)"', repl_group, line)
        # display name after last comma
        idx=line2.rfind(',')
        disp=line2[idx+1:].strip()
        cn=translate(disp)
        if cn and cn!=disp:
            new_disp=f"{cn} ({disp})"
            line2=line2[:idx+1]+new_disp
            translated+=1; distinct_trans.add(disp)
            if len(samples)<100:
                samples.append((disp,new_disp))
        else:
            kept+=1; distinct_kept.add(disp)
        out.append(line2)
    else:
        out.append(line)
open(DST,'w',encoding='utf-8').write('\n'.join(out)+'\n')
print(f"total EXTINF: {translated+kept}  translated: {translated}  kept: {kept}  coverage: {translated/(translated+kept):.1%}")
print(f"distinct translated: {len(distinct_trans)} distinct kept: {len(distinct_kept)}")
print("--- kept distinct sample (first 80) ---")
for n in sorted(distinct_kept)[:80]:
    print(n)
print("--- samples ---")
for a,b in samples[:25]:
    print(a,'=>',b)
# verify URLs unchanged
import hashlib
def urls(p):
    return [l for l in open(p,encoding='utf-8').read().splitlines() if l.startswith('http')]
print("URLs same:", urls(SRC)==urls(DST), len(urls(SRC)))
