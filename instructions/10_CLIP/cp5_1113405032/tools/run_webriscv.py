#!/usr/bin/env python3
"""用 HTTP 操作本機的 WebRISC-V：選 RV32IM → 載入程式 → Execute ALL → 讀週期與 out_buf。
用法：python3 run_webriscv.py <程式.s> <預期.txt>（容器名稱需為 webriscv_app，網址 http://localhost/）
"""
import http.cookiejar
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request

BASE = "http://localhost/"
jar = http.cookiejar.CookieJar()
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(path, **form):
    data = urllib.parse.urlencode(form).encode() if form else None
    return web.open(BASE + path, data, timeout=600).read().decode("latin-1")


DUMP = r"""
session_id($argv[1]); session_start(); $d=$_SESSION['data'][$_SESSION['index']];
echo json_encode(array('mem'=>$d['memDati'],'clock'=>$d['clock'],'fin'=>$d['finito'],'xlen'=>$_SESSION['XLEN'],'fw'=>$_SESSION['forwarding'],'br'=>$_SESSION['branchRes']));
"""

src, exp = open(sys.argv[1], encoding="utf-8").read(), open(sys.argv[2], encoding="utf-8").read()
want = [int(l.split("\t")[3], 16) for l in exp.splitlines()[1:]]
n = len(want)
call("index.php")
call("src/header.php", btnArch="1", selectArch="rv32im")
page = call("src/assembler.php", codice=src, asmName="cp5.s")
if "ERROR" in page:
    sys.exit("組譯錯誤：" + re.sub(r"<[^>]+>", " ", page[page.index("ERROR"):][:200]))
call("src/executeAll.php")
panel = call("src/leftPanel.php")
done = re.search(r"EXECUTION COMPLETED IN\s*<br>\s*(\d+)", panel)
sid = next(c.value for c in jar if c.name == "PHPSESSID")
raw = subprocess.run(["docker", "exec", "-u", "www-data", "webriscv_app", "php", "-r", DUMP, sid], capture_output=True, text=True).stdout
d = json.loads(raw)
mem = {int(k): v for k, v in d["mem"].items()} if isinstance(d["mem"], dict) else dict(enumerate(d["mem"]))
out = 1024 + 4 * n
got = [int("".join(mem.get(out + 4 * i + b) or "00000000" for b in (3, 2, 1, 0)), 2) for i in range(n)]
kernel = src.split("lw   a0, 0(s0)\n")[1].split("sw   a0")[0].strip().count("\n") + 1
retired = 5 + n * (kernel + 6)
ok = sum(g == w for g, w in zip(got, want))
cyc = int(done.group(1)) if done else None
print(f"{sys.argv[1]}: XLEN={d['xlen']} forwarding={d['fw']} cycles={cyc} instrs={retired} "
      + (f"CPI={cyc / retired:.4f} IPC={retired / cyc:.4f} " if cyc else "未完成 ") + f"out_buf {ok}/{n} 正確（起始位址 {out}）")
sys.exit(0 if ok == n and cyc else 1)
