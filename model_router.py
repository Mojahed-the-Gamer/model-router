"""Offline advisory model router. No network or execution interfaces."""
import argparse
import json
import re
from pathlib import Path

TASKS = ("text", "code", "reasoning", "qa", "image", "video", "audio")
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}/[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}")

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result

def fresh(value, now, seconds):
    return type(value) is int and 0 <= now - value <= seconds

def evaluate(catalog, task, now):
    """Classify supplied evidence; no assertion here grants execution authority."""
    if task not in TASKS or type(now) is not int:
        raise ValueError("Invalid task or snapshot time")
    if type(catalog) is not dict or set(catalog) != {"observed_at", "models"}:
        raise ValueError("Invalid catalog")
    if type(catalog["models"]) is not list:
        raise ValueError("Expected model list")
    seen = set()
    rows = []
    for model in catalog["models"]:
        if type(model) is not dict or set(model) != {"id", "declared", "verified", "price", "cooldown_until", "outcome"}:
            raise ValueError("Unexpected model fields")
        name = model["id"]
        if not isinstance(name, str) or not ID.fullmatch(name) or name in seen:
            raise ValueError("Invalid or duplicate model ID")
        seen.add(name)
        declared, verified, price = model["declared"], model["verified"], model["price"]
        cooldown, outcome = model["cooldown_until"], model["outcome"]
        if (type(declared) is not list or any(x not in TASKS for x in declared)
                or type(verified) is not dict or any(x not in TASKS or type(t) is not int for x,t in verified.items())
                or type(price) is not dict or set(price) != {"catalog_zero", "attested_at"}
                or type(price["catalog_zero"]) is not bool
                or price["attested_at"] is not None and type(price["attested_at"]) is not int
                or type(cooldown) is not int or cooldown < 0
                or outcome not in ("known", "unknown", "unverified")):
            raise ValueError("Invalid evidence")
        if not fresh(catalog["observed_at"], now, 21600):
            reason = "STALE_CATALOG"
        elif outcome == "unknown":
            reason = "UNKNOWN_OUTCOME"
        elif cooldown > now:
            reason = "COOLDOWN"
        elif task not in declared:
            reason = "UNDECLARED_TASK"
        elif outcome != "known" or not fresh(verified.get(task), now, 3600):
            reason = "TASK_UNVERIFIED"
        elif not price["catalog_zero"]:
            reason = "PRICE_UNCONFIRMED"
        elif not fresh(price["attested_at"], now, 21600):
            reason = "PRICE_UNCONFIRMED"
        else:
            reason = "ADVISORY_CANDIDATE"
        rows.append({"id":name,"status":reason})
    return {"task":task,"as_of":now,"execution_permitted":False,
            "records":sorted(rows,key=lambda x:(x["status"]!="ADVISORY_CANDIDATE",x["id"]))}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("--task",choices=TASKS,required=True)
    parser.add_argument("--as-of",type=int,required=True,help="Unix UTC seconds")
    args = parser.parse_args()
    try:
        if args.catalog.stat().st_size>1048576:
            raise ValueError("Catalog size limit")
        catalog=json.loads(args.catalog.read_text(encoding="utf-8"), object_pairs_hook=unique)
        print(json.dumps(evaluate(catalog,args.task,args.as_of),indent=2))
    except (OSError,ValueError,TypeError,RecursionError):
        parser.exit(2,"Invalid catalog or arguments.\n")

if __name__=="__main__":
    main()

