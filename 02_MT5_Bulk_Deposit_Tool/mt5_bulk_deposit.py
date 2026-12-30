"""
MT5 test-account funding tool: nap balance hang loat vao cac account MT5 test qua Manager API.

Modes:
  detect  : CHI DOC. Ket noi, doc group->currency cua tung account, xuat preview + thong ke.
            KHONG nap tien.
  deposit : Nap balance. JPY -> 500000, USD -> 10000. Account la/khong ton tai -> bo qua + log.
            Ghi ledger de chay lai khong bi nap trung. Ghi balance truoc/sau de doi chung.

Config (JSON), mac dinh: mgr_config.json (cung thu muc voi script)
  { "server": "<host>:443", "login": <manager_login_int>,
    "password": "<manager_password>", "timeout": 30000 }

Usage:
  python mt5_bulk_deposit.py detect
  python mt5_bulk_deposit.py deposit --limit 3      # test 3 account dau
  python mt5_bulk_deposit.py deposit                # full
"""
import argparse
import csv
import json
import os
import sys
import time

import MT5Manager

HERE = os.path.dirname(os.path.abspath(__file__))

AMOUNTS = {"JPY": 500000.0, "USD": 10000.0}
DEAL_BALANCE = int(MT5Manager.MTDeal.EnDealAction.DEAL_BALANCE)  # = 2
COMMENT = "QA test funding"
# pump toi thieu: USERS | GROUPS | ACTIVITY
PUMP_MODE = (int(MT5Manager.ManagerAPI.EnPumpModes.PUMP_MODE_USERS)
             | int(MT5Manager.ManagerAPI.EnPumpModes.PUMP_MODE_GROUPS)
             | int(MT5Manager.ManagerAPI.EnPumpModes.PUMP_MODE_ACTIVITY))


def err():
    try:
        return MT5Manager.LastError()
    except Exception as e:  # noqa
        return ("?", "?", str(e))


def load_config(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)
    for k in ("server", "login", "password"):
        if k not in cfg or cfg[k] in ("", None):
            sys.exit(f"[CONFIG] thieu truong '{k}' trong {path}")
    cfg.setdefault("timeout", 30000)
    cfg["login"] = int(cfg["login"])
    return cfg


def load_accounts(path):
    logins = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw = (row.get("login") or "").strip()
            if not raw:
                continue
            try:
                logins.append(int(raw))
            except ValueError:
                print(f"[WARN] login khong hop le, bo qua: {raw!r}")
    # loai trung, giu thu tu
    seen, uniq = set(), []
    for lg in logins:
        if lg not in seen:
            seen.add(lg)
            uniq.append(lg)
    return uniq


def connect(cfg):
    mgr = MT5Manager.ManagerAPI()
    ok = mgr.Connect(cfg["server"], cfg["login"], cfg["password"], PUMP_MODE, cfg["timeout"])
    if not ok:
        sys.exit(f"[CONNECT] that bai toi {cfg['server']} login {cfg['login']}: {err()}")
    print(f"[CONNECT] OK -> {cfg['server']} as manager {cfg['login']}")
    return mgr


def build_currency_map(mgr, logins):
    """Tra ve dict login -> {group, currency, exists(bool), balance}."""
    info = {}
    users = mgr.UserGetByLogins(logins)
    if users is False or users is None:
        sys.exit(f"[USERS] UserGetByLogins that bai: {err()}")
    found = {}
    for u in users:
        found[int(u.Login)] = u
    # group -> currency cache
    gcur = {}
    for lg in logins:
        u = found.get(lg)
        if u is None:
            info[lg] = {"group": "", "currency": "", "exists": False, "balance": None}
            continue
        grp = u.Group
        if grp not in gcur:
            g = mgr.GroupGet(grp)
            gcur[grp] = (g.Currency if g else "")
        info[lg] = {"group": grp, "currency": gcur[grp], "exists": True,
                    "balance": float(u.Balance)}
    return info


def get_balance(mgr, login):
    """Doc balance FRESH tu server (UserRequest), khong dung cache pump."""
    u = mgr.UserRequest(login)
    if not u:
        return None
    return float(u.Balance)


def write_csv(path, rows, header):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, "") for h in header])
    print(f"[OUT] {path}")


def load_ledger(path):
    done = set()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if (row.get("status") or "").upper() == "OK":
                    try:
                        done.add(int(row["login"]))
                    except (KeyError, ValueError):
                        pass
    return done


