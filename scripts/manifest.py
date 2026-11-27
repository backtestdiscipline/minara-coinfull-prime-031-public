"""Write DATA_MANIFEST.json and data/meta/archive_sha256.tsv (publisher-verified archive hashes)."""
import glob, hashlib, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
lines = []
for ok in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "**", "*.zip.ok"), recursive=True)):
    rel = os.path.relpath(ok[:-3], os.path.join(ROOT, "data", "raw"))
    lines.append(f"{rel}\t{open(ok).read().strip()}")
for js in sorted(glob.glob(os.path.join(ROOT, "data", "raw", "funding_rest", "*.json"))):
    lines.append(f"{os.path.relpath(js, os.path.join(ROOT, 'data', 'raw'))}\t{sha(js)}")
tsv = os.path.join(ROOT, "data", "meta", "archive_sha256.tsv")
open(tsv, "w").write("\n".join(lines) + "\n")
log = json.load(open(os.path.join(ROOT, "data", "meta", "download_log.json")))
from collections import Counter
cnt = Counter(v.split(":")[0] for v in log.values())
def files(pat):
    return {os.path.relpath(p, ROOT): sha(p) for p in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)) if os.path.isfile(p)}
m = {
    "discovery": "031", "study": "minara-coinfull-prime-031", "retrieved_utc": "2026-11-27",
    "observation_boundary": {"first": "2020-10-01T00:00:00Z", "last_exclusive": "2024-12-30T00:00:00Z",
                             "reason": "MoneyZG BTCUSDT reserve warm-up begins 2024-12-30 06:20 UTC; 2025+ reserved portfolio-wide"},
    "market_sources": [
        {"name": "Binance USD-M 1h klines", "url": "https://data.binance.vision/data/futures/um/{monthly,daily}/klines/<SYM>/1h/",
         "coverage": "monthly 2020-10..2024-11, daily 2024-12-01..2024-12-29", "verification": "publisher .CHECKSUM sha256"},
        {"name": "Binance USD-M funding rates", "url": "https://data.binance.vision/data/futures/um/monthly/fundingRate/<SYM>/",
         "coverage": "monthly 2020-10..2024-11", "verification": "publisher .CHECKSUM sha256"},
        {"name": "Binance USD-M funding rates (Dec 2024)", "url": "https://fapi.binance.com/fapi/v1/fundingRate?symbol=<SYM>&startTime=1733011200000&endTime=1735516799999",
         "coverage": "2024-12-01..2024-12-29T23:59:59.999Z", "verification": "sha256 of saved response"},
        {"name": "Binance spot EURUSDT 1d klines", "url": "https://data.binance.vision/data/spot/{monthly,daily}/klines/EURUSDT/1d/",
         "coverage": "2020-10..2024-12-29", "verification": "publisher .CHECKSUM sha256"},
        {"name": "Binance USD-M bookTicker (spread sample)", "url": "https://data.binance.vision/data/futures/um/daily/bookTicker/<SYM>/",
         "coverage": "4 development dates x 6 symbols", "verification": "publisher .CHECKSUM sha256"},
        {"name": "ECB EUR/USD reference rate", "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?startPeriod=2020-10-01&endPeriod=2024-12-27&format=csvdata",
         "file": "data/meta/ecb_eurusd.csv", "use": "cross-check only"},
        {"name": "Binance USD-M exchangeInfo snapshot", "url": "https://fapi.binance.com/fapi/v1/exchangeInfo",
         "file": "data/meta/exchangeInfo_2026-11-27.json", "use": "lot step and minimum notional only; never eligibility"},
    ],
    "download_status_counts": dict(cnt),
    "archive_hash_list": {"file": "data/meta/archive_sha256.tsv", "entries": len(lines), "sha256": sha(tsv)},
    "derived_cache": files("data/cache/*"),
    "meta_files": files("data/meta/*"),
    "vendor_sources": files("sources/**/*"),
    "terms": "Binance public data archive (data.binance.vision) is Binance's provided bulk-download channel; data kept private, not redistributed.",
}
m["vendor_sources"] = {k: v for k, v in m["vendor_sources"].items() if "/docs_repo/" not in k}
json.dump(m, open(os.path.join(ROOT, "DATA_MANIFEST.json"), "w"), indent=1)
print("archives", len(lines), cnt)
