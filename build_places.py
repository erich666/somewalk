"""Refresh places.js from the public "Somerville Sights" Google My Maps map.

Run:  python build_places.py                 (downloads the map's KML)
      python build_places.py map.kml         (uses a KML file you already have)
      python build_places.py --photos [...]  (also saves each place's first photo
                                              as a small JPEG in photos/; needs Pillow)

Google does not let other sites display the map's photos directly, so the app can
only show photos saved next to it by --photos. Photos already saved are kept.
"""
import concurrent.futures, hashlib, html, io, json, os, re, sys, urllib.request
import xml.etree.ElementTree as ET

MID = "1P3czMoomQ72lI-p0gVcrf16ScHTdkKU"
URL = f"https://www.google.com/maps/d/kml?mid={MID}&forcekml=1"
K = "{http://www.opengis.net/kml/2.2}"
# Boilerplate fields from imported spreadsheets that add nothing for a walker.
DROP = re.compile(r"^(latitude|longitude|thumbnail url|medium url|name|created|artist)\s*:\s*\S{0,0}$", re.I)
GONE_NAME = re.compile(r"^\W*(\(dog\))?(gone|removed|demolished|extinct|missing|deflagged|de-fairyed|"
                       r"replaced|repainted|remnants|not there)\b", re.I)
DROP_ANY =re.compile(r"^(latitude|longitude|thumbnail url|medium url)\s*:", re.I)


def clean(desc):
    """Split a My Maps description into image URLs and plain-text paragraphs."""
    imgs = re.findall(r'<img[^>]+src="([^"]+)"', desc)
    text = re.sub(r"<img[^>]*>", "", desc)
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace(" ", " ")
    lines = []
    for ln in text.split("\n"):
        ln = re.sub(r"^description:\s*", "", ln.strip(), flags=re.I)
        if not ln or DROP_ANY.match(ln) or DROP.match(ln):
            continue
        lines.append(ln)
    return imgs, lines


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "sights-walk-builder"})
    return urllib.request.urlopen(req, timeout=60).read()


def save_photo(job):
    """Download one photo at 640 px and store it as a ~50 KB JPEG. Returns the path or None."""
    url, path = job
    if os.path.exists(path):
        return path
    try:
        from PIL import Image
        src = re.sub(r"fife=s\d+", "fife=s640", url) if "fife=" in url else url
        im = Image.open(io.BytesIO(fetch(src))).convert("RGB")
        im.thumbnail((640, 640))
        im.save(path, "JPEG", quality=72, optimize=True, progressive=True)
        return path
    except Exception as e:
        print(f"  photo failed: {path}: {e}")
        return None


def main():
    args = [a for a in sys.argv[1:] if a != "--photos"]
    photos = "--photos" in sys.argv
    if args:
        data = open(args[0], "rb").read()
    else:
        data = fetch(URL)
    root = ET.fromstring(data)
    cats, places = [], []
    for folder in root.iter(K + "Folder"):
        cat = (folder.findtext(K + "name") or "Other").strip()
        n = 0
        for pm in folder.findall(K + "Placemark"):
            pt = pm.find(f"{K}Point/{K}coordinates")
            if pt is None:
                continue
            lon, lat = (float(v) for v in pt.text.strip().split(",")[:2])
            name = (pm.findtext(K + "name") or "Unnamed").strip()
            imgs, lines = clean(pm.findtext(K + "description") or "")
            # Places that are no longer there use the map's tiny-dot icon (My Maps icon 1739),
            # and usually have a name starting with GONE, REMOVED, DEMOLISHED and so on.
            style = pm.findtext(K + "styleUrl") or ""
            gone = style.startswith("#icon-1739") or bool(GONE_NAME.match(name))
            places.append({"c": len(cats), "n": name, "la": round(lat, 6), "lo": round(lon, 6),
                           "t": lines, "_img": imgs[0] if imgs else None, **({"g": 1} if gone else {})})
            n += 1
        cats.append({"name": cat, "count": n})
    # Photos: named after the place (its name and position), because Google gives the
    # same photo a new address on every export. Re-runs only fetch photos for new places.
    jobs = {}
    for p in places:
        url = p.pop("_img")
        if not url:
            continue
        key = hashlib.sha1(f"{p['n']}|{p['la']}|{p['lo']}".encode()).hexdigest()[:16]
        path = f"photos/{key}.jpg"
        if photos or os.path.exists(path):
            jobs[path] = url
            p["ph"] = path
    if photos:
        os.makedirs("photos", exist_ok=True)
        todo = [(u, pth) for pth, u in jobs.items() if not os.path.exists(pth)]
        print(f"Saving {len(todo)} new photos ({len(jobs) - len(todo)} already saved)...")
        with concurrent.futures.ThreadPoolExecutor(8) as ex:
            done = set(filter(None, ex.map(save_photo, todo)))
        for p in places:
            if p.get("ph") and not os.path.exists(p["ph"]):
                del p["ph"]
        # Remove photos of places that are no longer on the map.
        used = {os.path.basename(p["ph"]) for p in places if p.get("ph")}
        stale = [f for f in os.listdir("photos") if f.endswith(".jpg") and f not in used]
        for f in stale:
            os.remove(os.path.join("photos", f))
        if stale:
            print(f"Removed {len(stale)} photos no longer used.")
    out = "// Generated by build_places.py from the Somerville Sights map. Do not edit by hand.\n"
    out += "window.SIGHTS = " + json.dumps({"source": URL, "categories": cats, "places": places},
                                           ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("places.js", "w", encoding="utf-8").write(out)
    gone = sum(1 for p in places if p.get("g"))
    withph = sum(1 for p in places if p.get("ph"))
    print(f"{len(places)} places ({gone} marked gone, {withph} with a saved photo) in {len(cats)} categories -> places.js")
    for c in cats:
        print(f"  {c['count']:4}  {c['name']}")


if __name__ == "__main__":
    main()
