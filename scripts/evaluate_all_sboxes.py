#!/usr/bin/env python3
"""Reproducible evaluation across every supported stored dataset; never overwrite input data."""
import argparse, ast, csv, json, re, sys, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from evaluation.sbox import SBox
from evaluation.extended_metrics import evaluate_sbox

def tables(path):
    group=path.relative_to(ROOT/"data").parts[0]
    if path.suffix==".txt":
        for i,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
            match=re.fullmatch(r"\s*\((\d+),\s*(\d+)\):\s*(\[.*\])\s*",line)
            if match:
                n,m=map(int,match.group(1,2))
                yield str(i),SBox(n,m,ast.literal_eval(match.group(3)),f"legacy-{i}")
        return
    d=json.loads(path.read_text(encoding="utf-8"))
    if isinstance(d,dict) and "sboxes" in d:
        for b in d["sboxes"]:
            n=b["bit_width"]; yield b["id"],SBox(n,n,b["sbox"],b.get("name",b["id"]))
    elif isinstance(d,dict) and "best" in d:
        n=int(group.split("x")[0]); yield "best",SBox(n,n,d["best"],path.stem)
    elif isinstance(d,dict) and "table" in d:
        n,m,t=d["input_size"],d["output_size"],d["table"]
        if path.name=="des.json" and len(t)==4 and all(isinstance(row,list) and len(row)==16 for row in t):
            # DES row = outer two bits; column = middle four bits.
            t=[t[((x>>4)&2)|(x&1)][(x>>1)&15] for x in range(64)]
        yield "table",SBox(n,m,t,d.get("name",path.stem))
    elif isinstance(d,list) and path.stem in ("apn_5","apn_6"):
        n=int(path.stem[-1])
        for i,t in enumerate(d): yield str(i),SBox(n,n,t,f"{path.stem}-{i}")
    else: raise ValueError("Unrecognized data schema")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"results"/"extended")
    parser.add_argument("--max-steps",type=int,default=256)
    parser.add_argument("--no-markov",action="store_true")
    parser.add_argument("--references-only",action="store_true",help="Skip optimizer run logs")
    args=parser.parse_args()
    if args.max_steps<1: parser.error("--max-steps must be positive")
    paths=sorted((ROOT/"data").rglob("*.json"))+[ROOT/"data/legacy/markov_variants.txt"]
    rows=[]; errors=[]; cache={}
    for path in paths:
        source=path.relative_to(ROOT).as_posix()
        group=path.relative_to(ROOT/"data").parts[0]
        if args.references_only and re.fullmatch(r"\d+x\d+_sboxes",group): continue
        try:
            for key,sbox in tables(path):
                try:
                    vals=tuple(int(v,0) if isinstance(v,str) else int(v) for v in sbox.table)
                    signature=(sbox.input_size,sbox.output_size,vals)
                    if signature not in cache:
                        cache[signature]=evaluate_sbox(sbox,markov=not args.no_markov,max_steps=args.max_steps)
                    digest=hashlib.sha256(json.dumps(signature,separators=(",",":")).encode()).hexdigest()
                    rows.append(dict(source=source,record=key,group=group,table_id=digest,
                                     **(cache[signature]|{"name":sbox.name})))
                except Exception as e: errors.append(dict(source=source,record=key,error=str(e)))
        except Exception as e: errors.append(dict(source=source,record="",error=str(e)))
    args.output.mkdir(parents=True,exist_ok=True)
    def save(name,records,columns):
        with (args.output/name).open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=columns); w.writeheader(); w.writerows(records)
    fields=list(dict.fromkeys(k for row in rows for k in row))
    save("metrics.csv",rows,fields)
    save("errors.csv",errors,["source","record","error"])
    (args.output/"manifest.json").write_text(json.dumps(dict(records=len(rows),unique_tables=len(cache),errors=len(errors),max_steps=args.max_steps,markov=not args.no_markov,references_only=args.references_only),indent=2)+"\n")
    print(f"{len(rows)} records; {len(cache)} unique tables; {len(errors)} errors")
    if errors: print("Review errors.csv; invalid records were not silently dropped.")
    if not rows: raise SystemExit(1)

if __name__=="__main__": main()
