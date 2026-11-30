# 水文水質データベースから琵琶湖5観測所の日水位を取り、平均して保存する(1回だけ動かす用)
import re, sys, time, csv, urllib.request
from collections import defaultdict

UA = {"User-Agent": "Mozilla/5.0 (biwakodate history fetch)"}
BASE = "http://www1.river.go.jp"
WANT = ["片山", "彦根", "大溝", "堅田", "三保ヶ崎"]
Y0, Y1 = int(sys.argv[1]) if len(sys.argv) > 1 else 1991, int(sys.argv[2]) if len(sys.argv) > 2 else 2025


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("cp932", "replace")
        except Exception as e:
            print("retry", url, e)
            time.sleep(3 + i * 5)
    return ""


def find_ids():
    ids = {}
    for n in range(3010, 3100, 10):
        sid = f"30604128660{n}"
        h = get(f"{BASE}/cgi-bin/SiteInfo.exe?ID={sid}")
        m = re.search(r"観測所名.*?<TD[^>]*>\s*([^<（(]+)", h, re.S | re.I)
        name = m.group(1).strip() if m else ""
        print(sid, repr(name))
        for w in WANT:
            if name.startswith(w) and w not in ids:
                ids[w] = sid
        time.sleep(1)
    return ids


def year_vals(sid, y, dbg=False):
    url = f"{BASE}/cgi-bin/DspWaterData.exe?KIND=3&ID={sid}&BGNDATE={y}0101&ENDDATE={y}1231&KAWABOU=NO"
    h = get(url)
    if dbg:
        print("---- page head ----\n", h[:3000])
    m = re.search(r'href="([^"]+\.dat)"', h, re.I)
    txt = ""
    if m:
        u = m.group(1)
        txt = get(u if u.startswith("http") else BASE + u)
        if dbg:
            print("---- dat head ----\n", txt[:1500])
    out = {}
    for line in txt.splitlines():
        d = re.match(r"\s*(\d{4})/(\d{2})/(\d{2})\s*,(.*)", line)
        if not d:
            continue
        nums = [float(x) for x in re.findall(r"(?<![\w.])-?\d+\.\d+", d.group(4)) if abs(float(x)) < 50]
        if nums:
            out[f"{d.group(1)}-{d.group(2)}-{d.group(3)}"] = sum(nums) / len(nums)
    return out


def main():
    ids = find_ids()
    print("ids", ids)
    per = defaultdict(dict)
    first = True
    for w, sid in ids.items():
        for y in range(Y0, Y1 + 1):
            v = year_vals(sid, y, dbg=first)
            first = False
            print(w, y, len(v))
            for k, x in v.items():
                per[k][w] = x
            time.sleep(1)
    rows = []
    for k in sorted(per):
        vs = list(per[k].values())
        if len(vs) >= 3:
            rows.append((k, round(sum(vs) / len(vs), 3), len(vs)))
    with open("data/history/biwako_level_daily.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["date", "level", "n"])
        wr.writerows(rows)
    print("rows", len(rows), rows[:3], rows[-3:])


main()
