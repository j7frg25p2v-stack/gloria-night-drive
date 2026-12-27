// Only things that can be ordered. price p: {v,c} for the item, k marks a kit that is paid once. Seen in December 2026; IMC Shop pages still show 8% tax, so those prices are old.
export const L={
 kb:['K-Break Complete, до рестайлинга, Yahoo Shopping','https://store.shopping.yahoo.co.jp/chrono/10009941.html'],
 kbi:['K-Break Complete по деталям, IMC Shop','https://www.imcshop.com/nissan/aero/1010370270.htm'],
 eu:['Aimgain Euro Edition, до рестайлинга, IMC Shop','https://www.imcshop.com/nissan/aero/1010010113.htm'],
 jp:['Junction Produce, полный комплект, до рестайлинга','https://store.shopping.yahoo.co.jp/junction-produce/gra-33-00.html'],
 jpw:['Junction Produce, крыло, до рестайлинга','https://store.shopping.yahoo.co.jp/junction-produce/gra-33-08.html'],
 jpr:['Junction Produce, раздел Y33','https://www.junction-produce.co.jp/html/products/list.php?category_id=75'],
 us:['EUROU, 3 накладки для Gran Turismo, Amazon Japan','https://www.amazon.co.jp/dp/B00T1ASWGO'],
 flap:['Craftech, пара пластин под пороги, IMC Shop','https://www.imcshop.com/general/exterior/1010470018.htm'],
 flare:['Origin Labo +50 мм для 4 дверей, DriftShop','https://www.driftshop.com/origin-labo-universal-fender-flares-4door.html'],
 gt:['Универсальное карбоновое крыло для седана, eBay','https://www.ebay.com/itm/144935561109'],
 ti:['MOORE, титановая банка 115 мм для Y33','https://store.shopping.yahoo.co.jp/moore/ti-zees-0049.html'],
 mari:['Mariandel Circle Dual для Y33, Yahoo Shopping','https://shopping.yahoo.co.jp/search/%E3%82%BB%E3%83%89%E3%83%AA%E3%83%83%E3%82%AFy33%E3%83%9E%E3%83%95%E3%83%A9%E3%83%BC/0/2/'],
 ssr:['SSR Formula Mesh 18×9.5, 5×114.3','https://www.threepiece.us/ssr-formula-mesh-5x114-3-18x9-5-3-md-disk-fm-silver/'],
 te:['RAYS TE37 Saga S-Plus 18×9.5 +38, 5×114.3','https://www.systemmotorsports.com/collections/volk-racing-5x114-3'],
 xv:['Work VS-XV, 5×114.3','https://www.threepiece.us/work-vs-xv-5x114-3-18x8-5-34-a-disk-silky-rich-silver/'],
 coil:['Silver’s Neomax для Cedric/Gloria Y33','https://www.urotuning.com/products/silvers-neomax-coilover-kit-nissan-cedric-gloria-y33-1996-2001-sn1049'],
 air:['Aimgain Sedan Air Damper для Y33, IMC Shop','https://www.imcshop.com/nissan/sus/1040010061.htm'],
 brake:['Тормоза AP Racing (реплика) для Y33','https://stancebazztards.ru/tormoznay-tyning-sistema-ap-racing-repl-nissan-gloria-y33-1995-1999-ap9202-4-porsny-zadnei-osi-diski-300-330-x-28-mm-ap9202-zad'],
 ever:['Garage Evergreen, переделка фар на заказ','https://garage-evergreen.com/00oneoff/01pricelist'],
 yel:['Жёлтая плёнка для фар, Ozon','https://www.ozon.ru/category/zheltaya-plenka-dlya-far/'],
 hsm:['Tint+ для фар Gran Turismo Y33, DCP Store','https://cart.dcpstore.net/ca6/190/'],
 tsm:['Tint+ для фонарей Gran Turismo Y33, DCP Store','https://cart.dcpstore.net/ca6/205/'],
 cry:['Garage Evergreen, кристальные фонари Y33','https://garage-evergreen.com/c-899'],
 oem:['Оригинальные детали Gloria Y33, Yahoo Auctions','https://auctions.yahoo.co.jp/search/search/y33%20%E3%82%B0%E3%83%AD%E3%83%AA%E3%82%A2%20%E7%B4%94%E6%AD%A3/2084005255/'],
 film:['Готовый раскрой плёнки для Y33, Rakuten','https://search.rakuten.co.jp/search/mall/y33%E3%82%B0%E3%83%AD%E3%83%AA%E3%82%A2+%E3%82%B9%E3%83%A2%E3%83%BC%E3%82%AF%E3%83%95%E3%82%A3%E3%83%AB%E3%83%A0/']};
