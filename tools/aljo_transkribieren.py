# -*- coding: utf-8 -*-
"""
Aljo-Beweise: Transkription (Bosnisch) + Übersicht + optionaler Zusammenschnitt.

Aufruf:   PYTHONUTF8=1 py -3 aljo_transkribieren.py            -> nur transkribieren
          PYTHONUTF8=1 py -3 aljo_transkribieren.py --schnitt  -> zusätzlich Sichthilfe-Video bauen

Ablage:   Desktop/EMU Live Agentur/Claude/Aljo_Beweise/
            01_Originale       (Eingang, wird nie verändert)
            02_Transkripte     (<Datei>.txt mit Zeitstempeln, <Datei>.srt, Uebersicht.tsv)
            03_Zusammenschnitt (Sichthilfe.mp4)
"""
import os, sys, json, glob, subprocess, tempfile, datetime as dt, csv, re

BASIS = r"C:\Users\ES-SmartCargo\OneDrive - Logix GmbH\Desktop\EMU Live Agentur\Claude\Aljo_Beweise"
EINGANG = os.path.join(BASIS, "01_Originale")
TRANS = os.path.join(BASIS, "02_Transkripte")
SCHNITT = os.path.join(BASIS, "03_Zusammenschnitt")
FFBIN = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages",
                               "Gyan.FFmpeg*", "ffmpeg*", "bin"))
FFMPEG = os.path.join(FFBIN[0], "ffmpeg.exe") if FFBIN else "ffmpeg"
FFPROBE = os.path.join(FFBIN[0], "ffprobe.exe") if FFBIN else "ffprobe"
MEDIEN = (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4a", ".mp3", ".wav", ".opus", ".ogg", ".aac", ".3gp", ".m4v")
MODELL = "large-v3-turbo"
SPRACHE = "bs"


def probe(pfad):
    out = subprocess.run([FFPROBE, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", pfad],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    j = json.loads(out or "{}")
    fmt = j.get("format", {})
    dauer = float(fmt.get("duration", 0) or 0)
    tags = {k.lower(): v for k, v in fmt.get("tags", {}).items()}
    aufnahme = tags.get("creation_time") or tags.get("date") or ""
    if aufnahme:
        aufnahme = aufnahme[:19].replace("T", " ")
    else:
        aufnahme = dt.datetime.fromtimestamp(os.path.getmtime(pfad)).strftime("%Y-%m-%d %H:%M:%S") + " (Dateidatum)"
    hat_video = any(s.get("codec_type") == "video" for s in j.get("streams", []))
    return dauer, aufnahme, hat_video


def ts(sek, srt=False):
    h, r = divmod(int(sek), 3600); m, s = divmod(r, 60)
    if srt:
        ms = int((sek - int(sek)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def transkribiere(model, pfad, ziel_txt, ziel_srt):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "audio.wav")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", pfad, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        segs, info = model.transcribe(wav, language=SPRACHE, beam_size=5, vad_filter=True,
                                      vad_parameters=dict(min_silence_duration_ms=500))
        zeilen, srt, woerter = [], [], 0
        for i, s in enumerate(segs, 1):
            text = s.text.strip()
            if not text:
                continue
            woerter += len(text.split())
            zeilen.append(f"[{ts(s.start)}] {text}")
            srt.append(f"{i}\n{ts(s.start, True)} --> {ts(s.end, True)}\n{text}\n")
            print(f"   [{ts(s.start)}] {text[:90]}", flush=True)
    kopf = [f"Datei: {os.path.basename(pfad)}", f"Sprache: {info.language} (Wahrscheinlichkeit {info.language_probability:.2f})",
            f"Transkribiert: {dt.datetime.now():%Y-%m-%d %H:%M} mit faster-whisper {MODELL} (automatisch, ungeprüft)", ""]
    with open(ziel_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(kopf + zeilen) + "\n")
    with open(ziel_srt, "w", encoding="utf-8") as f:
        f.write("\n".join(srt))
    return woerter, (zeilen[0][len("[00:00] "):] if zeilen else "")


def uebersicht_schreiben(eintraege):
    pfad = os.path.join(TRANS, "Uebersicht.tsv")
    eintraege.sort(key=lambda e: e["aufnahme"])
    with open(pfad, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["Nr", "Aufnahme", "Datei", "Dauer", "Wörter", "Beginn des Transkripts", "Relevanz (manuell)", "Notiz (manuell)"])
        for i, e in enumerate(eintraege, 1):
            w.writerow([i, e["aufnahme"], e["datei"], ts(e["dauer"]), e["woerter"], e["anfang"][:120], "", ""])
    print(f"\nÜbersicht: {pfad}")


def zusammenschnitt(eintraege):
    videos = [e for e in eintraege if e["hat_video"]]
    if not videos:
        print("Kein Video für den Zusammenschnitt."); return
    font = "C\\:/Windows/Fonts/arial.ttf"
    with tempfile.TemporaryDirectory() as tmp:
        teile = []
        for i, e in enumerate(videos, 1):
            titel = os.path.join(tmp, f"t{i:03d}.mp4"); clip = os.path.join(tmp, f"c{i:03d}.mp4")
            text = f"Clip {i} von {len(videos)}\\n{e['aufnahme']}\\n{e['datei']}".replace(":", "\\:").replace("'", "")
            subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=1280x720:d=3:r=30",
                            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "3",
                            "-vf", f"drawtext=fontfile='{font}':text='{text}':fontcolor=white:fontsize=40:x=(w-text_w)/2:y=(h-text_h)/2",
                            "-c:v", "libx264", "-c:a", "aac", "-shortest", titel], check=True)
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", e["pfad"],
                            "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30",
                            "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-ar", "48000", "-ac", "2", clip], check=True)
            teile += [titel, clip]
        liste = os.path.join(tmp, "liste.txt")
        with open(liste, "w", encoding="utf-8") as f:
            for t in teile:
                f.write(f"file '{t}'\n")
        ziel = os.path.join(SCHNITT, "Sichthilfe.mp4")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", ziel], check=True)
        print(f"Zusammenschnitt: {ziel}")


