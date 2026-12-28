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
 xx:['Work VS-XX, 5×114.3','https://www.threepiece.us/work-vs-xx/'],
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

// ---- the second car: Gloria Y34, dark graphite, as on the owner's photographs
const RG=TABS[2][2].filter(s=>s[0]==='RANGE'),find=(t,k)=>TABS.find(q=>q[0]===t)[2].find(s=>s[0]===k||s[0]==='COLOR'&&s[3]===k);
const COLORS34=[['#4c4d4d','Как на фото, тёмный графит'],['#07080a','Чёрный'],['#e9e9e4','Белый перламутр'],['#9a9ea2','Серебро'],['#0e1436','Тёмно-синий, как на новых фото'],['#4a0f16','Вишня'],['#0f2f28','Тёмно-зелёный'],['#43305c','Midnight purple'],['#1d4c8f','Синий'],['#8a7a62','Шампань'],['#b3261e','Красный'],['#6b7a80','Серый nardo']];
const KB4={v:342157,c:'¥',k:'kb34'},AG=v=>({v,c:'¥'}),JP4={v:484000,c:'¥',k:'jp34'},SM4={v:232078,c:'¥',k:'sm34'};
Object.assign(L,{kb4:['K-Break Complete для Gloria Y34, Yahoo Shopping','https://store.shopping.yahoo.co.jp/a-line-japan/kbreak-y34glo-set.html'],kb4i:['K-Break для Gloria Y34 по деталям, IMC Shop','https://www.imcshop.com/nissan/aero/1010370300.htm'],ag4:['Aimgain Euro Edition для Gloria Y34, IMC Shop','https://www.imcshop.com/nissan/aero/1010010320.htm'],
 sm4:['Super Made, полный комплект для Y34, Yahoo Shopping','https://store.shopping.yahoo.co.jp/toptuner-store/smdz000075.html'],jp4:['Junction Produce, комплект для Gloria Y34','https://www.junction-produce.co.jp/html/products/detail.php?product_id=291'],jp4r:['Junction Produce, козырёк для Y34','https://www.junction-produce.co.jp/html/products/detail.php?product_id=306'],jp4h:['Junction Produce, накладка на капот Y34','https://www.junction-produce.co.jp/html/products/detail.php?product_id=305'],jp4g:['Junction Produce, накладки на решётку Y34','https://www.junction-produce.co.jp/html/products/detail.php?product_id=292'],
 esp:['Espelir Active Super Down для Y34, IMC Shop','https://www.imcshop.com/nissan/sus/1180150026.htm'],bmr:['Bad Moon Racing SS для Y34, IMC Shop','https://www.imcshop.com/nissan/sus/1040520026.htm'],idl:['Ideal True Va для HY34 и MY34, поиск на Rakuten','https://search.rakuten.co.jp/search/mall/y34%E3%82%BB%E3%83%89%E3%83%AA%E3%83%83%E3%82%AF+%E8%BB%8A%E9%AB%98%E8%AA%BF/'],brg:['Braga, хрустальные повторители Y34, IMC Shop','https://www.imcshop.com/nissan/lamp/1080200021.htm']});
