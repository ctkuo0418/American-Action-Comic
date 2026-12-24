#!/usr/bin/env python3
"""Store explicit, scoped user style preferences locally; no network."""
import argparse, json, os
from pathlib import Path
from datetime import datetime, timezone
DEFAULT=Path.home()/".american-action-comic"/"preferences.json"

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--store",type=Path,default=DEFAULT)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add"); a.add_argument("--scope",required=True); a.add_argument("--preference",required=True); a.add_argument("--consent",action="store_true")
    l=sub.add_parser("list"); l.add_argument("--scope",required=True)
    d=sub.add_parser("delete"); d.add_argument("--scope",required=True); d.add_argument("--confirm",action="store_true")
    o=p.parse_args()
    if o.cmd=="add" and not o.consent:p.error("explicit user consent required")
    if o.cmd=="delete" and not o.confirm:p.error("explicit confirmation required")
    try: rows=json.loads(o.store.read_text()) if o.store.exists() else []
    except (OSError,ValueError) as e: p.error(str(e))
    if not isinstance(rows,list):p.error("invalid preferences store")
    if o.cmd=="list":
        print(json.dumps([r for r in rows if r["scope"] in (o.scope,"global")],ensure_ascii=False,indent=2));return
    if o.cmd=="add":
        if not o.preference.strip() or not o.scope.strip():p.error("scope and preference cannot be blank")
        rows.append({"scope":o.scope,"preference":o.preference,"recorded":datetime.now(timezone.utc).isoformat()})
    else:rows=[r for r in rows if r["scope"]!=o.scope]
    o.store.parent.mkdir(parents=True,exist_ok=True)
    tmp=o.store.with_suffix(".tmp")
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f: json.dump(rows,f,ensure_ascii=False,indent=2)
    os.replace(tmp,o.store)
    print("Saved scoped local preferences.")
if __name__=="__main__": main()