def main():
    global MODELL
    for d in (EINGANG, TRANS, SCHNITT):
        os.makedirs(d, exist_ok=True)
    dateien = sorted(p for p in glob.glob(os.path.join(EINGANG, "*")) if p.lower().endswith(MEDIEN))
    if not dateien:
        print(f"Keine Medien in {EINGANG}"); return
    print(f"{len(dateien)} Datei(en) gefunden. Lade Modell {MODELL} …", flush=True)
    from faster_whisper import WhisperModel
    model = None
    for kandidat in (MODELL, "medium", "small"):
        try:
            model = WhisperModel(kandidat, device="cpu", compute_type="int8")
            MODELL = kandidat
            break
        except RuntimeError as e:
            print(f"   Modell {kandidat} lädt nicht ({e}); Speicher knapp – versuche kleineres Modell", flush=True)
    if model is None:
        print("Kein Modell ladbar – bitte Speicher freigeben (Chrome schließen) und erneut starten."); return
    if MODELL != "large-v3-turbo":
        print(f"ACHTUNG: Ersatzmodell {MODELL} – Qualität geringer; für die endgültige Fassung mit freiem Speicher erneut laufen lassen.", flush=True)
    eintraege = []
    for pfad in dateien:
        name = os.path.basename(pfad)
        dauer, aufnahme, hat_video = probe(pfad)
        ziel_txt = os.path.join(TRANS, name + ".txt"); ziel_srt = os.path.join(TRANS, name + ".srt")
        if os.path.exists(ziel_txt):
            txt = open(ziel_txt, encoding="utf-8").read().splitlines()
            zeilen = [z for z in txt if z.startswith("[")]
            woerter = sum(len(z.split("] ", 1)[-1].split()) for z in zeilen)
            anfang = zeilen[0].split("] ", 1)[-1] if zeilen else ""
            print(f"- {name}: Transkript vorhanden, übersprungen")
        else:
            print(f"- {name} ({ts(dauer)}, {aufnahme}) …", flush=True)
            woerter, anfang = transkribiere(model, pfad, ziel_txt, ziel_srt)
        eintraege.append(dict(pfad=pfad, datei=name, dauer=dauer, aufnahme=aufnahme, hat_video=hat_video, woerter=woerter, anfang=anfang))
    uebersicht_schreiben(eintraege)
    if "--schnitt" in sys.argv:
        zusammenschnitt(eintraege)


if __name__ == "__main__":
    main()
