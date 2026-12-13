"""Legge i follower dalle pagine pubbliche dei profili e aggiorna DATI.numeri in index.html."""
import json, re, urllib.request

PROFILI = {
    "su TikTok": ("https://www.tiktok.com/@mr.montagner", r'"followerCount":(\d+)'),
    "su Instagram": ("https://www.instagram.com/mrmontagner.tv/", r'content="([\d.,]+)\s+(?:follower|Followers)'),
}


def leggi(url, pattern):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "it-IT"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    m = re.search(pattern, html)
    return int(re.sub(r"[.,]", "", m.group(1))) if m else None


s = open("index.html", encoding="utf-8").read()
m = re.search(r"numeri: (\[\[.*?\]\]),", s)
numeri = json.loads(m.group(1))
cambiato = False
for riga in numeri:
    if riga[1] not in PROFILI:
        continue
    try:
        v = leggi(*PROFILI[riga[1]])
    except Exception as e:
        print(riga[1], "non leggibile:", e)
        continue
    print(riga[1], "->", v)
    vecchio = int(riga[0])
    if not v or (vecchio > 20 and v < vecchio * 0.5):
        continue
    if v != vecchio:
        riga[0], cambiato = str(v), True
if cambiato:
    tot = sum(int(r[0]) for r in numeri if r[1] != "follower in totale")
    for r in numeri:
        if r[1] == "follower in totale":
            r[0] = str(tot)
    s = s[:m.start()] + "numeri: " + json.dumps(numeri, ensure_ascii=False, separators=(",", ":")) + "," + s[m.end():]
    open("index.html", "w", encoding="utf-8").write(s)
    print("Aggiornato:", numeri)
