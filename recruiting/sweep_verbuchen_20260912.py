# -*- coding: utf-8 -*-
# Verbuchung Liga-Sweep 12.09.2026 (Tranchen 241-254)
import os, io, json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))

EINLADBAR = {
"cuumandgo":"saft","kosni.173":"nikos.000","majanf14":"Maya","maskavalon4":"Maskavalon",
"nik_iv28":"Nik","nomikou8":"nomikou8","olesiafit":"Olesiafit",
"paranormal.imathi":"⚜️Paranormal.imathias⚜️2","slavchevaa999":"Eli 🖤","user16283940":"𝒜",
"volkan_king19":"BBRxVOLKAN",
"._.loce777":"+355🇦🇱","_ivv_5577":"_._ivv_._","_m_a_d_ii":"𝐌𝐚𝐝𝐥𝐞𝐧","_viksan_":"Viksi",
"abidin.lavchi3":"Abidin Lavchi","albena.a.dimitrova":"𝓐𝓵𝓫𝓮𝓷𝓴𝓪 ♡","anastasiq_11":"🐍❤️Nasi❤️🐍",
"asliivp6":"Aslı","baixue1996":"白雪","cleopatra3305":"🩵Cleopatra❤️","dimitrova136":"A.Georgieva",
"donii666_":"666🦅","dukaa79":"Duka🇯🇲🇯🇲","e789528":"e","emicanovi":"ema","enisi398":"gango🦁",
"eutuxia.pjetri":"ελα και πού είσαιι","eyoosejd1":"彡Sejdi彡","ishuesaa":"ishu ishu",
"ivan.pek58":"Ivan Pek","kitty.to_":"𝓀.","larafilipovpriv":"larafilipovpriv","liza.x6":"Liza",
"lydia.sphl":"lydiaa","peshkk00":"Игра на Думите","ticaall":"ticaall",
"titos.marku":"Marku constriction titos",
"1dimare1":"ALVANOS ME TO AIM","91katracha":"91katracha","_.andaa_._._":"Antaa",
"_anastasijalazicc_":"а","_yordanka.a":"yordanka","aggelaras145":"123@Αγγελος",
"alexvimana2710":"AlexVimana","bestshortvideos4":"zhd","bockata1":"bockata1","emski_00":"Em7ki_",
"florian.floriiii":"bablok","g.dimitr0va__":"g.dimitr0va__","galena886":"⚜️G/K⚜️",
"ganchostefanov":"Ганчо секса7877","hekri94":"Hekri","kamioondzijaaa":"💳",
"kovacevic.666":"Kovačević.666","n1kolakiis":"Nikolakis","najdodurcevski0":"☆NAJDO☆",
"nikolaschalkidis":"Νικόλας Χαλκίδης","spahic_97":"Spahic_97",
"tironaharem1920":"TIRONA🤍💙HAREM🤍💙GRUP💙IUNIK","topalovicamela":"Amela",
"user68886215890":"wika😝","vipfarlona.pubg.m":"GAMING LIVE",
"_user12345678_447":"_user12345678_447","alersi_00777":"alersi_00777","ammeel13":"ammeel13",
"bavnoburzam0":"bavnoburzam0","cvetomir.bogdanov2":"😘CVETOMIR😍 MASHINATA🤔",
"dj.boy8077":"DJ Boy","efe_mehmed_07":"Efeto","erdo7barber":"💈erdo7Barber💈",
"g_slavovvvvvvvv":"g_slavovvvvvvv","gabriella_megastar1":"GABRIELLA","georgievass":"🧿",
"giwrgoskotsalos":"Giorgos Kotsalos","goci_":"🏀🇲🇪","gosva.555":"gosva_555",
"horvat.samanta.sa":"mala nebitna 💔","i.iskobar._0":"._.Salvatore._.🧛",
"just_antoan01":"𝐀𝐧𝐭𝐨𝐚𝐧","lihtar..rr":"Lily🛵","nazim.dalimov4":"nazim Dalimov",
"nlkos_nlkos133":"❤️","shuteri20":"SHUTERIp9","simona0962":"Simona",
"stealaeagg":"stealllll a egg","tsitotas_":"tsitotas_","unknown_r144":"💷",
"user9995361724872":"😍Μαριος&Κατερινα😍","xmem7dd":"idk",
"zeljkomilivojevic98":"#Željko je šta koje#",
"_.borisovv_.13":"𝕯𝖆𝖓𝖎𝖊𝖑","_ern3stt_":"👐🏻","abasketoi":"Abasketoi",
"culture.club54":"Μαρία dreamer","dimiturkolev107":"Dimitar Kolev","djbeni1":"DjBeni",
"djulijanabojandurmisevi0":"bojan boss","goni123ch":"Goni","kalaitziidoy":"𝒞𝒽𝓇𝒾𝓈𝓉𝒾𝓃𝒶𝒶",
"kinezpinez":"APPLE🍎🇪🇺","konstantinos.grizis.888":"Grizis","lusi0wxx7":"lusi0Wxx7",
"manosfaniou":"Manos","michalis77777":"Mikepol23","pierrot2.3":"Pierrot",
"pulezani1992":"pulezani1992","sashkastefanowa":"𝓢.𝓜.","silky.d.x":"𝔎𝔯𝔦𝔰𝔱𝔦𝔞𝔫♛",
"trajkobrate018":"stefan018","user6050328327407":"михаил Симеонов",
"user6888148591351":"Pero_Stroi_87","yanuza335":"Yanuza","yordan.yordanov8887":"Yordan Yordanov",
"zeljkoristic0":"Zeljko Ristic","zlati7774":"🎭",
"_.professor.p":"⛓️‍💥Professor⛓️‍💥","curejeeboss":"CureJeeBoss","kimbiskus":"Stefan",
"mec_mirdite5":"Mec Mirdite✌️","nikolas_676767":"nikolas","ntinosmosxos2":"ntinos Mosxos",
"roko.morovi":"Roko Morović","sladjaanas":"sladjaanas","smyrlis_":"Smyrlis","stavross.x":"x7",
"vikso32":"Vikso",
"anita_2611":"Anita™️","rodogoal9":"rodogoal9","siiianna4":"anna",
"1nospa84":"1nospa84","bushi_bushi07":"Ger_haxhia01","christinaa._.b":"𝓒𝓱𝓻𝓲𝓼𝓽𝓲𝓷𝓪🌷",
"doukandrh10":"•D O K İ•","dragica.ivanovic6":"💜💜 Sunce Sreće 💜💜","duleduksa":"Dule savic",
"ekaterinasimeono4":"Eka dancE","gvozdenoviiickaaa":"𝒩𝒾𝓀𝑜𝒹𝒾𝓃𝒶",
"kescec1234":"🔥Bagerista🔥alfista🔥","mervan_djani98":"⚜️Djani⚜️⚜️","monaa.ms":"🦁",
"notzetti":"Zetti","terminator_ter":"🟣💜 TERMINATOR 💜🟣","toshokykata_new":"TOSHOKYKATA_NEW",
"23gycuu":"Gycuu","_.ivanowwa._4":"_.ivanowwa._","ali.brsv":"𝓪𝓵𝓮𝓴𝓼𝓪𝓷𝓭𝓻𝓪","dglv88":"🕷️",
"elenidlgndd":"𝓔","ipamposhtur1":"Arnold👁▄︻デ═━一🩸","kockar69":"Kockar69",
"luli_hysa91":"Luli_hysa91","maraya_ivanova09":"maraya_ivanova09","melissa_a_1":"ᴍᴇʟɪsᴀ",
"natasa19746":"🇷🇺❣️NATASA❣️✝️❣️🇷🇺","preslava_todorovaa":"🎀","sotiris.tok":"Sotiris’s Tok",
"_zafeirw_":"Zaf💋","blackqueen.style":"👑BLACKQUEEN👑",
"boracnezrtva1":"OSMEH⭐SANJA⚜️PRIVATNI ⭐⚜️⭐","danism07_":"danismacak",
"g.e.n.t.l.e.m.a.n.n":"🫶🖤GeNtLemaN🫶🖤","gwgwtiktok":"GwgwTikTok",
"id.handmade.knives":"ID.handmade.knife","kristi111gamil.com":"Kristi😘","nisqelii":"NisQelii",
"papaxrouu":"𝓔","stjepanursa":"Stjepan Ursa",
"_6_6_n":"⊱❀⊰ Tića⊱❀⊰","albabg7":"🟡СИГНАЛНО_ЖЪЛТО🟡","anitaanthopoulou":"Anita Anthopoulou",
"antriannatheidea":"Antrianna🤍TheIdea🖤","blokirat_cu_vas":"☀️otkup_lepih_zena🌹☀️",
"buy.second.hand00":"buy.second.hand","christina_garinis":"christina_garinis",
"jasamja968":"🅼🅰🆃🅴🆁🅴🅼🅸","luka_pavlov8":"Luka_pavlov","milanova48":"Mitko hristov",
"mirjan_re":"MIRJAN_REÇI","nazif_nazif":"NAZIF_NAZIF","rankosmigic":"👑Ranko 07 07👑",
"s4ndr4.l4":"Lolly","user1770479275091":"🇲🇩🤓Пётр🤓🇬🇷","zeleno_oki":"😎MILOS😎",
"1_katerina_":"Katerina 😈","achanellivestream":"Chris Fashion","al3xandraa05":"alexandraaᥫ᭡",
"jenaki06":"Je Na Ki 🇵🇭🇹🇼🇬🇷","malborotacc6":"antoniaa👅","mercy24884":"Mercy 🖤",
"milena.kegljevi":"Milena Kegljević","muhurluarzu":"🔱 A Y H A N 🔱","nikodinoska_":"Бојанна🐉",
"orestis142":"ЗНАХАРЬ ⚔️","pantelisloupas":"παντελης","rusimoviic":"андријана",
"sani123sanika":"SANI💞SANI💞","takis.kapa2":"Takis Kapa","user6375373431":"Tomislavcho",
"venoslav_":"Venov",
"2014j47":"Alex 🇦🇱","_gabito_stankova_":"…","bubulina5505":"bellamoda 3","bukilive":"Buki",
"burgmatias":"burgosmatias","jakazena11":"✨️Lili✨️li🍒","klara.moi5":"Klara 🌞",
"neupadljiv":"♈ TinuNinu ♈","privat3135":"spo me njeh a🇦🇱🇪🇦","qnicavladova":"qnicavladova",
"reis_al_ali":"ʳᵉⁱˢツᵃˡᵃˡⁱ🇸🇾","sllatina69":"🥇TETOVARI🥇",
"svatbenvodesht":"RomanSabev_Official🎤🎙️ Host","usernektotebye":"Пользователь удален",
"velchone":"velchone","zijadhaljetiofficial":"Askeen",
"7j7j7j7j7j7j7j7j7j7":"ⁱᵃᵐ ✧ 𝒥𝑜𝓈𝒾𝓅𝒶 ✧","_letisia_a":"𒆜♠️🅛🅔🅣🅘🅢🅘🅐♠️𒆜",
"despoinaspanou_":"Despoina Spanou","herca9":"Herca","m1m1111111111111":"☾ 𝓜",
"otinangiwtou":"💫OTIANA💫","xaraa.mpnn":"𝒳𝒜𝑅𝒜","xpertjani4":"👑 Xpert Jani 💎",
"z.tarot__":"✷ 🎀 Зузи Карти 🎀 ✷",
}