const RAW=' Приходит неокрашенным.';
export const TABS34=[
 ['kit','Обвес',[
  ['front','Передний бампер','front',[['gt','Как на графитовой','Круглые туманки в глубоких нишах и губа.'],['br','Как на синей','С твоих последних фото: прямоугольные туманки, хромовые планки между ними и юбка с окнами.'],['kb','K-Break Complete','Круглые туманки, ламели через весь проём, гладкая глубокая юбка.'+RAW,KB4,'kb4'],['ag','Aimgain Euro Edition','Узкий проём, скошенные туманки и вогнутая губа.'+RAW,AG(105600),'ag4'],['sm','Super Made','Крупные скошенные ниши и светодиодные полосы внизу.'+RAW,SM4,'sm4'],['jp','Junction Produce','Широкая щель и губа с вылетом на углах. Фото продавца мелкие, поэтому форма примерная.'+RAW,JP4,'jp4']]],
  ['side','Пороги','side',[['gt','Как на фото',''],['kb','K-Break Complete','Полка с чётким нижним краем.',KB4,'kb4'],['ag','Aimgain Euro Edition','Плавный переход и тонкая линия.',AG(88000),'ag4'],['sm','Super Made','Сильный вылет, у заднего колеса выемка.',SM4,'sm4'],['jp','Junction Produce','Со ступенькой по всей длине. Форма примерная.',JP4,'jp4']]],
  ['rear','Задний бампер','rear',[['gt','Как на фото',''],['kb','K-Break Complete','Низкие углы, середина приподнята под выхлоп.',KB4,'kb4'],['ag','Aimgain Euro Edition','Гладкий, вырез под две трубы слева.',AG(96800),'ag4'],['sm','Super Made','Рубленая грань и окно под две трубы.',SM4,'sm4'],['jp','Junction Produce','Вогнутая юбка, вырез под одну большую трубу.',JP4,'jp4']]]]],
 ['aero','Аэро',[
  ['spoiler','Крышка багажника','rear',[['lip','Лип','Стоит на графитовой.'],['none','Без липа',''],['kb','Крыло K-Break','Высокая кромка, продолжает линию крышки.',y(60720),'kb4i'],['jp','Крыло Junction Produce','Низкое, на ножках по краям. Входит в полный комплект.',JP4,'jp4']]],
  ['roof','Козырёк заднего стекла','rear',[['none','Нет',''],['paint','JP, стеклопластик','Козырёк Junction Produce для Y34, в цвет.',y(41800),'jp4r'],['carbon','JP, карбон','Тот же козырёк под лаком.',y(63800),'jp4r']]],
  ['hoodsp','Накладка на капот','hood',[['none','Нет',''],['paint','JP, стеклопластик','Полоса у задней кромки капота.',y(41800),'jp4h'],['carbon','JP, карбон','Та же полоса, карбон под лаком.',y(63800),'jp4h']]],
  ['exhaust','Выхлоп','exh',[['quad','Четыре трубы','По две с каждой стороны, как на графитовой.'],['kbw','K-Break KB-W Burst','Два овала слева. Сделан под бампер K-Break.',y(140260),'kb4i'],['big','Одна большая слева','Как на машине Junction Produce. Отдельно под Y34 я её не нашёл.']]],
  ['orn','На капоте','hood',[['arrow','Стрелка','Как на графитовой.'],['mark','Стоячая эмблема','Как на синей.'],['none','Ничего','']]],
  ['pole','Габаритная антенна','front',[[0,'Нет',''],[1,'Слева на углу','Телескопическая, с зелёным огоньком, как на синей.']]]]],
 ['light','Свет',[
  ['optic','Фары','front',[['stock','Три круглые','Светлая маска, как на графитовой.'],['br','Две секции с янтарём','Как на синей: тёмная маска, рубленые отражатели, внутри оранжевый поворотник.'],['black','Три круглые, чёрная маска','Перекраска маски внутри фары, это работа мастерской.']]],
  ['fog','Противотуманки','front',[['white','Белые',''],['yellow','Жёлтые','Как на синей.']]],
  ['brow','Реснички на фары','front',[[0,'Нет',''],[1,'В цвет кузова','Накладки по верхнему краю. Готовых под Y34 я не нашёл, делают на заказ.']]],
  ['grille','Решётка','front',[['black','Чёрная, три планки','Стоит на графитовой.'],['oem','Три планки, хром','Как на машинах Aimgain и Super Made.'],['br','Хром с перемычкой','Как на синей: тонкие планки и двойная стойка посередине.'],['jp','Junction Produce','Серебристые накладки на планки.',y(35200),'jp4g'],['kb','K-Break','Тонкие чёрные планки в рамке цвета кузова.',y(60720),'kb4i']]],
  ['wink','Повторители на крыльях','side',[['crystal','Хрустальные','Braga, такие же стоят на графитовой.',y(4190),'brg'],['oval','Овальные','Как на синей.']]],
  ['tint','Тонировка','side',[['light','Как на графитовой',''],['none','Без плёнки',''],['mid','Задняя полусфера',''],['dark','По кругу','Как на синей. По ГОСТу передние стёкла пропускают не меньше 70% света.']]],
  ['dlo','Рамки окон','side',[['black','Чёрные',''],['chrome','Хром','Как на синей.']]]]],
 ['wheels','Колёса',[
  ['wheel','Диски','wheel',[['vsxx','Work VS-XX','На фото из сервиса: сетка из 15 спиц, болты по кругу, глубокая полированная полка. Цена за четыре 19×9.',d(4400),'xx'],['many','Чёрные многоспицевые','На фото со стоянки: сорок тонких спиц, большой колпак, полированный край. Модель по фото не узнал.'],['leg','Хром, восемь лучей','С синей машины: плоские лучи с ребром посередине. Модель по фото не узнал.'],...find('wheels','wheel')[3].filter(q=>q[0]!=='five')]],
  ['rim','Отделка','wheel',[...find('wheels','rim')[3],['chrome','Хром','']],,{vsxx:['silverlip','blacklip','gun','gloss'],many:['blacklip','silverlip','gun'],leg:['chrome','gun','gloss'],mesh:['silverlip'],six:['bronze'],fin:['silverlip','gun','blacklip']}],
  ['dia','Диаметр','wheel',find('wheels','dia')[3],,{vsxx:[19,20],many:[19,18],leg:[20,19],mesh:[18],six:[18],fin:[18,19,20]}],...RG,
  ['susp','Чем опустить','side',[['now','Как на фото',''],['spr','Espelir, пружины','Active Super Down под родные стойки.',y(22160),'esp'],['damp','Bad Moon Racing SS','Амортизаторы под низкую посадку.',y(162800),'bmr'],['coil','Ideal True Va','Койловеры для HY34 и MY34.',y(187788),'idl']]],
  ['brake','Тормоза','wheel',[['big','Большие суппорты','Золотистые, как на графитовой: видно сквозь спицы.'],['stock','Родные','']]],
  ['COLOR','Цвет суппортов','wheel','brakeColor',[['#9b8a5c','Золотистый'],['#a3161d','Красный'],['#c99700','Жёлтый'],['#c9ccd0','Серебро'],['#111214','Чёрный']]]]],
 ['paint','Цвет',[
  ['COLOR','Кузов','hero','color',COLORS34],
  ['finish','Покрытие','hero',[['metal','Металлик','Как на графитовой.'],['gloss','Глянец без зерна',''],['pearl','Перламутр','Как на синей.'],['satin','Сатин','Обычно это плёнка.'],['matte','Матовый','Обычно это плёнка.']]]]]];
