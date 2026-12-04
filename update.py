#!/usr/bin/env python3
"""抓取公开直播列表 -> 提取CCTV和卫视 -> 生成 candidates.m3u；
再逐个测试可播放性 -> 生成 live.m3u。用法: python3 update.py [--no-test]"""
import re, sys, time, collections, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
SOURCES=[
 "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/result.m3u",
 "https://raw.githubusercontent.com/Guovin/iptv-api/gd/output/ipv6/result.m3u",
 "https://raw.githubusercontent.com/Kimentanm/aptv/master/m3u/iptv.m3u",
 "https://raw.githubusercontent.com/suxuang/myIPTV/refs/heads/main/ipv6.m3u",
 "https://raw.githubusercontent.com/wwb521/live/refs/heads/main/tv.m3u",
 "https://raw.githubusercontent.com/fanmingming/live/main/tv/m3u/ipv6.m3u",
]
PER_CHANNEL=8     # candidates.m3u 每频道最多备选数
KEEP=2            # live.m3u 每频道保留的可用源数
TIMEOUT=6
UA={'User-Agent':'Mozilla/5.0'}
CC=['CCTV-%s'%i for i in '1 2 3 4 5 5+ 6 7 8 9 10 11 12 13 14 15 16 17'.split()]

def get(url,limit=None,timeout=TIMEOUT):
    with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=timeout) as r:
        return r.read(limit) if limit else r.read()
def parse(text):
    out=[];cur=None
    for line in text.splitlines():
        line=line.strip()
        if line.startswith('#EXTINF'): cur=line.rsplit(',',1)[-1].strip()
        elif line.startswith('http') and cur: out.append((cur,line.split('$')[0])); cur=None
    return out
def norm(n):
    n=re.sub(r'[\s　]','',n); n=re.sub(r'(HD|高清|超清|4K|1080[pP]?|\(.*?\)|\[.*?\])','',n)
    m=re.match(r'CCTV-?(\d+\+?)',n,re.I)
    if m:
        k='CCTV-'+m.group(1); return k if k in CC else None
    if n.endswith('卫视') and len(n)<=7: return n
def rank(u):
    h=re.sub(r'^https?://','',u).split('/')[0]
    if re.search(r'(nmtv\.cn|cztv\.com|hebtv\.com|kwimgs\.com|cctv\.com|cgtn\.com)',h): return 0
    return 1 if u.startswith('https') else 2
def build_candidates():
    items=collections.defaultdict(list)
    for s in SOURCES:
        try: pairs=parse(get(s,5_000_000,30).decode('utf-8','ignore'))
        except Exception as e: print('源获取失败',s,e); continue
        for n,u in pairs:
            k=norm(n)
            # 去掉仅限中国移动内网的地址、以及标注可疑的赛事信号
            if not k or '[2409:8087' in u or 'chinamobile' in u or 'hebtv.com/jishi' in u: continue
            if u not in items[k]: items[k].append(u)
    keys=[k for k in CC if k in items]+sorted(k for k in items if k not in CC)
    return [(k,'央视频道' if k in CC else '卫视频道',sorted(items[k],key=rank)[:PER_CHANNEL]) for k in keys]
def test(url):
    try:
        t0=time.time(); base=url
        for _ in range(3):
            txt=get(base,300000).decode('utf-8','ignore')
            if '#EXTM3U' not in txt: return None
            ls=[l.strip() for l in txt.splitlines() if l.strip() and not l.startswith('#')]
            if not ls: return None
            nxt=urllib.parse.urljoin(base,ls[0])
            if '#EXT-X-STREAM-INF' in txt: base=nxt; continue
            d=get(nxt,400000); dt=time.time()-t0
            return len(d)/max(dt,0.01)/1024 if len(d)>=50000 else None
    except Exception: return None
def write(path,rows):
    L=['#EXTM3U']
    for k,g,u in rows: L+=[f'#EXTINF:-1 tvg-name="{k}" group-title="{g}",{k}',u]
    open(path,'w',encoding='utf-8').write('\n'.join(L)+'\n')
def main():
    chans=build_candidates()
    write('candidates.m3u',[(k,g,u) for k,g,us in chans for u in us])
    print('候选频道',len(chans))
    if '--no-test' in sys.argv: return
    flat=[(k,g,u) for k,g,us in chans for u in us]
    with ThreadPoolExecutor(32) as ex: res=list(ex.map(lambda r:test(r[2]),flat))
    best=collections.defaultdict(list)
    for r,s in zip(flat,res):
        if s: best[(r[0],r[1])].append((s,r[2]))
    rows=[]
    for k,g,_ in chans:
        for s,u in sorted(best.get((k,g),[]),reverse=True)[:KEEP]: rows.append((k,g,u))
    write('live.m3u',rows)
    print('可用频道',len(best),'条目',len(rows))
if __name__=='__main__': main()