PREMIUM = {
"bezpridel1984":"🇬🇷🆇🆄🅻🅸🅶🅰🅽🅺🅰🇬🇷","clark_kent2026":"Clark Kent","dubaiscentz":"Dubai.ScentZ",
"n0ul1s":"꧁🖤༒Панагиотыч༒🖤꧂","valmirbossi.79":"Valmirbossi.79",
"beno1236":"benjo 🇧🇦","elma_amani___":"𝐄𝐋𝐌𝐀_𝐀𝐌𝐀𝐍𝐈🩷🪽اماني _","eminaje1":"⚜️Emina Je⚜️",
"l.a.t.a.h.s.e.n":"𝐒𝐓𝐄𝐋𝐋𝐀..!","taniadema89":"🔥CHAROVNICA🔥","user234a52":"Boss",
"frenky_88":"Frenky","melisaozgeee":"Melisaozge","sina_kengetare":"♡Sina♡Hima♡3yjet e mi ♡",
"ahmednovalic123":"👑NOVALIC🦁","mergim20":"mbreti lugins","mr.ryaano":"𝐌𝐫.⚜️🐆",
"zenaoluja85":"💖👑JASNA👑💖",
"ceca81892":"👑🦂Ceca🦂👑","farahh.je":"RIXON","ferdilion346":"🎤Ferdi_lion👑KING🎙🎙",
"katerinakix.5":"♥️Katerinaki♥️","letaknfplgm":"👑 ⚡𝓝𝓲𝓴𝓸𝓵 ⚡𝓽𝓶.𝓡 👑",
"missbeautyhairstyle":"Sevinc İsmet 💇‍♀️💄💅🏻","ncorp1":"N-Corp","sekara28":"🌟Stella B.K. tim.🌟",
"arrow28283":"𝓐 ℛ ℛ 𝓞 𝜔...","ljubicapanic3":"Bakaljuba_👑","mayad990":"Maya maya",
"smokic111222":"⚜️ S M O K I ⚜️","teamorelgabi1":"🦅team 🦅orel🦅 gabi",
"_puma_team_":"Puma","calitigri04":"calitigri","tik.tak.tik.tak":"𝔹𝕦𝕞𝕓𝕒𝕣",
"venera9943":"venera",
"_wicked07":"❤️Любимая❤️","enkelbertalushi77":"Enkelbertalushi","itsprofesoriii":"H’enri Lala❄️",
"labe_vogel_vlora":"🇦🇱Labe🚬🥃vogel🇦🇱","maaslaacaak":"Maja🌼",
}