const y=v=>({v,c:'¥'}),d=v=>({v,c:'$'}),KJ={v:363000,c:'¥',k:'jp'},KB={v:329719,c:'¥',k:'kb'},OLD=' Цена из старого прайса, сейчас, скорее всего, выше.',KU={v:69800,c:'¥',k:'us'};
export const COLORS=[['#171d29','Как сейчас, тёмно-синий'],['#07080a','Чёрный'],['#e9e9e4','Белый перламутр'],['#8d9297','Серебро'],['#3c4044','Графит'],['#4a0f16','Вишня'],['#0f2f28','Тёмно-зелёный'],['#43305c','Midnight purple'],['#1d4c8f','Синий'],['#8a7a62','Шампань'],['#b3261e','Красный'],['#6b7a80','Серый nardo']];
// each option: [id, name, note, price, link key]
export const TABS=[
 ['kit','Обвес',[
  ['front','Передний бампер','front',[['gt','Родной GT','Стоит на машине сейчас.'],['kb','K-Break Complete','Круглые туманки, жабры рядом, проём с ламелями и ровная юбка. По бокам выпуклый молдинг. Туманки отдельно.',KB,'kb'],['eu','Aimgain Euro Edition','Два узких проёма с сеткой, изогнутые жабры и овальные туманки. Туманки отдельно.'+OLD,y(69030),'eu'],['jp','Junction Produce','Верх остаётся родным, вместе с туманками. Снизу вогнутая юбка с вылетом на углах.',KJ,'jp']]],
  ['lip','Губа на родной бампер','front',[['none','Нет',''],['paint','Накладка EUROU','Из набора на родные бамперы: перед, пороги, зад. Самый дешёвый путь. Фото набора я не видел, форма примерная.',KU,'us']],c=>c.front==='gt'?'':'Накладка рассчитана на родной бампер.'],
  ['side','Пороги','side',[['gt','Родные',''],['kb','K-Break Complete','Наклонная полка с чётким нижним краем.',KB,'kb'],['eu','Aimgain Euro Edition','Плавный переход от двери и тонкая линия, общая с бамперами.'+OLD,y(60400),'eu'],['jp','Junction Produce','Пороги и накладки на двери со ступеньками.',KJ,'jp'],['us','Накладки EUROU','Из того же набора, что и губа. Форма примерная.',KU,'us']]],
  ['rear','Задний бампер','rear',[['gt','Родной',''],['kb','K-Break Complete','Молдинг по кругу, низкие углы и приподнятая середина. Выхлоп слева.',KB,'kb'],['eu','Aimgain Euro Edition','Гладкий, с вырезами под две трубы. Есть вариант под одну.'+OLD,y(69030),'eu'],['jp','Junction Produce','Верх родной, снизу вогнутая юбка с круглым вырезом слева.',KJ,'jp']]],
  ['rlip','Юбка на родной задний','rear',[[0,'Нет',''],[1,'Накладка EUROU','Из того же набора. Форма примерная.',KU,'us']],c=>c.rear==='gt'?'':'Накладка рассчитана на родной задний бампер.'],
  ['blade','Пластины под пороги','side',[[0,'Нет',''],[1,'Craftech','Универсальные чёрные пластины, подходят под любые пороги.',y(22000),'flap']]],
  ['wide','Расширители арок','wheel',[['none','Нет',''],['black','Origin Labo, чёрные','Универсальные для 4 дверей, плюс 50 мм. Стеклопластик, крепятся к крылу. Нужны диски шире или проставки.',{v:180,c:'€'},'flare'],['paint','Origin Labo, в цвет','Те же, окрашенные в цвет кузова.',{v:180,c:'€'},'flare']]]]],
 ['aero','Аэро',[
  ['spoiler','Крышка багажника','rear',[['none','Нет',''],['kb','Лип K-Break','Низкая накладка по кромке крышки.',y(52800),'kbi'],['jp','Крыло Junction Produce','Низкое крыло во всю ширину багажника. Входит в полный комплект.',y(60500),'jpw'],['gt','GT-крыло, карбон','Универсальное, на стойках. Крышку придётся сверлить.',d(325),'gt']]],
  ['roof','Козырёк заднего стекла','rear',[['none','Нет',''],['paint','JP, стеклопластик','Козырёк Junction Produce для машин до рестайлинга, в цвет.',y(41800),'jpr'],['carbon','JP, карбон','Тот же козырёк, карбон под лаком.',y(63800),'jpr']]],
  ['hoodsp','Накладка на капот','hood',[['none','Нет',''],['paint','JP, стеклопластик','Полоса Junction Produce у задней кромки капота, прикрывает дворники.',y(41800),'jpr'],['carbon','JP, карбон','Та же полоса, карбон под лаком.',y(63800),'jpr']]],
  ['exhaust','Выхлоп','exh',[['stock','Родной','Две тонкие трубы слева.'],['kbw','K-Break KB-W Burst','Два овала слева, сделан под бампер K-Break.'+OLD,y(78880),'kbi'],['oval','Aimgain DS-class','Овалы 110 мм по бокам. Не ставится на машины с HICAS.'+OLD,y(121330),'eu'],['twin','Mariandel Circle Dual','По две круглые трубы с каждой стороны, под заказ.',y(65529),'mari'],['ti','MOORE, титан 115 мм','Одна большая труба с синим отливом.',y(65450),'ti']]]]],
 ['wheels','Колёса',[
  ['wheel','Диски','wheel',[['five','Твои пятилучевые','Стоят сейчас. Можно перекрасить.'],['mesh','SSR Formula Mesh','Сетка с полкой, 18×9.5, 5×114.3. Цена за четыре.',d(3800),'ssr'],['six','RAYS TE37 Saga','Шесть лучей, 18×9.5 +38, бронза. Цена за четыре.',d(4508),'te'],['fin','Work VS-XV','Пятнадцать спиц с провалом к центру, 18–20″. Цена за четыре 18×8.5.',d(3024),'xv']]],
  ['rim','Отделка','wheel',[['black','Чёрный мат'],['gloss','Чёрный глянец'],['blacklip','Чёрный, полка блеск'],['silverlip','Серебро, полка блеск'],['silver','Серебро'],['gun','Графит'],['bronze','Бронза'],['white','Белый']].map(o=>[...o,'']),,{five:['black','gloss','blacklip','silver','silverlip','gun','bronze','white'],mesh:['silverlip'],six:['bronze'],fin:['silverlip','gun','blacklip']}],
  ['dia','Диаметр','wheel',[[18,'18″','Шина 225/40 R18, наружный размер почти как у завода.'],[19,'19″','Шина 235/35 R19.'],[20,'20″','Низкий профиль, нужна аккуратная дорога.']],,{five:[18],mesh:[18],six:[18],fin:[18,19,20]}],
  ['RANGE','Ширина и вылет','wheel',[['width','Ширина диска',7.5,11,.5,v=>v.toFixed(1).replace('.',',')+'J'],['track','Край диска от оси машины',.82,.935,.005,v=>Math.round(v*1000)+' мм']]],
  ['RANGE','Посадка','side',[['rideF','Клиренс спереди',-.06,.045,.005,v=>(v>0?'+':'')+Math.round(v*1000)+' мм'],['rideR','Клиренс сзади',-.06,.045,.005,v=>(v>0?'+':'')+Math.round(v*1000)+' мм'],['camF','Развал спереди',-9,0,.5,v=>v.toFixed(1).replace('.',',')+'°'],['camR','Развал сзади',-9,0,.5,v=>v.toFixed(1).replace('.',',')+'°']]],
  ['susp','Чем опустить','side',[['now','Как сейчас',''],['coil','Silver’s Neomax','Койловеры для Y33. Уточни, вварные ли передние стойки.',d(1399),'coil'],['air','Aimgain, пневма','Полный комплект для Y33: стоит на полу, едет на нормальной высоте.'+OLD,y(777600),'air']]],
  ['brake','Тормоза','wheel',[['stock','Родные',''],['big','AP Racing, 4 поршня','Реплика для Y33, диск 330 мм. Цену продавец не показывает.',null,'brake']]],
  ['COLOR','Цвет суппортов','wheel','brakeColor',[['#a3161d','Красный'],['#c99700','Жёлтый'],['#c9ccd0','Серебро'],['#111214','Чёрный']]]]],
 ['light','Свет',[
  ['optic','Фары','front',[['stock','Родные квадро',''],['lens','Линзы и кольца','Мастерская переделывает твои фары: линза, светящееся кольцо, чёрная маска. Их пример на Cima стоил 150 000 ¥.',y(150000),'ever'],['smoke','Дымчатая плёнка','Раскрой точно под фары Gran Turismo. На дороге такое незаконно.',null,'hsm'],['yellow','Жёлтая плёнка','Фары и туманки в стиле 90-х.',{v:440,c:'₽'},'yel']]],
  ['grille','Решётка','front',[['mesh','Чёрная сетка','Стоит на машине сейчас, без эмблемы.'],['oem','Заводская с хромом','Та же сетка в хромовой рамке, с эмблемой. Только б/у.',null,'oem']]],
  ['tail','Задние фонари','rear',[['stock','Родные',''],['crystal','Кристальные','Мастерская убирает рифление внутри твоих фонарей.',y(21800),'cry'],['smoke','Дымчатая плёнка','Раскрой точно под фонари Gran Turismo.',y(3500),'tsm']]],
  ['tint','Тонировка','side',[['light','Как сейчас',''],['none','Без плёнки',''],['mid','Задняя полусфера','Готовый раскрой на задние стёкла.',y(3520),'film'],['dark','По кругу','По ГОСТу передние стёкла пропускают не меньше 70% света.',y(3520),'film']]]]],
 ['paint','Цвет',[
  ['COLOR','Кузов','hero','color',COLORS],
  ['finish','Покрытие','hero',[['metal','Металлик','Как сейчас.'],['gloss','Глянец без зерна',''],['pearl','Перламутр',''],['satin','Сатин','Обычно это плёнка.'],['matte','Матовый','Обычно это плёнка.']]]]]];
