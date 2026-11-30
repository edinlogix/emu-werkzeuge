# EMU Live Support – Superchat-Anbindung (nur LESEN)
#
# Liest Kanäle, Postfächer, Labels und Konversationen aus Superchat, damit wir
# den EMU Live Support auswerten und verbessern können.
#
# Der API-Key liegt LOKAL in superchat_key.txt und wird nie irgendwohin gesendet
# außer an api.superchat.com.
#
# Aufruf:
#   python superchat.py test            – Verbindung prüfen, Kanäle + Postfächer zeigen
#   python superchat.py chats [anzahl]  – Konversationen auflisten (Standard 50)
#   python superchat.py labels          – Labels/Kategorien zeigen
#
# Senden von Nachrichten macht dieses Skript ABSICHTLICH nicht.

import json, os, sys, urllib.request, urllib.error

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASIS = os.path.dirname(os.path.abspath(__file__))
BASE = "https://api.superchat.com/v1.0"


def key():
    pfad = os.path.join(BASIS, "superchat_key.txt")
    if not os.path.exists(pfad):
        print("Kein API-Key gefunden.\n")
        print("So geht's:")
        print("  1. Superchat -> Einstellungen -> Integrationen -> API-Key kopieren")
        print(f"  2. Datei anlegen: {pfad}")
        print("     (nur der Key, eine Zeile)")
        print("  3. python superchat.py test")
        sys.exit(1)
    k = open(pfad, encoding="utf-8").read().strip()
    if not k:
        print("superchat_key.txt ist leer.")
        sys.exit(1)
    return k


def hole(pfad, params=None):
    url = BASE + pfad
    if params:
        from urllib.parse import urlencode
        url += "?" + urlencode(params)
    req = urllib.request.Request(url, headers={
        "X-API-KEY": key(),
        "Accept": "application/json",
        "User-Agent": "EMU-Live-Agentur/1.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        koerper = e.read().decode("utf-8", errors="replace")[:300]
        print(f"FEHLER {e.code} bei {pfad}: {koerper}")
        return None
    except Exception as e:
        print(f"FEHLER bei {pfad}: {type(e).__name__}")
        return None


def liste(antwort):
    """Superchat liefert Listen unter 'data' oder direkt als Liste."""
    if antwort is None:
        return []
    if isinstance(antwort, list):
        return antwort
    for schluessel in ("data", "results", "items"):
        if isinstance(antwort.get(schluessel), list):
            return antwort[schluessel]
    return []


def test():
    print("=" * 60)
    print("  Superchat-Verbindung prüfen")
    print("=" * 60)
    for pfad, name in [("/channels", "Kanäle"), ("/inboxes", "Postfächer"),
                       ("/labels", "Labels"), ("/contact-lists", "Kontaktlisten")]:
        d = hole(pfad, {"limit": 50})
        items = liste(d)
        print(f"\n{name}: {len(items)}")
        for i in items[:8]:
            beschriftung = (i.get("name") or i.get("title") or i.get("id") or "?")
            typ = i.get("type") or i.get("channel_type") or ""
            print(f"   • {beschriftung}  {('(' + str(typ) + ')') if typ else ''}")
        if d is not None and not items:
            print(f"   (Rohantwort: {json.dumps(d, ensure_ascii=False)[:160]})")


def chats(n=50):
    d = hole("/conversations", {"limit": min(n, 100)})
    items = liste(d)
    print(f"Konversationen abgerufen: {len(items)}\n")
    if not items and d is not None:
        print("Rohantwort:", json.dumps(d, ensure_ascii=False)[:400])
        return
    for c in items[:n]:
        cid = c.get("id", "?")
        status = c.get("status") or c.get("state") or ""
        labels = ",".join(l.get("name", "") for l in (c.get("labels") or [])) if isinstance(c.get("labels"), list) else ""
        letzte = c.get("last_message_at") or c.get("updated_at") or ""
        print(f"  {str(cid)[:24]:26} {str(status):12} {str(letzte)[:19]:20} {labels}")
    # Struktur einmal zeigen, damit wir die Felder kennen
    if items:
        print("\nFelder einer Konversation:")
        print("  " + ", ".join(sorted(items[0].keys())))


def labels():
    items = liste(hole("/labels", {"limit": 100}))
    print(f"Labels: {len(items)}")
    for l in items:
        print(f"   • {l.get('name','?')}   (id {l.get('id','?')})")


if __name__ == "__main__":
    befehl = sys.argv[1] if len(sys.argv) > 1 else "test"
    if befehl == "test":
        test()
    elif befehl == "chats":
        chats(int(sys.argv[2]) if len(sys.argv) > 2 else 50)
    elif befehl == "labels":
        labels()
    else:
        print(__doc__)