ABGELEHNT = [
("fbsgryjfdy","andere_agentur"),("zrenjaninac90","andere_agentur"),("_77777dd00","einladung_laeuft"),
("_zuberis.__","andere_agentur"),("jonybravo90","andere_agentur"),("sadribiraj","andere_agentur"),
("_haris.kakavas_","andere_agentur"),("bossi_7771","andere_agentur"),("greydora","andere_agentur"),
("vasileiouk5","andere_agentur"),("karma.777777","einladung_laeuft"),
("matsonn7","andere_agentur"),("user997616386731","einladung_laeuft"),
("gunej_elmazov","andere_agentur"),("kal4evv","andere_agentur"),("patron4eto3","andere_agentur"),
("petrovicc775","einladung_laeuft"),("kolarina1234..sta","konto_risiko"),
("avelev","andere_agentur"),("civilizacijaeu","andere_agentur"),("eirini_baby","andere_agentur"),
("jovanica25","andere_agentur"),("radioinspektora7777","andere_agentur"),
("kmeta1162","konto_risiko"),("unstoppable.me08","konto_risiko"),
("aleksandarbaburski","profil_anforderungen"),("__plamuchko__","mehrere_konten"),
("400jst","live_leistung"),("guzman57","live_leistung"),("laporsheta","live_leistung"),
("markovojinovic1402","live_leistung"),("paakix","live_leistung"),
("aleksandra.sandra68","andere_agentur"),("astroabra","andere_agentur"),
("banish0raxx","andere_agentur"),("canko2020","andere_agentur"),("deminio_brazil","andere_agentur"),
("despoinaoikk","andere_agentur"),("doriicq","andere_agentur"),
("elenh_athanasiadoyyy","andere_agentur"),("mijavvvvvv","andere_agentur"),
("shadow_m_m","andere_agentur"),("stoeura100","andere_agentur"),("teonikoljohnny","andere_agentur"),
("themis.dimas71","andere_agentur"),("unique.7721","andere_agentur"),("valkata0611","andere_agentur"),
("xiismag1","andere_agentur"),("ninatavric","anderer_grund"),("pinki.mdfk","einladung_laeuft"),
("21_inna_inna_2","mehrere_konten"),("elmedin991","mehrere_konten"),("thjeshtunike","konto_risiko"),
("albania.bosss","andere_agentur"),("bambola_kukla_","andere_agentur"),("buckata999","andere_agentur"),
("casper.west17","andere_agentur"),("eminavolimte1","andere_agentur"),("marww_st","andere_agentur"),
("mikov_02","andere_agentur"),("mimiplovdiv","andere_agentur"),
("monika.jovanovic448","andere_agentur"),("noone1ma3e","andere_agentur"),("wrckawa83","andere_agentur"),
("snob_queen__","anderer_grund"),("oci_zelene96","mehrere_konten"),
("deliveras_pianistas","andere_agentur"),("enej_08","andere_agentur"),("iamboban80","andere_agentur"),
("inpostaraeg","andere_agentur"),("jaanccci","andere_agentur"),
("penelopa79_official","andere_agentur"),("selo.solist1","andere_agentur"),
("xenaki02","andere_agentur"),("glog1nja","einladung_laeuft"),
("djuradjuric33","mehrere_konten"),("falkoofficial","mehrere_konten"),
("sefie_raif06","konto_risiko"),("zemerbardha31","konto_risiko"),
("andrija777.4","andere_agentur"),("bozidouuuu","andere_agentur"),("heitboss","andere_agentur"),
("jelena.j8","andere_agentur"),("kranidouuuu","andere_agentur"),("megylkl","andere_agentur"),
("mehhh1231","andere_agentur"),("vaios468","andere_agentur"),
("zdravkosajinovic99","einladung_laeuft"),("teichka0","mehrere_konten"),("aslenyxora","konto_risiko"),
("biglavica","andere_agentur"),("dikiepw","andere_agentur"),("ioanna_s2","andere_agentur"),
("milimili1603","andere_agentur"),("ratnica24","andere_agentur"),("stavri222","andere_agentur"),
("usernnotfound7","andere_agentur"),("vasiilliis","andere_agentur"),("goldenrafiil","mehrere_konten"),
("guvenkata","andere_agentur"),("mirza.k95","andere_agentur"),("ninami280","andere_agentur"),
("ognjen_krstev4","andere_agentur"),("radio_sehara","andere_agentur"),
("sofia.west.1914","andere_agentur"),("xhilnjj","einladung_laeuft"),("spe.zzi","mehrere_konten"),
("tonyboj123","konto_risiko"),("user5787677876.3","konto_risiko"),
("kaptan31.48","region"),
("airfv_","andere_agentur"),("djuli.todorova","andere_agentur"),("djurica95","andere_agentur"),
("em1naa_z","andere_agentur"),("fenix_nirvana_001","andere_agentur"),
("kanypalstarwelson","andere_agentur"),("kristijan.golubovic.1","andere_agentur"),
("mamablack83","andere_agentur"),("michale.2024","andere_agentur"),
("nananana123456788","andere_agentur"),("sevi2056","andere_agentur"),
("divingpata","mehrere_konten"),("noone888.1","konto_risiko"),
("anonymousreaper4","andere_agentur"),("catwomen156","andere_agentur"),("dan.tzavax","andere_agentur"),
("giwrgoskafantarhs","andere_agentur"),("joka14077","andere_agentur"),("m4t3o_h999","andere_agentur"),
("masabezmaske","andere_agentur"),("sharaleyn777","andere_agentur"),
("shmurkampikoo","andere_agentur"),("_katericata_","mehrere_konten"),
("kristinalazic2208","mehrere_konten"),
]

