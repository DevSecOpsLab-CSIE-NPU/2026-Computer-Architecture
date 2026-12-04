import csv, hashlib, html, json, re, sys, time
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler, HTTPCookieProcessor
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parent
delivery=root.parents[1]

settings=dict(selectArch='rv32im',selectForwarding='forwarding_true',selectBranchRes='flush')
experiment=root
gold={int(r['address'],16):int(r['official_expected'],16) for r in csv.DictReader(
 (experiment/'reference-outputs.tsv').read_text().splitlines(),delimiter='\t')}
def table(raw):
    match=re.search(rb"""<table\b[^>]*\bid=['"]simplePipeTable['"][^>]*>(.*?)</table>""",raw,re.S)
    assert match,'missing complete pipeline table'
    for row in re.finditer(rb'<tr\b[^>]*>(.*?)</tr>',match[1],re.S):
        yield [html.unescape(re.sub(rb'<[^>]+>',b'',c).decode()).strip()
               for c in re.findall(rb'<t[dh]\b[^>]*>(.*?)</t[dh]>',row[1],re.S)]
def html_rows(raw):
    page=BeautifulSoup(raw,'html.parser')
    return [[c.get_text(' ',strip=True) for c in row.find_all(['td','th'],recursive=False)]
            for row in page.find_all('tr')]
def write_tsv(path, header, rows):
    with path.open('w',newline='',encoding='utf-8') as fp:
        writer=csv.writer(fp,delimiter='\t')
        writer.writerow(header)
        writer.writerows(rows)
def run(url, parent, name, path, outputs=None):
    dest=parent/name
    dest.mkdir()
    jar=CookieJar()
    client=build_opener(ProxyHandler({}),HTTPCookieProcessor(jar))
    def req(route,label,fields=None):
        with client.open(url+route,urlencode(fields).encode() if fields is not None else None,timeout=300) as res:
            raw=res.read()
        (dest/f'{label}.html').write_bytes(raw)
        return raw
    code=path.read_text()
    (dest/'program.s').write_text(code)
    req('','index')
    cfg=BeautifulSoup(req('src/header.php','settings',{'selectArch':'rv32im','btnArch':'Select'}),'html.parser')
    assert {k:cfg.select_one(f'select[name={k}] option[selected]')['value'] for k in settings}==settings
    load=BeautifulSoup(req('src/assembler.php','load',{'codice':code,'asmName':name+'.s'}),'html.parser')
    assert 'ERROR:' not in load.get_text(' ',strip=True)
    ex=req('src/executeAll.php','execute')
    assert b'OVER 2000 CLOCK CYCLES' not in ex and b'OVER 4096 CLOCK CYCLES' not in ex
    raw=req('src/leftPanel.php?dst=registri','registers')
    text=' '.join(BeautifulSoup(raw,'html.parser').get_text(' ',strip=True).split())
    complete=re.search(r'EXECUTION COMPLETED IN\s+(\d+) CLOCK CYCLES',text)
    assert complete,text[-500:]
    cycles=int(complete[1])
    register_rows=[r for r in html_rows(raw) if len(r)==4 and re.fullmatch(r'\d+',r[0]) and re.fullmatch(r'-?\d+',r[2]) and re.fullmatch(r'[01]{32}',r[3])]
    assert [int(r[0]) for r in register_rows]==list(range(32)),register_rows
    raw=req('src/pipeTable.php','pipeline')
    rows=table(raw)
    for row in rows:
        if row and row[0]=='Instruction':
            header=[int(c) for c in row[1:]]
            break
    assert header[:10]==list(range(1,11)) and header[-1]>=cycles
    stages=[]
    retired=[]
    for idx,row in enumerate(rows):
        if not row:continue
        for cycle,stage in zip(header,row[1:]):
            if stage:
                stages.append((idx,row[0],cycle,stage))
                if stage=='W':retired.append((cycle,row[0]))
    retired.sort()
    assert retired[-1][0]==cycles and len({c for c,_ in retired})==len(retired)
    write_tsv(dest/'complete-pipeline.tsv',('row','instruction','cycle','stage'),stages)
    write_tsv(dest/'first-ten.tsv',('row','instruction','cycle','stage'),[r for r in stages if r[2]<=10])
    write_tsv(dest/'retired.tsv',('W','instruction'),retired)
    write_tsv(dest/'registers.tsv',('index','name','value','representation'),register_rows)
    memory={}
    for begin in range(0,4096,256):
        page=req('src/leftPanel.php?dst=dati&tipo=wserie',f'memory-{begin:04x}',{'parola1':begin,'parola2':begin+252})
        for row in html_rows(page):
            if len(row)==6 and row[-1].isdigit() and all(re.match('[01]{8}',b) for b in row[1:5]):
                a=int(row[-1]); memory[a]=int(''.join(b[:8] for b in row[1:5]),2)
    assert set(memory)==set(range(0,4096,4)),len(memory)
    write_tsv(dest/'memory.tsv',('address','word'),[(f'0x{a:04X}',f'0x{v:08X}') for a,v in sorted(memory.items())])
    if outputs:
        assert all(memory[a]==gold[a] for a in outputs)
        write_tsv(dest/'outputs.tsv',('address','actual','expected'),[(f'0x{a:04X}',f'0x{memory[a]:08X}',f'0x{gold[a]:08X}') for a in outputs])
    count=len(retired)
    result=dict(cycles=cycles,retired=count,CPI=cycles/count,IPC=count/cycles,non_retirement=cycles-count,
                last_W=retired[-1],verified_outputs=len(outputs or []),settings=settings,
                program_SHA256=hashlib.sha256(path.read_bytes()).hexdigest())
    (dest/'metrics.json').write_text(json.dumps(result,indent=2))
    print(name,result,flush=True)
    return result, jar
