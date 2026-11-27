"""Bounded acquisition of Binance public archive data for Discovery 031.

Hard boundary: no observation at or after 2024-12-30 00:00 UTC is requested.
Monthly archives are used through 2024-11; December 2024 uses daily files for
2024-12-01..2024-12-29 (klines) and the REST funding endpoint with endTime
strictly before 2024-12-30 00:00 UTC. Every archive is checked against the
publisher's .CHECKSUM file. Output goes to data/raw (untrusted bytes, ignored by Git).
"""
import hashlib, io, json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/"
ROOT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
BOUNDARY_MS = 1735516800000  # 2024-12-30T00:00:00Z
FIRST_MONTH, LAST_MONTH = "2020-10", "2024-11"
DEC_DAYS = [f"2024-12-{d:02d}" for d in range(1, 30)]
assert DEC_DAYS[-1] == "2024-12-29"

def get(url, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError("failed " + url)

def fetch_verified(rel, dest):
    if os.path.exists(dest) and os.path.exists(dest + ".ok"):
        return "cached"
    data = get(BASE + rel)
    if data is None:
        return "404"
    chk = get(BASE + rel + ".CHECKSUM")
    digest = hashlib.sha256(data).hexdigest()
    if chk is None or chk.decode().split()[0] != digest:
        return "checksum_mismatch"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)
    with open(dest + ".ok", "w") as f:
        f.write(digest)
    return "ok"

def months_in_window(ms):
    return [m for m in ms if FIRST_MONTH <= m <= LAST_MONTH]

def jobs_for(sym, inv):
    out = []
    for m in months_in_window(inv["klines_1h_months"]):
        rel = f"data/futures/um/monthly/klines/{sym}/1h/{sym}-1h-{m}.zip"
        out.append((rel, os.path.join(ROOT, "klines_1h", sym, f"{m}.zip")))
    for m in months_in_window(inv["funding_months"]):
        rel = f"data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{m}.zip"
        out.append((rel, os.path.join(ROOT, "funding", sym, f"{m}.zip")))
    # December 2024 daily klines only for symbols that have a 2024-11 or 2024-12 monthly file
    if any(m in ("2024-11", "2024-12") for m in inv["klines_1h_months"]):
        for d in DEC_DAYS:
            rel = f"data/futures/um/daily/klines/{sym}/1h/{sym}-1h-{d}.zip"
            out.append((rel, os.path.join(ROOT, "klines_1h", sym, f"{d}.zip")))
    return out

def funding_dec(sym):
    dest = os.path.join(ROOT, "funding_rest", f"{sym}-2024-12.json")
    if os.path.exists(dest):
        return "cached"
    start = 1733011200000  # 2024-12-01T00:00Z
    end = BOUNDARY_MS - 1
    url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={start}&endTime={end}&limit=1000"
    data = get(url)
    if data is None:
        return "404"
    rows = json.loads(data)
    assert all(int(r["fundingTime"]) < BOUNDARY_MS for r in rows)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(rows, f)
    return f"ok:{len(rows)}"

def main():
    inv = json.load(open(os.path.join(ROOT, "..", "meta", "inventory.json")))
    syms = sorted(s for s, v in inv.items() if months_in_window(v["klines_1h_months"]))
    jobs = [j for s in syms for j in jobs_for(s, inv[s])]
    # spot EURUSDT daily klines for FX
    for m in [f"{y}-{mm:02d}" for y in range(2020, 2025) for mm in range(1, 13)]:
        if FIRST_MONTH <= m <= LAST_MONTH:
            jobs.append((f"data/spot/monthly/klines/EURUSDT/1d/EURUSDT-1d-{m}.zip", os.path.join(ROOT, "fx", f"EURUSDT-1d-{m}.zip")))
    for d in DEC_DAYS:
        jobs.append((f"data/spot/daily/klines/EURUSDT/1d/EURUSDT-1d-{d}.zip", os.path.join(ROOT, "fx", f"EURUSDT-1d-{d}.zip")))
    print("symbols", len(syms), "jobs", len(jobs), flush=True)
    log = {}
    with ThreadPoolExecutor(40) as ex:
        for (rel, _), st in zip(jobs, ex.map(lambda j: fetch_verified(*j), jobs)):
            log[rel] = st
    dec_syms = [s for s in syms if any(m in ("2024-11", "2024-12") for m in inv[s]["klines_1h_months"])]
    with ThreadPoolExecutor(4) as ex:
        for s, st in zip(dec_syms, ex.map(funding_dec, dec_syms)):
            log[f"rest:fundingRate:{s}:2024-12"] = st
    json.dump(log, open(os.path.join(ROOT, "..", "meta", "download_log.json"), "w"), indent=0, sort_keys=True)
    from collections import Counter
    print(Counter(v.split(":")[0] for v in log.values()))

if __name__ == "__main__":
    main()