alle = list(EINLADBAR) + list(PREMIUM) + [h for h, _ in ABGELEHNT]
assert len(alle) == len(set(alle)), "Doppelte Handles!"
print("geprueft gesamt: %d  (einladbar %d, premium %d, abgelehnt %d)"
      % (len(alle), len(EINLADBAR), len(PREMIUM), len(ABGELEHNT)))

# --- geprueft.txt ---
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h in alle:
        f.write(h + "\n")

# --- nicht_einladbar.txt ---
with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    f.write("# --- Liga-Sweep 12.09.2026, Tranchen 241-254 (399 geprueft, "
            "225 Regular einladbar, 40 Premium ohne Kontingent) ---\n")
    for h in PREMIUM:
        f.write("%s;premium_ohne_kontingent\n" % h)
    for h, g in ABGELEHNT:
        f.write("%s;%s\n" % (h, g))

# --- SQL ---
def q(s):
    return "'" + s.replace("'", "''") + "'"

sql = [ "-- Liga-Sweep 12.09.2026, Tranchen 241-254" ]
def block(handles, status, einstufung):
    if not handles:
        return
    sql.append("UPDATE emu.kandidaten SET status=%s, einstufung=%s WHERE handle IN (%s) "
               "AND status='neu';" % (q(status), q(einstufung),
                                      ", ".join(q(h) for h in handles)))

