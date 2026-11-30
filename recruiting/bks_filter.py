# BKS-Erkennung (Bosnisch/Serbisch/Kroatisch/Montenegrinisch) – scharf.
# Trennt BKS von Bulgarisch, Russisch, Slowenisch etc.
import re

# Serbisch-kyrillische Sonderbuchstaben (fehlen in Bulgarisch/Russisch)
SR_KYRILLISCH = set("јљњђћџЈЉЊЂЋЏ")
# BKS-Latein: ć und đ sind stark (Slowenisch hat sie NICHT); š ž č sind schwächer
BKS_STARK_LATEIN = set("ćđĆĐ")
BKS_FLAGGEN = ["🇧🇦", "🇭🇷", "🇷🇸", "🇲🇪"]
# eindeutig BKS-Wörter/Phrasen
BKS_WOERTER = [
    "uzivo", "uživo", "svaki dan", "pratim", "ljubav", "srce", "kafana", "garava",
    "hvala", "pozdrav", "sevdah", "rakija", "komsij", "komšij", "brate", "sestra",
    "duso", "dušo", "narodna", "tambura", "bosna", "bosanac", "bosanka", "srbija",
    "srbin", "srpski", "sarajevo", "beograd", "banja luka", "tuzla", "mostar",
    "novi sad", "hercegovin", "crna gora", "podgorica", "zenica", "bihac", "brcko",
    "zagreb", "split", "rijeka", "dalmac", "slavonij", "hrvatska", "balkan",
    "juzni vetar", "juzni", "volim", "moja ", "nasa ", "naša ",
]
# harte Ausschlüsse (andere Sprachen, die kyrillisch/diakritisch aussehen)
AUSSCHLUSS_SPRACHEN = {"bg", "ru", "uk", "mk", "vi", "kk", "el", "tr", "ar", "id", "th"}

def bks_score(username, nickname, bio, sprache):
    """Gibt (ist_bks, land_tipp, konfidenz) zurück. konfidenz: 3=sicher, 2=wahrsch., 0=nein."""
    text = f"{username} {nickname} {bio}"
    tl = text.lower()

    # 1. Sprachcode ist stärkstes Signal
    if sprache in ("hr", "sr", "bs"):
        land = {"hr": "HR", "sr": "RS", "bs": "BA"}[sprache]
        # Flagge kann Sprache überstimmen (z. B. bosnische Flagge trotz hr-Locale)
        for fl, lc in [("🇧🇦","BA"),("🇷🇸","RS"),("🇲🇪","ME"),("🇭🇷","HR")]:
            if fl in text: land = lc; break
        return (True, land, 3)

    # 2. Serbisch-kyrillische Sonderzeichen -> sicher Serbisch
    if any(c in SR_KYRILLISCH for c in text):
        return (True, "RS", 3)

    # 3. Andere Sprache klar deklariert -> nur mit sehr starkem Gegenbeweis (Flagge)
    hat_flagge = any(fl in text for fl in BKS_FLAGGEN)
    if sprache in AUSSCHLUSS_SPRACHEN and not hat_flagge:
        return (False, None, 0)

    # 4. Flagge = starkes Signal
    if hat_flagge:
        for fl, lc in [("🇧🇦","BA"),("🇷🇸","RS"),("🇲🇪","ME"),("🇭🇷","HR")]:
            if fl in text: return (True, lc, 3)

    # 5. ć / đ (BKS-typisch, nicht Slowenisch)
    if any(c in BKS_STARK_LATEIN for c in text):
        return (True, "HR", 2)

    # 6. BKS-Wörter
    if any(w in tl for w in BKS_WOERTER):
        return (True, "HR", 2)

    return (False, None, 0)
