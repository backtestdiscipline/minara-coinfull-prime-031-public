"""List all USD-M symbol prefixes present in data.binance.vision for a data type."""
import sys, re, urllib.request, json
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def list_prefixes(prefix):
    out, marker = [], ""
    while True:
        url = f"{S3}?delimiter=/&prefix={prefix}" + (f"&marker={marker}" if marker else "")
        x = urllib.request.urlopen(url, timeout=60).read().decode()
        ps = re.findall(r"<Prefix>([^<]*)</Prefix>", x)[1:]
        out += ps
        if "<IsTruncated>true</IsTruncated>" not in x or not ps:
            return out
        marker = ps[-1]
if __name__ == "__main__":
    kind, dest = sys.argv[1], sys.argv[2]
    syms = sorted(p.rstrip("/").split("/")[-1] for p in list_prefixes(f"data/futures/um/monthly/{kind}/"))
    json.dump(syms, open(dest, "w"), indent=0)
    print(kind, len(syms))
