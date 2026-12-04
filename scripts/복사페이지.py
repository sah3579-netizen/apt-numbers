import sys,re,base64,html,pathlib,os
TITLE=os.environ.get('PAGE_TITLE','숫자로 보는 아파트')
PSTART=int(os.environ.get('PNUM_START','1'))  # 글 번호 시작 (p001부터)
IMGDIR=os.environ.get('SAVE_IMGS')  # 주면 사진을 pNNN_KK.png 이름으로 여기에 저장
posts=[pathlib.Path(p) for p in sys.argv[2:]]; out=pathlib.Path(sys.argv[1])
def md2html(md,d,i):
    L=md.split('\n');o=[];q=[];k=[0]
    def inline(s): s=html.escape(s); s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s); s=re.sub(r'(https?://[^\s<]+)',r'<a href="\1">\1</a>',s); return s
    def flush():
        if q: o.append('<blockquote style="border-left:4px solid #1f4e5a;background:#f2f5f6;margin:12px 0;padding:10px 14px">'+'<br>'.join(inline(x) for x in q)+'</blockquote>'); q.clear()
    for l in L:
        if l.startswith('> '): q.append(l[2:]); continue
        flush()
        m=re.match(r'!\[\]\((.+)\)',l)
        if m:
            k[0]+=1; nm=f"p{PSTART+i:03d}_{k[0]:02d}.png"; raw=(d/m.group(1)).read_bytes()
            if IMGDIR: pathlib.Path(IMGDIR).mkdir(parents=True,exist_ok=True); (pathlib.Path(IMGDIR)/nm).write_bytes(raw)
            b=base64.b64encode(raw).decode()
            o.append(f'<div class="img"><img src="data:image/png;base64,{b}" style="max-width:100%"><div class="cap">사진 {nm} <a class="dl" download="{nm}" href="data:image/png;base64,{b}">[사진 저장]</a></div></div>')
        elif l.startswith('## '): o.append(f'<h3>{inline(l[3:])}</h3>')
        elif l.strip()=='―': o.append('<hr>')
        elif l.strip()=='' : o.append('<p><br></p>')
        else: o.append(f'<p>{inline(l)}</p>')
    flush(); return '\n'.join(o)
sec=[]
for i,d in enumerate(posts):
    t=(d/'제목.txt').read_text(encoding='utf-8').strip(); tags=(d/'태그.txt').read_text(encoding='utf-8').strip(); st=(d/'설정.txt').read_text(encoding='utf-8')
    body=md2html((d/'본문.md').read_text(encoding='utf-8'),d,i)
    cat=re.search(r'카테고리: (.+)',st).group(1); tm=re.search(r'발행 시간: (.+)',st).group(1)
    sec.append(f'''<section><h2>p{PSTART+i:03d} · {html.escape(t)}</h2><div class="meta">카테고리: {cat} · 원래 발행 시간: {tm} · 폴더: {d.name}</div>
<div class="row"><button onclick="cp('t{i}',1)">제목 복사</button><span id="t{i}">{html.escape(t)}</span></div>
<div class="row"><button onclick="cp('g{i}',1)">태그 복사</button><span id="g{i}">{html.escape(' '.join('#'+x for x in tags.split(',')))}</span></div>
<button class="big" onclick="cp('b{i}')">본문 전체 복사 (사진 포함)</button><div class="body" id="b{i}">{body}</div></section>''')
page=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE} 복사 페이지</title>
<style>body{{font-family:'Noto Sans KR',sans-serif;max-width:760px;margin:auto;padding:16px;color:#1d2a30}}section{{border:1px solid #d6dee1;border-radius:12px;padding:16px;margin:20px 0}}h2{{color:#1f4e5a;font-size:20px}}.meta{{color:#6b7378;font-size:13px}}.row{{margin:8px 0;font-size:14px}}button{{background:#1f4e5a;color:#fff;border:0;border-radius:8px;padding:8px 12px;margin-right:8px;font-size:14px}}.big{{width:100%;padding:12px;margin:10px 0;background:#f2b84b;color:#1f4e5a;font-weight:700}}.body{{border-top:1px dashed #ccc;padding-top:8px;font-size:16px}}.cap{{font-size:12px;color:#888}}#toast{{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:#333;color:#fff;padding:8px 14px;border-radius:8px;display:none}}</style></head><body>
<h1 style="font-size:22px">{TITLE} — 복사 페이지</h1><button class="big" onclick="allpics()">사진 전부 받기</button><p style="font-size:14px;color:#555">순서: 제목 복사 → 네이버 글쓰기에 붙여넣기 → 본문 전체 복사 → 붙여넣기 → 사진이 안 들어가면 [사진 저장] 후 그 자리에 올리기 → 태그 복사 → 카테고리 고르고 발행. 맨 끝 '―' 아래 소개 두 줄은 글자 크기 15.</p>
{"".join(sec)}<div id="toast">복사했어요</div>
<script>function cp(id,plain){{const el=document.getElementById(id);let ok=false;
const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);
try{{ok=document.execCommand('copy')}}catch(e){{}}
if(!ok&&navigator.clipboard){{(plain?navigator.clipboard.writeText(el.innerText):navigator.clipboard.write([new ClipboardItem({{'text/html':new Blob([el.innerHTML],{{type:'text/html'}}),'text/plain':new Blob([el.innerText],{{type:'text/plain'}})}})]))
 .then(()=>toast('복사했어요')).catch(()=>toast('자동 복사가 막혔어요. 선택된 글을 길게 눌러 복사하세요'));return}}
toast(ok?'복사했어요':'선택된 글을 길게 눌러 복사하세요')}}
function allpics(){{const a=[...document.querySelectorAll('a.dl')];a.forEach((x,k)=>setTimeout(()=>x.click(),k*400));toast('사진 '+a.length+'장 받는 중')}}
function toast(m){{const T=document.getElementById('toast');T.textContent=m;T.style.display='block';setTimeout(()=>T.style.display='none',2500)}}</script></body></html>'''
out.write_text(page,encoding='utf-8'); print(out, out.stat().st_size)
