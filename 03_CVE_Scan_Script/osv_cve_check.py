"""Tra CVE cho danh sach package@version qua OSV, kem EPSS (FIRST) va KEV (CISA).

Dung:  python -I osv_check.py packages.txt [ecosystem] > ket_qua.md
packages.txt: moi dong mot "ten@phien_ban", vi du "lodash@4.17.20". Dong bat dau bang # bi bo qua.
ecosystem mac dinh "npm" (khac: PyPI, Go, Maven, NuGet...).
Chi doc API cong khai (OSV, FIRST, CISA), khong gui du lieu noi bo ra ngoai.
"""
import json
import sys
import urllib.request

OSV_QUERY = "https://api.osv.dev/v1/query"
OSV_VULN = "https://api.osv.dev/v1/vulns/"
EPSS = "https://api.first.org/data/v1/epss?cve="
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def get(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "qa-osv-check"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def split_spec(line):
    i = line.rfind("@")
    return line[:i], line[i + 1:]


def fixed_versions(vuln, pkg):
    out = []
    for a in vuln.get("affected", []):
        if a["package"]["name"] != pkg:
            continue
        for r in a.get("ranges", []):
            for e in r["events"]:
                if "fixed" in e:
                    out.append(e["fixed"])
    return sorted(set(out))


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # -I bo qua PYTHONIOENCODING, console/redirect Windows mac dinh cp1252
    path = sys.argv[1]
    eco = sys.argv[2] if len(sys.argv) > 2 else "npm"
    specs = [l.strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    kev = {v["cveID"] for v in get(KEV)["vulnerabilities"]}
    print("| Package | Version | Advisory | CVE | Severity | CVSS vector | Fixed in | EPSS | KEV | Summary |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for spec in specs:
        pkg, ver = split_spec(spec)
        res = get(OSV_QUERY, {"package": {"name": pkg, "ecosystem": eco}, "version": ver})
        vulns = res.get("vulns", [])
        if not vulns:
            print(f"| {pkg} | {ver} | - | - | - | - | - | - | - | khong co advisory |")
        for v in vulns:
            full = get(OSV_VULN + v["id"])
            cves = [a for a in full.get("aliases", []) if a.startswith("CVE-")]
            sev = full.get("database_specific", {}).get("severity", "")
            vec = next((s["score"] for s in full.get("severity", []) if s["type"] == "CVSS_V3"), "")
            vec = vec or next((s["score"] for s in full.get("severity", [])), "")
            epss = ""
            if cves:
                d = get(EPSS + cves[0]).get("data", [])
                epss = d[0]["epss"] if d else ""
            in_kev = "YES" if any(c in kev for c in cves) else "no"
            fx = ", ".join(fixed_versions(full, pkg)) or "chua co"
            summ = full.get("summary", "").replace("|", "/")
            print(f"| {pkg} | {ver} | {v['id']} | {', '.join(cves)} | {sev} | {vec} | {fx} | {epss} | {in_kev} | {summ} |")


if __name__ == "__main__":
    main()