export const NOW34={front:'gt',side:'gt',rear:'gt',spoiler:'lip',roof:'none',hoodsp:'none',exhaust:'quad',orn:'arrow',pole:0,optic:'stock',fog:'white',brow:0,grille:'black',wink:'crystal',tint:'light',dlo:'black',tail:'stock',wheel:'vsxx',rim:'silverlip',dia:19,width:9.5,track:.880,rideF:0,rideR:0,camF:-1.5,camR:-2,susp:'now',brake:'big',brakeColor:'#9b8a5c',color:'#4c4d4d',finish:'metal'};
export const PRESETS34=[['now34','Графитовая','Первые двадцать фото',NOW34],
 ['blue34','Синяя с янтарём','Хром и жёлтый свет, новые фото',{...NOW34,front:'br',optic:'br',fog:'yellow',grille:'br',orn:'mark',pole:1,wink:'oval',tint:'dark',dlo:'chrome',wheel:'leg',rim:'chrome',dia:20,width:9,track:.872,camF:-2.5,camR:-3,rideF:-.02,rideR:-.02,brake:'stock',color:'#0e1436',finish:'pearl',spoiler:'none'}],
 ['kb34','K-Break','Белый, глубокая юбка',{...NOW34,front:'kb',side:'kb',rear:'kb',spoiler:'kb',exhaust:'kbw',grille:'kb',orn:'none',wheel:'fin',rim:'silverlip',width:9.5,rideF:-.03,rideR:-.03,camF:-3,camR:-3.5,susp:'coil',tint:'mid',color:'#e9e9e4',finish:'pearl'}],
 ['ag34','Aimgain','Гладкий чёрный с хромом',{...NOW34,front:'ag',side:'ag',rear:'ag',exhaust:'kbw',grille:'oem',wheel:'vsxx',rideF:-.03,rideR:-.03,camF:-3.5,camR:-4,susp:'coil',color:'#07080a',finish:'gloss'}],
 ['sm34','Super Made','Рубленые формы и диоды',{...NOW34,front:'sm',side:'sm',rear:'sm',exhaust:'kbw',grille:'oem',wheel:'many',rim:'blacklip',width:9,track:.880,rideF:-.035,rideR:-.035,camF:-3,camR:-3.5,susp:'coil',tint:'dark',color:'#e9e9e4',finish:'pearl'}],
 ['jp34','Junction Produce','VIP с крылом и козырьком',{...NOW34,front:'jp',side:'jp',rear:'jp',spoiler:'jp',roof:'paint',hoodsp:'paint',exhaust:'big',grille:'jp',wheel:'mesh',rim:'silverlip',dia:18,width:9.5,rideF:-.03,rideR:-.03,camF:-3,camR:-3.5,susp:'coil',tint:'dark',color:'#07080a',finish:'gloss'}],
 ['blk34','Чёрные спицы','Графитовая, другие диски',{...NOW34,wheel:'many',rim:'blacklip',width:8.5,track:.874,camF:-1,camR:-1.5}]];
