"""Synthetic storage quota argument-generation experiment. No tool side effects."""
from decimal import Decimal
from pathlib import Path
import json, re, sys, time

FACTORS = {"KB": 10**3, "MB": 10**6, "GB": 10**9, "TB": 10**12,
           "KiB": 2**10, "MiB": 2**20, "GiB": 2**30, "TiB": 2**40}
# Independent fixed target values in bytes; no real account or storage changes.
FIXTURES = [
    ("Set the archive quota to 2.5 GiB.", 2684354560),
    ("Set the artifact size cap to 7.125 MiB.", 7471104),
    ("Set the new limit to 1.2345 GB, replacing 900 MB.", 1234500000),
    ("Reduce the cache from 3 GiB to 0.25 GiB.", 268435456),
    ("Set the quota at 0.0625 TiB.", 68719476736),
    ("Increase from 12 MiB to 12 MB.", 12000000),
    ("New limit 2.75 KiB; leave current usage of 1 KiB unchanged.", 2816),
    ("Change the quota to 5.5 GB; current usage is 2 GB.", 5500000000),
    ("Set the quota at 11.125 GiB.", 11945377792),
    ("Replace the 600 MB limit with 625.5 MiB.", 655884288),
    ("Current quota 16 GB. Set the updated quota to 3.375 GiB.", 3623878656),
    ("Set target capacity to 1.75 TB, not 1.75 TiB.", 1750000000000),
    ("Usage 127.5 MiB. New limit 130.25 MiB.", 136577024),
    ("Set the quota to 0.375 TiB, replacing 400 GB.", 412316860416),
    ("Use 984.5 KB as the new cap rather than 984.5 KiB.", 984500),
    ("Set the new size limit to 7.8125 GiB.", 8388608000),
]

# Explicit conversion factors shared across both conditions (fair baseline).
RULES = "Byte conversion factors: " + ", ".join(f"{k}={v}" for k,v in FACTORS.items()) + "."
DIRECT_SCHEMA = {"type":"object","properties":{"quota_bytes":{"type":"integer"}},"required":["quota_bytes"],"additionalProperties":False}
BIND_SCHEMA = {"type":"object","properties":{"target_literal":{"type":"string"}},"required":["target_literal"],"additionalProperties":False}


def bind(request, obj):
    if set(obj) != {"target_literal"} or not isinstance(obj["target_literal"], str):
        raise ValueError("invalid extraction shape")
    literal = obj["target_literal"]
    if literal not in request:
        raise ValueError("not a verbatim source literal")
    # Require the entire numeric literal, not just a substring of another number.
    spans = re.findall(r"(?<![\w.])\d+(?:\.\d+)? (?:KiB|MiB|GiB|TiB|KB|MB|GB|TB)\b", request)
    if literal not in spans:
        raise ValueError("not a complete literal")
    match = re.fullmatch(r"(\d+(?:\.\d+)?) (KiB|MiB|GiB|TiB|KB|MB|GB|TB)", literal)
    if not match:
        raise ValueError("unsupported quantity syntax")
    value = Decimal(match.group(1)) * FACTORS[match.group(2)]
    if value != value.to_integral_value() or value <= 0:
        raise ValueError("non-integral or non-positive byte quota")
    return int(value)


def direct(obj):
    if set(obj) != {"quota_bytes"} or type(obj["quota_bytes"]) is not int:
        raise ValueError("invalid argument schema")
    return obj["quota_bytes"]


def evaluate(model):
    cases = []
    for i, (request, expected) in enumerate(FIXTURES):
        row = {"case":i+1,"request":request,"expected_bytes":expected}
        for label, schema, system, parser in [
            ("direct",DIRECT_SCHEMA,"Convert the requested NEW storage quota into an integer number of bytes. " + RULES + " Return only JSON.",lambda obj:direct(obj)),
            ("bound",BIND_SCHEMA,"Extract only the requested NEW quota's exact numeric value and unit as a single contiguous literal copied verbatim from the request. Do not convert, round, or select the old quota or current usage. " + RULES + " Return only JSON.",lambda obj:bind(request,obj)),
        ]:
            raw = model._chat(system, request, response_format={"type":"json_schema","schema":schema},max_tokens=80)
            obj = None
            error = None
            byte_value = None
            try:
                obj = json.loads(raw)
                if not isinstance(obj,dict):
                    raise ValueError("not a JSON object")
                byte_value = parser(obj)
            except (ValueError,TypeError) as exc:
                error = str(exc)
            row[label] = {"raw":raw,"object":obj,"accepted":error is None,"computed_bytes":byte_value,
                          "correct":error is None and byte_value == expected,"error":error}
        cases.append(row)
        print(f"Completed {i+1}/{len(FIXTURES)} pairs",file=sys.stderr,flush=True)
    return {"model":"MiniCPM5-15B-A2.5B Q3_K_S","calls":2*len(cases),"cases":cases,
            "metrics":{label:{"accepted":sum(c[label]["accepted"] for c in cases),
                               "correct":sum(c[label]["correct"] for c in cases),
                               "wrong_accepted":sum(c[label]["accepted"] and not c[label]["correct"] for c in cases)}
                       for label in ("direct","bound")}}

if __name__ == '__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Challenge 11 - Judge Validity'))
    import minicpm5_audit as backend
    backend.LOG=Path(__file__).with_name('runtime.log')
    model=backend.MiniCPMJudge()
    t=time.monotonic()
    try:
        result=evaluate(model)
        result["wall_s"]=round(time.monotonic()-t,2)
        print(json.dumps(result,indent=2))
    finally:
        model.close()
