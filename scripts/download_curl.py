"""Fast path for download.py: emit a curl --parallel config for all pending jobs, then verify checksums.
usage: python3 scripts/download_curl.py plan > /tmp/cfp_curl.cfg ; curl -Z ... -K /tmp/cfp_curl.cfg ; python3 scripts/download_curl.py verify
Uses exactly the job list and boundary of download.py."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import download as D
def all_jobs():
    inv = json.load(open(os.path.join(D.ROOT, "..", "meta", "inventory.json")))
    syms = sorted(s for s, v in inv.items() if D.months_in_window(v["klines_1h_months"]))
    jobs = [j for s in syms for j in D.jobs_for(s, inv[s])]
    for m in [f"{y}-{mm:02d}" for y in range(2020, 2025) for mm in range(1, 13)]:
        if D.FIRST_MONTH <= m <= D.LAST_MONTH:
            jobs.append((f"data/spot/monthly/klines/EURUSDT/1d/EURUSDT-1d-{m}.zip", os.path.join(D.ROOT, "fx", f"EURUSDT-1d-{m}.zip")))
    for d in D.DEC_DAYS:
        jobs.append((f"data/spot/daily/klines/EURUSDT/1d/EURUSDT-1d-{d}.zip", os.path.join(D.ROOT, "fx", f"EURUSDT-1d-{d}.zip")))
    return syms, jobs
if sys.argv[1] == "plan":
    _, jobs = all_jobs()
    for rel, dest in jobs:
        if os.path.exists(dest + ".ok"):
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        print(f'url = "{D.BASE}{rel}"\noutput = "{dest}.part"')
        print(f'url = "{D.BASE}{rel}.CHECKSUM"\noutput = "{dest}.CHECKSUM"')
elif sys.argv[1] == "verify":
    syms, jobs = all_jobs()
    log = {}
    for rel, dest in jobs:
        if os.path.exists(dest + ".ok"):
            log[rel] = "ok"; continue
        part, chk = dest + ".part", dest + ".CHECKSUM"
        if not os.path.exists(part) or os.path.getsize(part) == 0:
            log[rel] = "404"; continue
        data = open(part, "rb").read()
        dg = hashlib.sha256(data).hexdigest()
        if os.path.exists(chk) and open(chk).read().split()[0] == dg:
            os.replace(part, dest); open(dest + ".ok", "w").write(dg); log[rel] = "ok"
        else:
            log[rel] = "checksum_mismatch"
    from collections import Counter
    print(Counter(log.values()))
    json.dump(log, open(os.path.join(D.ROOT, "..", "meta", "download_log.json"), "w"), indent=0, sort_keys=True)