def append_ledger(path, row):
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["login", "currency", "amount", "status", "deal_ticket",
                        "balance_before", "balance_after", "error"])
        w.writerow([row["login"], row["currency"], row["amount"], row["status"],
                    row.get("deal_ticket", ""),
                    row.get("balance_before", ""), row.get("balance_after", ""),
                    row.get("error", "")])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["detect", "deposit"])
    ap.add_argument("--config", default=os.path.join(HERE, "mgr_config.json"))
    ap.add_argument("--accounts", default=os.path.join(HERE, "accounts.csv"),
                    help="CSV co cot login")
    ap.add_argument("--outdir", default=os.path.join(HERE, "out"))
    ap.add_argument("--limit", type=int, default=0, help="chi xu ly N account dau (test)")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    cfg = load_config(args.config)
    logins = load_accounts(args.accounts)
    if args.limit > 0:
        logins = logins[:args.limit]
    print(f"[LOAD] {len(logins)} account tu {args.accounts}")

    mgr = connect(cfg)
    try:
        info = build_currency_map(mgr, logins)

        # thong ke
        stats = {"JPY": 0, "USD": 0, "OTHER": 0, "MISSING": 0}
        preview = []
        for lg in logins:
            d = info[lg]
            cur = d["currency"]
            if not d["exists"]:
                bucket = "MISSING"
            elif cur in AMOUNTS:
                bucket = cur
            else:
                bucket = "OTHER"
            stats[bucket] += 1
            preview.append({
                "login": lg, "group": d["group"], "currency": cur,
                "exists": d["exists"], "balance": d["balance"],
                "planned_amount": AMOUNTS.get(cur, "") if d["exists"] else "",
                "bucket": bucket,
            })

        write_csv(os.path.join(args.outdir, "preview_currency.csv"), preview,
                  ["login", "group", "currency", "exists", "balance",
                   "planned_amount", "bucket"])
        print(f"[STATS] JPY={stats['JPY']} USD={stats['USD']} "
              f"OTHER={stats['OTHER']} MISSING={stats['MISSING']} "
              f"(tong {len(logins)})")

        if args.mode == "detect":
            print("[DONE] detect mode: khong nap tien.")
            return

        # ===== deposit =====
        ledger_path = os.path.join(args.outdir, "deposit_ledger.csv")
        done = load_ledger(ledger_path)
        if done:
            print(f"[LEDGER] {len(done)} account da nap truoc do -> bo qua")

        results = []
        n_ok = n_skip = n_fail = 0
        for lg in logins:
            d = info[lg]
            cur = d["currency"]
            row = {"login": lg, "currency": cur, "amount": "", "status": "",
                   "deal_ticket": "", "balance_before": "", "balance_after": "",
                   "error": ""}

            if lg in done:
                row["status"] = "SKIP_DONE"
                n_skip += 1
                results.append(row); continue
            if not d["exists"]:
                row["status"] = "SKIP_MISSING"; row["error"] = "account khong ton tai"
                n_skip += 1; results.append(row); continue
            if cur not in AMOUNTS:
                row["status"] = "SKIP_CURRENCY"; row["error"] = f"currency={cur!r}"
                n_skip += 1; results.append(row); continue

            amount = AMOUNTS[cur]
            row["amount"] = amount
            bal_before = get_balance(mgr, lg)   # FRESH
            row["balance_before"] = bal_before
            res = mgr.DealerBalance(lg, amount, DEAL_BALANCE, COMMENT)
            code = err()[0]
            if res is False or res is None or code != 0:
                row["status"] = "FAIL"; row["error"] = str(err())
                n_fail += 1
            else:
                row["deal_ticket"] = int(res)
                bal_after = get_balance(mgr, lg)  # FRESH
                row["balance_after"] = bal_after
                # kiem tra delta khop amount (dung so hoc float dung sai so nho)
                if (bal_before is not None and bal_after is not None
                        and abs((bal_after - bal_before) - amount) > 0.01):
                    row["status"] = "OK_DELTA_WARN"
                    row["error"] = f"delta={bal_after - bal_before} != {amount}"
                else:
                    row["status"] = "OK"
                n_ok += 1
                append_ledger(ledger_path, row)
            results.append(row)
            if (n_ok + n_fail) % 25 == 0 and (n_ok + n_fail) > 0:
                print(f"  ... {n_ok} OK, {n_fail} FAIL, {n_skip} SKIP")

        write_csv(os.path.join(args.outdir, "deposit_results.csv"), results,
                  ["login", "currency", "amount", "status",
                   "balance_before", "balance_after", "error"])
        print(f"[DONE] OK={n_ok} FAIL={n_fail} SKIP={n_skip} (tong {len(logins)})")
    finally:
        try:
            mgr.Disconnect()
        except Exception:  # noqa
            pass


if __name__ == "__main__":
    main()