def gate(parent,a,b):
    for name in ('metrics.json','complete-pipeline.tsv','retired.tsv','registers.tsv','memory.tsv'):
        assert (parent/a/name).read_bytes()==(parent/b/name).read_bytes(),(a,b,name)
def main():
    original,diagnostic,folder=sys.argv[1:]
    parent=Path(folder)
    calib=root/'calib_webriscv.txt'
    segment=experiment/'top2-min-0-32.s'
    segout=list(range(1280,1408,4))
    for key,path,out,known in [('calibration',calib,None,(56,33)),('segment',segment,segout,(1126,915))]:
        for suffix,url in [('2000',original),('4096',diagnostic)]:
            result,_=run(url,parent,f'{key}-{suffix}',path,out)
            assert (result['cycles'],result['retired'])==known
        gate(parent,f'{key}-2000',f'{key}-4096')
        if key=='calibration':
            regs=dict((r['name'],int(r['value'])) for r in csv.DictReader((parent/'calibration-2000/registers.tsv').read_text().splitlines(),delimiter='\t'))
            assert [regs[r] for r in ('a0','a1','a2')]==[10,0,15]
        print('Equivalent:',key,flush=True)
    (parent/'equivalence-pass.json').write_text(json.dumps({'calibration':[56,33],'segment':[1126,915],
        'comparison':'Full pipeline events, W, registers, all writable memory, settings and program SHA-256 identical'},indent=2))
    reference=json.loads((experiment/'reference.json').read_text())
    cases=[('full-baseline',delivery/'evidence/cross-sim/top2-web-64.s','baseline_functional_instruction_count'),
           ('full-custom',root/'full-custom/program.s','custom_functional_instruction_count')]
    results={}
    for name,path,counter in cases:
        result,jar=run(diagnostic,parent,name,path,list(range(1280,1536,4)))
        assert result['retired']==reference[counter],(result,reference[counter])
        results[name]=result
        try:
            from screenshots import capture
            capture(diagnostic,parent/name,jar,result)
        except Exception as e:
            (parent/name/'screenshot-error.txt').write_text(repr(e))
            print('Screenshot blocked:',repr(e),flush=True)
    b,c=(results[n] for n in ('full-baseline','full-custom'))
    delta={k:b[k]-c[k] for k in ('cycles','retired','CPI','non_retirement')}
    delta.update(speedup=b['cycles']/c['cycles'],cycle_reduction_pct=100*delta['cycles']/b['cycles'],
                 retired_reduction_pct=100*delta['retired']/b['retired'],IPC_gain=c['IPC']-b['IPC'])
    (parent/'full-summary.json').write_text(json.dumps({'runs':results,'difference':delta},indent=2))
    print(delta,flush=True)
if __name__=='__main__':
    main()