// ---- the third car: Lada Vesta NG, black, exactly as on the owner's photographs: 1.8, variator, steel wheels under covers, no radio
Object.assign(L,{kc:['КиК КС1026 6,5×16 и штамповка для Vesta, Яндекс Маркет','https://market.yandex.ru/category/diski-lada-vesta-sport-16'],sizes:['Размеры колёс Vesta, Авто.ру','https://auto.ru/catalog/cars/vaz/vesta/specifications/razmer-koles/'],azs:['Подвеска Vesta Sport у LADA, www1.ru','https://www1.ru/news/2026/12/24/lada-azimut-primerila-gramotnuiu-podvesku-vesta-sport-s-zanizeniem-i-sportivnymi-nastroikami.amp.html']});
const rub=v=>({v,c:'₽'}),COLORSV=[['#07080a','Чёрный, как на фото'],['#e9ebea','Белый'],['#a9adb0','Серебристый'],['#4a4f55','Тёмно-серый'],['#7d868c','Серый'],['#1c3f7d','Синий'],['#7fa3bd','Голубой'],['#8c1620','Красный'],['#5a3a2a','Коричневый'],['#2f4a40','Зелёный']];
export const TABSV=[
 ['kit','Кузов',[
  ['trim','Отделка решётки и бамперов','front',[['chrome','Хром','Как на фото.'],['black','Чёрный глянец','Перекраска или плёнка: хромовые «бумеранги» и планки становятся чёрными.']]],
  ['side','Пороги','side',[['paint','В цвет кузова','Как на фото.'],['black','Чёрные','']]],
  ['handles','Ручки дверей','side',[['black','Чёрные','Как на фото.'],['paint','В цвет кузова','Стоят на более дорогих комплектациях.']]],
  ['spoiler','Крышка багажника','rear',[['none','Без липа','Как на фото.'],['lip','Лип-спойлер','Накладки под седан NG продают магазины тюнинга Весты, приклеивается на кромку. Цена зависит от покраски, спроси у продавца.']]]]],
 ['light','Свет',[
  ['optic','Фары','front',[['stock','Как на фото','Светодиодные, с двумя полосками ходовых огней.'],['black','Чёрная маска','Перекраска маски внутри фары, это работа мастерской.'],['smoke','Дымчатые','Плёнка на стекло. Света станет меньше.']]],
  ['tail','Задние фонари','rear',[['stock','Как на фото',''],['smoke','Дымчатые','Плёнка на фонари.']]],
  ['tint','Тонировка','side',[['none','Без плёнки','Как на фото.'],['mid','Задняя полусфера',''],['dark','По кругу','По ГОСТу передние стёкла пропускают не меньше 70% света.']]]]],
 ['wheels','Колёса',[
  ['wheel','Диски','wheel',[['cap','Штамповка R15 с колпаком','Стоит на фото, шины 185/65 R15.'],['kc','КиК КС1026, R16','Литые 6,5×16, 4×100, ЦО 60,1. Цена за диск.',rub(8331),'kc']]],
  ['rim','Отделка','wheel',[['kcb','Алмаз чёрный',''],['kcs','Сильвер','']],,{cap:['kcs'],kc:['kcb','kcs']}],
  ['dia','Диаметр','wheel',[[15,'15″','185/65 R15'],[16,'16″','195/55 R16, как у заводских комплектаций.',,'sizes']],,{cap:[15],kc:[16]}],
  ['RANGE','Посадка','side',[['rideF','Клиренс спереди',-.05,.03,.005,v=>(v>0?'+':'')+Math.round(v*1e3)+' мм'],['rideR','Клиренс сзади',-.05,.03,.005,v=>(v>0?'+':'')+Math.round(v*1e3)+' мм'],['camF','Развал спереди',-3.5,.5,.5,v=>v.toFixed(1).replace('.',',')+'°'],['camR','Развал сзади',-3,0,.5,v=>v.toFixed(1).replace('.',',')+'°']]],
  ['susp','Чем опустить','side',[['now','Как на фото','Дорожный просвет 178 мм.'],['sport','Подвеска Vesta Sport','Заводская, ниже и жёстче. Комплект LADA продают за 40 000 ₽ для Azimut и Aura, для NG уточни у дилера.',,'azs'],['spr','Пружины −30 мм','Комплекты занижения под Весту продают, цену для NG уточни у продавца.']]],
  ['brake','Тормоза','wheel',[['stock','Родные',''],['big','Крашеные суппорты','']]],
  ['COLOR','Цвет суппортов','wheel','brakeColor',[['#a3161d','Красный'],['#c99700','Жёлтый'],['#c9ccd0','Серебро'],['#111214','Чёрный']]]]],
 ['paint','Цвет',[
  ['COLOR','Кузов','hero','color',COLORSV],
  ['finish','Покрытие','hero',[['gloss','Глянец без зерна','Как на фото.'],['metal','Металлик',''],['pearl','Перламутр',''],['satin','Сатин','Обычно это плёнка.'],['matte','Матовый','Обычно это плёнка.']]]]]];
