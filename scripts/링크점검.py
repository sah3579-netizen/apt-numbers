"""블로그 폴더 광고 링크 점검 (Aside 10:17 발행 전).
사용: python3 scripts/링크점검.py <저장소/blog> [YYYY-MM-DD 부터]
"""
import re, sys, pathlib, datetime
CPC = {"12543360", "12543361", "12543362", "12543403"}   # links/애드릭스-CPC.md
blog = pathlib.Path(sys.argv[1]); since = sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat()
bad = 0
for d in sorted(p for p in blog.iterdir() if p.is_dir() and p.name[:10] >= since):
    b = (d / "본문.md").read_text(encoding="utf-8"); s = (d / "설정.txt").read_text(encoding="utf-8")
    ids = re.findall(r"appu\.kr/\?i=(\d+)", b); msg = []
    for ln in b.splitlines():
        if re.search(r"(?<!\()https?://\S+", ln) and "](http" not in ln: msg.append("맨 주소: " + ln[:40])
        for m in re.finditer(r"\[[^\]]+\]\(https?://[^)]+\)", ln):
            if ln[m.end():].strip(): msg.append("줄 중간 링크: " + ln[:40])
    if ids:
        if "수수료" not in b.splitlines()[0]: msg.append("첫 줄 표시 문구 없음")
        for i in ids:
            if i not in CPC: msg.append(f"CPC 아닌 링크 {i}")
        if "가격대별 단지" in s: msg.append("숫자 글에 광고 링크")
    print(("X " if msg else "O ") + d.name + (" | " + "; ".join(msg) if msg else f" | 광고 {len(ids)}개"))
    bad += bool(msg)
sys.exit(1 if bad else 0)
