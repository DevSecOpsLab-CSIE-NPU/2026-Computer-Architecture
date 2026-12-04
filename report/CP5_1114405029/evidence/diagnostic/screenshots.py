import base64, csv, json, subprocess, time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import build_opener, ProxyHandler
import websocket

def capture(url,dest,jar,result):
    edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
    with TemporaryDirectory(prefix='cp5-edge-diagnostic-') as profile:
        proc=subprocess.Popen([str(edge),'--headless=new','--remote-debugging-port=0','--no-first-run',
                               f'--user-data-dir={profile}','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        ws=None
        try:
            port_file=Path(profile)/'DevToolsActivePort'
            for _ in range(150):
                if port_file.exists():break
                time.sleep(.1)
            port=port_file.read_text().splitlines()[0]
            with build_opener(ProxyHandler({})).open(f'http://127.0.0.1:{port}/json/list',timeout=10) as reply:
                tab=next(r for r in json.load(reply) if r['type']=='page')
            ws=websocket.create_connection(tab['webSocketDebuggerUrl'],suppress_origin=True,timeout=120,
                                           http_no_proxy=['127.0.0.1','localhost'])
            seq=0
            def cdp(method,**params):
                nonlocal seq
                seq+=1
                ws.send(json.dumps(dict(id=seq,method=method,params=params)))
                while (r:=json.loads(ws.recv())).get('id')!=seq:pass
                assert 'error' not in r,r
                return r.get('result',{})
            def js(code):
                r=cdp('Runtime.evaluate',expression=code,returnByValue=True)
                assert 'exceptionDetails' not in r,r
                return r['result'].get('value')
            def ready(target):
                for _ in range(200):
                    try:
                        if js('location.href')==target and js('document.readyState')=='complete':return
                    except AssertionError:pass
                    time.sleep(.15)
                raise RuntimeError(f'Page not ready: {target}')
            def nav(path):
                assert not cdp('Page.navigate',url=url+path).get('errorText')
                ready(url+path)
            def shot(name):
                (dest/f'{name}.png').write_bytes(base64.b64decode(cdp('Page.captureScreenshot',format='png',fromSurface=True)['data']))
            cdp('Page.enable')
            cdp('Network.enable')
            cdp('Emulation.setDeviceMetricsOverride',width=1450,height=950,deviceScaleFactor=1,mobile=False)
            for cookie in jar:
                assert cdp('Network.setCookie',url=url,name=cookie.name,value=cookie.value,path='/')['success']
            nav('src/leftPanel.php?dst=registri')
            assert f'EXECUTION COMPLETED IN {result["cycles"]} CLOCK CYCLES' in ' '.join(js('document.body.innerText').split())
            shot('completion-registers')
            nav('src/header.php')
            for k,v in result['settings'].items():
                assert js(f'document.querySelector("select[name={k}]").value')==v
            shot('settings')
            nav('src/pipeTable.php')
            js("document.getElementById('btnPipeType').click()")
            head=js("""(() => {const t=document.querySelector('#simplePipeTable');
                      const h=[...t.rows].find(r=>r.cells[0]?.textContent.trim()==='Instruction');
                      return [...h.cells].slice(1,11).map(c=>Number(c.textContent));})()""")
            assert head==list(range(1,11))
            shot('pipeline-first-ten')
            js("document.getElementById('btnPipeType').click(); window.scrollTo(0,0)")
            end=js("""(() => {const t=document.querySelector('#simplePipeTableCut');
                  const h=[...t.rows].find(r=>r.cells[0]?.textContent.trim()==='Instruction');
                  const c=[...h.cells].findIndex(e=>Number(e.textContent)===CYCLE);
                  const rows=[...t.rows].filter(r=>r.cells[c]?.textContent.trim()==='W');
                  if(c<1||rows.length!==1)return null;
                  const box=t.getBoundingClientRect();
                  return {instruction:rows[0].cells[0].textContent.trim(),
                          width:Math.ceil(box.right+scrollX+10),
                          height:Math.ceil(box.bottom+scrollY+10)};})()""".replace('CYCLE',str(result['cycles'])))
            assert end['instruction']==result['last_W'][1]
            cdp('Emulation.setDeviceMetricsOverride',width=max(1450,end['width']),height=max(950,end['height']),
                deviceScaleFactor=1,mobile=False)
            shot('pipeline-final-W')
            cdp('Emulation.setDeviceMetricsOverride',width=1450,height=950,deviceScaleFactor=1,mobile=False)
            nav('src/leftPanel.php?dst=dati&tipo=wstatic')
            route='src/leftPanel.php?dst=dati&tipo=wserie'
            expected=list(csv.DictReader((dest/'outputs.tsv').read_text().splitlines(),delimiter='\t'))
            coverage=[]
            for i in range(0,64,16):
                chunk=expected[i:i+16]
                start,stop=(int(chunk[j]['address'],16) for j in (0,-1))
                js("""(() => {const f=document.createElement('form');f.method='POST';f.action=ROUTE;
                    for(const [name,value] of Object.entries({parola1:START,parola2:STOP})){
                      const n=document.createElement('input');n.name=name;n.value=value;f.append(n);}
                    document.body.append(f);f.submit();})()"""
                    .replace('ROUTE',json.dumps(url+route)).replace('START',str(start)).replace('STOP',str(stop)))
                ready(url+route)
                for _ in range(100):
                    rev=js("""Array.from(document.querySelectorAll('tr'),r=>Array.from(r.cells,c=>c.innerText.trim()))
                          .filter(r=>r.length===6 && /^\d+$/.test(r[5]) && /^[01]{8}/.test(r[1]))""")
                    mapped={int(r[-1]):int(''.join(b[:8] for b in r[1:5]),2) for r in rev}
                    if mapped and set(mapped)==set(range(start,stop+1,4)):break
                    time.sleep(.1)
                assert all(mapped.get(int(r['address'],16))==int(r['expected'],16) for r in chunk)
                visible=js("""Array.from(document.querySelectorAll('tr')).filter(r=>r.cells.length===6 &&
                           /^\d+$/.test(r.cells[5].textContent.trim()) && r.getBoundingClientRect().top>=0 &&
                           r.getBoundingClientRect().bottom<=innerHeight).map(r=>Number(r.cells[5].textContent))""")
                assert set(range(start,stop+1,4)).issubset(visible)
                shot(f'output-{start:04x}-{stop:04x}')
                coverage.extend(range(start,stop+1,4))
            (dest/'screenshot-dom-check.json').write_text(json.dumps({'covered_addresses':coverage,
                'settings':result['settings'],'cycles':result['cycles'],'last_W':result['last_W'],
                'visual_review_pending':True},indent=2))
        finally:
            if ws:ws.close()
            proc.terminate()
            proc.wait(timeout=20)
