"""Inventory available monthly 1h-kline and funding files per USDT symbol (names only, no market data).
Keeps only months strictly inside the permitted acquisition window (<= 2024-11; Dec 2024 handled by daily files)."""
import json, re, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
import time
def fetch(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(url, timeout=60).read().decode()
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError(url)
def keys(prefix):
    out, marker = [], ""
    while True:
        url = f"{S3}?prefix={prefix}" + (f"&marker={marker}" if marker else "")
        x = fetch(url)
        ks = re.findall(r"<Key>([^<]*)</Key>", x)
        out += ks
        if "<IsTruncated>true</IsTruncated>" not in x or not ks:
            return out
        marker = ks[-1]
def months(ks):
    return sorted({m.group(1) for k in ks if k.endswith('.zip') for m in [re.search(r"-(\d{4}-\d{2})\.zip$", k)] if m})
def inv(sym):
    kl = months(keys(f"data/futures/um/monthly/klines/{sym}/1h/"))
    fr = months(keys(f"data/futures/um/monthly/fundingRate/{sym}/"))
    return sym, kl, fr
if __name__ == "__main__":
    syms = [s for s in json.load(open("data/meta/symbols_klines.json")) if re.fullmatch(r"[0-9A-Z]+USDT(SETTLED)*", s)]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(inv, syms))
    out = {s: {"klines_1h_months": kl, "funding_months": fr} for s, kl, fr in res}
    json.dump(out, open("data/meta/inventory.json", "w"), indent=0, sort_keys=True)
    inwin = {s: v for s, v in out.items() if any("2020-10" <= m <= "2024-12" for m in v["klines_1h_months"])}
    print("symbols", len(out), "with 1h klines in 2020-10..2024-12:", len(inwin))
