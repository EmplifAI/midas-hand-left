#!/usr/bin/env python3
"""手順書を1ファイルのHTMLにまとめる / Build the single-file 3D guides.
    npm install --prefix /tmp/e esbuild && ESBUILD=/tmp/e/node_modules/.bin/esbuild python3 build.py
出力 / output: ../assembly_ja.html, ../assembly_en.html"""
import json,os,re,subprocess,pathlib,numpy as np,steps,text
H=pathlib.Path(__file__).resolve().parent;E=os.environ.get('ESBUILD','esbuild')
subprocess.run([E,'main.js','--bundle','--minify','--format=iife','--charset=utf8','--legal-comments=none','--alias:three=./lib/three.module.js','--outfile=bundle.js','--log-level=warning'],check=True,cwd=H)
JS=(H/'bundle.js').read_text().replace('</script','<\\/script');(H/'bundle.js').unlink();CSS=(H/'style.css').read_text();M=json.loads((H/'model.json').read_text())
def fix(o):
    if isinstance(o,dict): return {(int(k) if re.fullmatch(r'\d+',k) else k):fix(v) for k,v in o.items()}
    if isinstance(o,list) and len(o)==3 and all(isinstance(x,float) for x in o): return np.array(o)
    return [fix(x) for x in o] if isinstance(o,list) else o
def view(v): v=np.array(v,float);v/=np.linalg.norm(v);return float(np.degrees(np.arctan2(v[1],v[0]))),float(np.degrees(np.arcsin(v[2])))
def J(o): return o.tolist() if isinstance(o,np.ndarray) else o.item()
for lang in('ja','en'):
    U=text.UI[lang];C=fix(M['C']);C['view']=view;C.update({k:v(M['count']) for k,v in text.PAGES[lang].items()})
    ch,sc,_=steps.make(C)
    if lang=='en':
        miss=set();tr=lambda s:text.tr(s,miss)
        ch=[tr(c) for c in ch]
        for s in sc:
            for k in('t','d','w'):
                if s.get(k): s[k]=tr(s[k])
            if s.get('ck'): s['ck']=[tr(x) for x in s['ck']]
        if miss: print('未翻訳',len(miss));print('\n'.join(sorted(miss)));raise SystemExit(1)
    js=JS
    for a,b in U.get('js',{}).items(): assert a in js,a;js=js.replace(a,b)
    d=json.dumps(dict(title=U['title'],mesh=M['mesh'],inst=M['inst'],ch=ch,sc=sc),ensure_ascii=False,default=J,separators=(',',':')).replace('</','<\\/')
    L=''.join(f'<div><b style="background:{c}"></b>{t}</div>' for c,t in zip(('#7fa9e8','#a884dd','#ff7a1f'),U['legend']))
    (H.parent/f'assembly_{lang}.html').write_text(f'''<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{U['title']}</title><style>{CSS}</style>
<div id="app"><div id="stage"><div id="legend">{L}</div><div id="page"></div><div id="hint">{U['hint']}</div></div><div id="side"><div id="top"><b>{U['title']}</b><button id="menuall">{U['all']}</button></div><div id="toc"></div><div id="txt"><div id="n"></div><h1 id="t"></h1><p id="d"></p><p id="w"></p><div id="ck"></div></div><div id="nav"><div id="cnt"></div><div id="dots"></div><div class="b"><button id="prev">{U['prev']}</button><button id="next">{U['next']}</button></div><button id="again">{U['again']}</button></div></div></div>
<div id="all"><button id="back">{U['back']}</button><div id="allb"></div><p>{U['credit']}</p></div><script>window.GUIDE={d}</script><script>{JS if lang=='ja' else js}</script></html>''')
    print(lang,len(sc),'screens',(H.parent/f'assembly_{lang}.html').stat().st_size//1024,'KB')