export const NOW={front:'gt',lip:'none',side:'gt',blade:0,rear:'gt',rlip:0,wide:'none',spoiler:'none',roof:'none',hoodsp:'none',exhaust:'stock',wheel:'five',rim:'black',dia:18,width:9,track:.868,rideF:.012,rideR:.012,camF:-1,camR:-1.5,susp:'now',brake:'stock',brakeColor:'#a3161d',optic:'stock',grille:'mesh',tail:'stock',tint:'light',color:'#171d29',finish:'metal'};
export const PRESETS=[['now','Как сейчас','Твоя машина с фото',NOW],
 ['kb','K-Break','Строгий японский комплект',{...NOW,front:'kb',side:'kb',rear:'kb',spoiler:'kb',exhaust:'kbw',wheel:'mesh',rim:'silverlip',width:9.5,track:.872,rideF:-.018,rideR:-.018,camF:-3,camR:-3,susp:'coil',tint:'mid'}],
 ['eu','Aimgain','Гладкий, под две трубы',{...NOW,front:'eu',side:'eu',rear:'eu',spoiler:'kb',exhaust:'oval',grille:'oem',wheel:'fin',rim:'silverlip',dia:19,width:9.5,track:.872,rideF:-.03,rideR:-.03,camF:-4,camR:-4.5,susp:'air',tint:'dark'}],
 ['jp','Junction Produce','VIP с крылом и юбками',{...NOW,front:'jp',side:'jp',rear:'jp',spoiler:'jp',roof:'paint',exhaust:'ti',grille:'oem',rim:'silverlip',dia:18,width:9.5,track:.872,rideF:-.02,rideR:-.02,camF:-3,camR:-3.5,susp:'coil',tint:'mid'}],
 ['drift','Дрифт','Расширители, TE37, крыло',{...NOW,lip:'paint',side:'us',rlip:1,blade:1,wide:'black',spoiler:'gt',exhaust:'ti',wheel:'six',rim:'bronze',width:10,track:.922,rideF:-.012,rideR:-.006,camF:-4.5,camR:-1.5,susp:'coil',brake:'big',brakeColor:'#c99700',optic:'yellow',tail:'smoke'}],
 ['soft','Недорого','Накладки, лип, свои диски',{...NOW,lip:'paint',side:'us',rlip:1,spoiler:'kb',rim:'blacklip',rideF:-.014,rideR:-.014,camF:-2,camR:-2.5,susp:'coil',tail:'smoke',tint:'mid'}]];