export const NOWV={trim:'chrome',side:'paint',handles:'black',spoiler:'none',optic:'stock',tail:'stock',tint:'none',wheel:'cap',rim:'kcs',dia:15,width:6,track:.838,rideF:0,rideR:0,camF:-.5,camR:-1,susp:'now',brake:'stock',brakeColor:'#a3161d',color:'#07080a',finish:'gloss'};
export const PRESETSV=[['nowv','Как на фото','Чёрная, хром, колпаки R15',NOWV],
 ['ngs','На литье','КиК R16, ручки в цвет',{...NOWV,wheel:'kc',rim:'kcb',dia:16,width:6.5,track:.843,handles:'paint',tint:'mid'}],
 ['blk','Чёрная без хрома','Лип, ниже на 30 мм, тонировка',{...NOWV,trim:'black',spoiler:'lip',wheel:'kc',rim:'kcb',dia:16,width:6.5,track:.843,handles:'paint',tint:'dark',tail:'smoke',susp:'spr',rideF:-.03,rideR:-.03,camF:-1,camR:-1.5}],
 ['wht','Белая','С хромом, на литье',{...NOWV,color:'#e9ebea',wheel:'kc',rim:'kcs',dia:16,width:6.5,track:.843,handles:'paint'}]];
export const CARS={
 y33:{n:'Gloria Y33',full:'Nissan Gloria Y33',sub:'1996, VQ30DET, задний привод',TABS,PRESETS,NOW,def:PRESETS[1]?.[3],files:c=>['body','misc','wheels','f_'+c.front,'r_'+c.rear,'s_'+c.side],mb:8,mb2:6,susp:{now:{rideF:.012,rideR:.012},coil:{rideF:-.018,rideR:-.018},air:{rideF:-.045,rideR:-.045,camF:-3,camR:-3.5}}},
 y34:{n:'Gloria Y34',full:'Nissan Gloria Y34',sub:'Gran Turismo, задний привод',TABS:TABS34,PRESETS:PRESETS34,NOW:NOW34,def:NOW34,files:c=>['misc','wheels','y34','y34w','y34x',...['front','rear','side'].filter(k=>c[k]&&c[k]!=='gt').map(k=>'y34_'+k[0]+'_'+c[k])],mb:10,mb2:8,susp:{now:{rideF:0,rideR:0},spr:{rideF:-.018,rideR:-.018},damp:{rideF:-.026,rideR:-.026},coil:{rideF:-.034,rideR:-.034}}},
 vesta:{n:'Lada Vesta',full:'Lada Vesta NG',sub:'седан, 1.8, вариатор, передний привод',TABS:TABSV,PRESETS:PRESETSV,NOW:NOWV,def:NOWV,files:()=>['misc','vesta','vestai'],mb:7,mb2:7,susp:{now:{rideF:0,rideR:0},sport:{rideF:-.022,rideR:-.022},spr:{rideF:-.03,rideR:-.03}}}};
