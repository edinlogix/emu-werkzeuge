# Verbuchung des Liga-Sweeps vom 02.09.2026 (Tranchen 138-144)
import os, re, glob, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASIS = os.path.dirname(os.path.abspath(__file__))
DESKTOP_TR = r"C:\Users\ES-SmartCargo\Desktop\EMU Live Agentur\Recruiting\Tranchen"

EINLADBAR = """aleksmart6 armelamusta12 besimcompany0 boby_grande_ gazmendadiliofficial odljutiseee
_ljulja_pa_trese_ albenaiosifova itsme.sandra95 kallipolithhh mersad.official mt.sophiaa naveedalingari tasaras_tv
_____mmoonnaa_____ aldi_gjoka59 llm7623 marios_official01 mharvs_25_saxored razije.hida spooky.on.tiktok
.sia.2 alfaromeo_world angelv33333 bislimofficial coralune.ina ftwxantza_backup furelkhann haramina9 lina.linakii sassyqueen9993 zalinahinbulgaria
__logersa__ __mehmedoww7777 abumohamedishak5 asmitaghalantamang54 iwwannidou jackyjon.1 jonatankolevski mama_didi3 mishetoo93 rusan_live souziieex
alexandraschirripa kalserr_ muriklarinetorginal okilove177 sencigusani30 thisisallison_ user15804273 vanja2202""".split()

NEIN = {
 "premium_ohne_kontingent": """naim.mega.lluks .legija8888 ___fuego___ aldojessy dreme_mi.com egipatski_mau
   elmedinhebibi02 realist_official_1990 arleslaurora07 asmir358aki20 despoinaki.ka kartite_taro katerina_anna
   maksimilijaan toni.barnjak90 gtdr.00 kamchenceto rinaki869 mkeshpirt""",
 "region": """alexseikh duhonly1_ oksabritassx officiall_mari0 bsking2790 exhdr2 figi_cece fr3shstart79
   freddiegua001 gangsterkay_ joezullo kkiana___ lovedlily mellth223 punchy_coyote savage_baddie_956
   sayluhblasiann skyskyyrose vookk368 wesmbackup""",
 "andere_agentur": """giorgosfragos423 heitlord_yt iamlegend3030 izabelabezova joangel_81 vasil.s19
   _cecko_012_ adiso_23 christinalaz0y inspectorsboxbattle kuzenn556 nia_dragon samotvoja79 schatzzz07
   shadeofgray1001 sillypozz skiatinnas to_sam_ja_80 55kuzma 567.npl __.matinaa__ aleksandar.ilic08
   anastazija179 crnogorac397 georgidobrev86 ljubiavasi7 mariamaraki27 radoslavatodorova044 raqstancheva0
   sonny_al0730 tomigazi trytobesafe 1denis072 _chris_daci aloha_sweet3 amriamrica brigitaandrejmoz
   cazinskiauslenderi isboylilpaliou jackie.greece josipca nediramtentenedirajme nikos_tsts_
   niks_le_ptit_roi_de_seyf sonjasonja138 swamke vucica198 _bernaa__ bandita_93_abv.bg blondievibes_88
   d1j2s3 dimchodimitroff ivansjenicicsena jeleww__ prompt_visionary rmanager19932 tiha_oluja_ vacamaca1
   vesnakisegi milamitrovic2 mistericnauprolazu originalmedo2""",
 "bereits_beigetreten": "giwtoy apo7779",
 "mehrere_konten": "tijanaabramac__ andjelattt ivafotinos3 panagiotis_papadopoulos1",
 "anderer_grund": """m.zonjiclive cvetkovicka1 katili.00_ noviprofil40 opasna_gifterka gezimi082 mjelmapra
   xara221 sashumtedua2 xhelozja.40 katerima0 morfijum_""",
}
NEIN = {g: v.split() for g, v in NEIN.items()}


def skript_handle(h):
    """Gleiche Normalisierung wie tikleap_import.py (strippt fuehrende/anhaengende . _ -)."""
    return re.sub(r'[^\w\.\-]', "", h).strip("._-")


alle = [(h, None) for h in EINLADBAR] + [(h, g) for g, hs in NEIN.items() for h in hs]
assert len(alle) == 170, len(alle)
mapping = {h: skript_handle(h) for h, _ in alle}
abweichend = {s: o for o, s in mapping.items() if s.lower() != o.lower()}

# geprueft.txt
with open(os.path.join(BASIS, "geprueft.txt"), "a", encoding="utf-8") as f:
    for h, _ in alle:
        f.write(mapping[h] + "\n")

# nicht_einladbar.txt
with open(os.path.join(BASIS, "nicht_einladbar.txt"), "a", encoding="utf-8") as f:
    for g, hs in NEIN.items():
        for h in hs:
            f.write(f"{mapping[h]};{g}\n")

# Status-SQL
def sq(x):
    return "'" + str(x).replace("'", "''") + "'"

teile = []
ein = [mapping[h] for h in EINLADBAR]
teile.append("UPDATE emu.kandidaten SET status='einladbar', einstufung='regular' WHERE handle IN ("
             + ",".join(sq(h) for h in ein) + ") AND status='neu';")
for g, hs in NEIN.items():
    hs2 = [mapping[h] for h in hs]
    teile.append(f"UPDATE emu.kandidaten SET status='nicht_einladbar', ablehnungsgrund={sq(g)} "
                 "WHERE handle IN (" + ",".join(sq(h) for h in hs2) + ") AND status='neu';")
for s, o in sorted(abweichend.items()):
    teile.append(f"UPDATE emu.kandidaten SET notiz={sq('Backstage-Handle: ' + o)} WHERE handle={sq(s)};")
with open(os.path.join(BASIS, "tranche_status_sync.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(teile) + "\n")

# Tranchen loeschen
weg = []
for nr in range(138, 145):
    for pfad in (os.path.join(BASIS, "tranchen", f"tranche_{nr}.txt"),
                 os.path.join(DESKTOP_TR, f"tranche_{nr}.txt")):
        if os.path.exists(pfad):
            os.remove(pfad)
            weg.append(pfad)

print(f"{len(alle)} Handles verbucht ({len(EINLADBAR)} einladbar, {len(alle)-len(EINLADBAR)} nicht einladbar)")
print(f"{len(abweichend)} gestrippte Handles: " + ", ".join(f"{s}<-{o}" for s, o in sorted(abweichend.items())))
print(f"{len(weg)} Tranchen-Dateien geloescht")
for p in weg:
    print("  " + p)
