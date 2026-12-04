"""Functional acceptance of the unmodified Web engine over its normal HTTP forms."""
import csv
from http.cookiejar import CookieJar
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor
from bs4 import BeautifulSoup

root = Path(__file__).resolve().parent
base = sys.argv[1].rstrip("/")
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
checks = []

def session():
    return build_opener(HTTPCookieProcessor(CookieJar()))

def request(agent, path, data=None):
    encoded = urlencode(data).encode() if data is not None else None
    with agent.open(base+"/"+path, encoded, timeout=45) as r:
        return r.read()

def document(agent, path, label, data=None):
    raw = request(agent,path,data)
    (out/f"{label}.html").write_bytes(raw)
    return BeautifulSoup(raw,"html.parser")

def configured():
    agent = session()
    request(agent,"")
    page = BeautifulSoup(request(agent,"src/header.php",{"selectArch":"rv32im","btnArch":"Select"}),"html.parser")
    arch = page.select_one("select[name=selectArch] option[selected]")
    if arch is None or arch["value"]!="rv32im":
        raise AssertionError("RV32IM not selected")
    for k, v in (("selectForwarding","forwarding_true"),("selectBranchRes","flush")):
        if page.select_one(f"select[name={k}] option[selected]")["value"] != v:
            raise AssertionError(f"Unexpected {k}")
    return agent

def run(name):
    agent = configured()
    assembly = (root/f"{name}.s").read_text(encoding="ascii")
    loaded = document(agent,"src/assembler.php",name+"-load",{"codice":assembly,"asmName":name})
    if "ERROR:" in loaded.get_text(" ",strip=True):
        raise AssertionError(f"{name} rejected: {loaded.get_text(' ',strip=True)[-400:]}")
    request(agent,"src/executeAll.php")
    end = document(agent,"src/leftPanel.php?dst=registri",name+"-registers")
    if not re.search(r"EXECUTION COMPLETED IN\s+\d+ CLOCK CYCLES",end.get_text(" ",strip=True)):
        raise AssertionError(f"{name} did not finish")
    return agent,end

def cells(row):
    return [x.get_text(" ",strip=True) for x in row.find_all("td",recursive=False)]

def test_registers(name, expected):
    _, snapshot = run(name)
    actual = {}
    for row in snapshot.find_all("tr"):
        c = cells(row)
        if len(c)==4 and c[0].isdigit() and re.fullmatch("[01]{32}",c[3]):
            actual[c[1]] = int(c[3],2)
    for reg, want in expected.items():
        got = actual.get(reg)
        if got != want & 0xffffffff:
            raise AssertionError(f"{name} {reg}: {got} != {want & 0xffffffff}")
    checks.append({"test":name,"expected":expected,"actual_bits":{k:actual[k] for k in expected}})
    print(f"PASS {name}: {len(expected)} register checks",flush=True)

def test_workload(name, vectors):
    with (root/f"{vectors}-expected.tsv").open() as f:
        expected = list(csv.DictReader(f,delimiter="\t"))
    agent,_ = run(name)
    memory = document(agent,"src/leftPanel.php?dst=dati&tipo=wserie",name+"-memory",
                      {"parola1":expected[0]["address"],"parola2":expected[-1]["address"]})
    actual = {}
    for row in memory.find_all("tr"):
        c = cells(row)
        if len(c)==6 and c[-1].isdigit():
            fields=[re.match(r"^[01]{8}",v) for v in c[1:5]]
            if all(fields):
                actual[int(c[-1])] = int("".join(v[0] for v in fields),2)
    values = [dict(row, actual=f"{actual[int(row['address'])]:08X}") for row in expected]
    with (out/f"{name}-actual.tsv").open("w",newline="",encoding="ascii") as f:
        writer = csv.DictWriter(f,fieldnames=list(values[0]),delimiter="\t")
        writer.writeheader()
        writer.writerows(values)
    mismatch = [v for v in values if v["actual"] != v["min_bits"]]
    if mismatch:
        raise AssertionError(f"{name}: mismatches: {mismatch[:3]}")
    checks.append({"test":name,"verified_words":len(values)})
    print(f"PASS {name}: {len(values)} memory words",flush=True)

test_registers("rv32i-regression", {"a0":-4,"a1":7,"a2":3,"a3":-11,"a4":1,"a5":5,"a6":-11,"a7":19,"t0":5})
for pair in ("personal","edge"):
    test_workload(pair+"-baseline",pair)
if "--baseline-only" not in sys.argv:
    test_registers("register-cases", {"x0":0,"a0":-9,"a1":-9,"a2":-9,"a3":-9,"a4":0,"a5":3,"a6":-6,"a7":12,"t3":1,"t4":7})
    for pair in ("personal","edge"):
        test_workload(pair+"-custom",pair)
        baseline=(out/f"{pair}-baseline-actual.tsv").read_bytes()
        if baseline!=(out/f"{pair}-custom-actual.tsv").read_bytes():
            raise AssertionError(f"{pair}: baseline and custom output evidence differs")
    agent=configured()
    rejected=document(agent,"src/assembler.php","reject-threshold",
                      {"codice":"threshold a0,a0,a1\n"})
    if "Instruction not decodable" not in rejected.get_text(" ",strip=True):
        raise AssertionError("Expected rejection of colliding THRESHOLD mnemonic")
    checks.append({"test":"reject-threshold","rejected":True})
    print("PASS colliding THRESHOLD mnemonic rejected",flush=True)
(out/"functional-results.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8")