block(list(EINLADBAR), "einladbar", "regular")
block(list(PREMIUM), "premium_ohne_kontingent", "premium")
gruende = {}
for h, g in ABGELEHNT:
    gruende.setdefault(g, []).append(h)
for g, hs in sorted(gruende.items()):
    sql.append("UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund=%s "
               "WHERE handle IN (%s) AND status='neu';" % (q(g), ", ".join(q(h) for h in hs)))
for h, n in list(EINLADBAR.items()) + list(PREMIUM.items()):
    if n:
        sql.append("UPDATE emu.kandidaten SET anzeigename=%s WHERE handle=%s "
                   "AND coalesce(anzeigename,'')='';" % (q(n), q(h)))

with open(os.path.join(BASIS, "tranche_status_sync.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(sql) + "\n")
print("tranche_status_sync.sql geschrieben (%d Statements)" % len(sql))

# --- Tranchen-Dateien loeschen ---
import glob
weg = 0
for p in glob.glob(os.path.join(BASIS, "tranchen", "tranche_*.txt")):
    os.remove(p); weg += 1
desk = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"
if os.path.isdir(desk):
    for p in glob.glob(os.path.join(desk, "tranche_*.txt")):
        os.remove(p); weg += 1
print("%d Tranchen-Dateien geloescht" % weg)
