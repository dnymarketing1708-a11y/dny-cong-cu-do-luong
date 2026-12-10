import re, json
R=RAW
def pct(a,b): return None if not b else round((a-b)/b*100,1)
def r1(x): return None if x is None else round(x,1)
def vn(x,dec=0):
    s=f"{x:,.{dec}f}"; return s.replace(',','§').replace('.',',').replace('§','.')
def path(u):
    p=re.sub(r'^https?://(www\.)?dny\.com\.vn','',u or '').split('?')[0].split('#')[0]
    return p or '/'
D={'updated':NOW.strftime('%H:%M %d/%m/%Y'),'periods':PER,'errors':ERR}
K={}
# --- Google Search
rows=sorted(R.get('gscDate',[]),key=lambda x:x['k'][0])
D['trend']=[{'date':x['k'][0],'clicks':int(x['c']),'impr':int(x['i'])} for x in rows]
def gagg(a,b):
    sel=[x for x in rows if a<=x['k'][0]<=b]
    c=sum(x['c'] for x in sel); i=sum(x['i'] for x in sel)
    return c,i,(sum(x['p']*x['i'] for x in sel)/i if i else None)
if rows:
    c,i,p=gagg(*PER['gsc']); c0,i0,p0=gagg(*PER['gscPrev'])
    K.update(clicks=int(c),clicksPrev=int(c0),clicksChg=pct(c,c0),impr=int(i),imprPrev=int(i0),imprChg=pct(i,i0),pos=r1(p),posChg=r1(p-p0) if p is not None and p0 is not None else None)
def idx(rs,f=lambda k:k):
    o={}
    for x in rs or []:
        k=f(x['k'][0]); d=o.setdefault(k,{'c':0,'i':0,'w':0.0})
        d['c']+=x['c']; d['i']+=x['i']; d['w']+=x['p']*x['i']
    for d in o.values(): d['p']=d['w']/d['i'] if d['i'] else None
    return o
Q=idx(R.get('gscQ')); Q0=idx(R.get('gscQPrev'))
# Trang nào đang xếp hạng cho từng từ khóa (query + page)
QP={}
for x in R.get('gscQP') or []:
    if len(x['k'])<2: continue
    d=QP.setdefault(x['k'][0],{}).setdefault(path(x['k'][1]),{'c':0,'i':0})
    d['c']+=x['c']; d['i']+=x['i']
def qtop(q):
    m=QP.get(q)
    if not m: return None,0
    tot=sum(v['i'] for v in m.values()) or 1
    srt=sorted(m.items(),key=lambda kv:-kv[1]['i'])
    return srt[0][0],sum(1 for u,v in srt if v['i']>=max(10,tot*0.1))
# Ý định tìm kiếm: Mua (bán hàng) / Thông tin / Thương hiệu
INFO=re.compile(r'(là gì|là sao|là j\b|như thế nào|thế nào|luật|cách |hướng dẫn|người mới|nghĩa là|tại sao|vì sao|lịch sử|kích thước|bao nhiêu)')
BUY=re.compile(r'(^|\s)(áo|quần|đồ|đồng phục|may|đặt|mẫu|vải|in|thiết kế|jersey|bộ|xưởng)(\s|$)')
def intent(q):
    if re.search(r'\bdny\b|đạt như ý',q): return 'Thương hiệu'
    if INFO.search(q) or not BUY.search(q): return 'Thông tin'
    return 'Mua'
CATP={c[2]:c[0] for c in CFG['cats']}
def page_buy(p): return p=='/' or p in CATP or p.startswith(('/mau-','/ao-','/quan-','/vai','/dong-phuc'))
qs=[]
for q,x in Q.items():
    c,i,p=x['c'],x['i'],x['p']; o=Q0.get(q); ctr=c/i*100 if i else 0
    cp=int(o['c']) if o else 0; pp=r1(o['p']) if o else None; lab=''
    if cp-c>=5: lab='Giảm mạnh'
    elif p and 11<=p<=20 and i>=30: lab='Sắp lên top'
    elif p and p<=10 and i>=100 and ctr<1.5: lab='CTR thấp'
    elif not o and i>=20: lab='Mới'
    tp,nc=qtop(q)
    qs.append([q,int(c),int(i),round(ctr,1),r1(p),cp,pp,lab,tp,nc,intent(q)])
for q,o in Q0.items():
    if q not in Q and o['c']>=5: qs.append([q,0,0,0.0,None,int(o['c']),r1(o['p']),'Giảm mạnh',None,0,intent(q)])
qs.sort(key=lambda r:(-r[2],-r[1])); D['queries']=[r for r in qs if r[2]>=10 or r[1] or r[5] or r[7]][:600]
P=idx(R.get('gscP'),path); P0=idx(R.get('gscPPrev'),path)
def vidx(rs):
    o={}
    for dv,mv in rs or []:
        k=path(dv[0]); o[k]=o.get(k,0)+mv[0]
    return o
V=vidx(R.get('gaViews')); V0=vidx(R.get('gaViewsPrev'))
pg=[]
for p in set(P)|{k for k,v in V.items() if v>=3}:
    x=P.get(p,{'c':0,'i':0,'p':None}); o=P0.get(p,{'c':0})
    pg.append([p,int(x['c']),int(x['i']),round(x['c']/x['i']*100,1) if x['i'] else 0.0,r1(x['p']),int(o['c']),int(V.get(p,0)),int(V0.get(p,0))])
pg.sort(key=lambda r:(-r[2],-r[6])); D['pages']=pg[:400]
cats=[]
for name,grp,p in CFG['cats']:
    x=P.get(p,{'c':0,'i':0,'p':None}); o=P0.get(p,{'c':0,'i':0})
    cats.append([name,grp,p,int(x['c']),int(o['c']),int(x['i']),int(o['i']),r1(x['p']),int(V.get(p,0)),int(V0.get(p,0))])
D['cats']=cats
# --- GA4
D['gaTrend']=[{'date':f"{d[0][:4]}-{d[0][4:6]}-{d[0][6:]}",'sessions':int(m[0]),'users':int(m[1])} for d,m in sorted(R.get('gaTrend',[]))]
if R.get('gaTot'):
    s,er=R['gaTot'][0][1]; s0,er0=(R.get('gaTotPrev') or [([],[0,0])])[0][1]
    K.update(sessions=int(s),sessionsPrev=int(s0),sessionsChg=pct(s,s0),engRate=r1(er*100),engRateChg=r1((er-er0)*100) if s0 else None)
CH={'Organic Search':'Tìm kiếm tự nhiên','Direct':'Truy cập trực tiếp','Organic Social':'Mạng xã hội (tự nhiên)','Referral':'Website giới thiệu','AI Assistant':'Trợ lý AI','Unassigned':'Chưa xác định','Paid Social':'Mạng xã hội (quảng cáo)','Paid Search':'Tìm kiếm trả phí','Email':'Email','Organic Video':'Video tự nhiên','Display':'Quảng cáo hiển thị','Cross-network':'Đa mạng','Organic Shopping':'Mua sắm tự nhiên','Paid Video':'Video trả phí','Paid Other':'Trả phí khác','SMS':'SMS','Mobile Push Notifications':'Thông báo đẩy','Affiliates':'Tiếp thị liên kết','Audio':'Âm thanh','Paid Shopping':'Mua sắm trả phí'}
c0={d[0]:m[0] for d,m in R.get('gaChanPrev',[])}
ch=[[CH.get(d[0],d[0]),int(m[0]),int(c0.get(d[0],0)),r1(m[1]*100)] for d,m in R.get('gaChan',[])]
ch+=[[CH.get(k,k),0,int(v),0.0] for k,v in c0.items() if k not in {d[0] for d,m in R.get('gaChan',[])}]
D['channels']=sorted(ch,key=lambda r:-r[1])
def ctype(u):
    u=(u or '').lower()
    if 'zalo' in u: return 'Zalo'
    if 'm.me/' in u or 'messenger.com' in u: return 'Messenger'
    if u.startswith('tel:'): return 'Gọi điện'
    if 'drive.google' in u: return 'Xem mẫu Google Drive'
    if 'facebook.com' in u or 'fb.com' in u or 'fb.me' in u: return 'Mở fanpage'
    return None
NAMES=['Zalo','Messenger','Gọi điện','Mở fanpage','Xem mẫu Google Drive']
def cagg(rs):
    o={n:0 for n in NAMES}
    for d,m in rs or []:
        t=ctype(d[0])
        if t: o[t]+=int(m[0])
    return o
ca=cagg(R.get('gaClick')); cb=cagg(R.get('gaClickPrev'))
D['contacts']=[[n,ca[n],cb[n]] for n in NAMES]
if 'gaClick' in R:
    t=sum(ca[n] for n in NAMES[:3]); t0=sum(cb[n] for n in NAMES[:3])
    K.update(contacts=t,contactsPrev=t0,contactsChg=pct(t,t0))
D['landing']=[[d[0],int(m[0]),r1(m[1]*100)] for d,m in sorted(R.get('gaLand',[]),key=lambda x:-x[1][0]) if d[0] not in ('(not set)','')][:15]
DV={'desktop':'Máy tính','mobile':'Điện thoại','tablet':'Máy tính bảng','smart tv':'TV'}
D['devices']=[[DV.get(d[0],d[0]),int(m[0])] for d,m in sorted(R.get('gaDev',[]),key=lambda x:-x[1][0])]
D['regions']=[[d[0],int(m[0])] for d,m in sorted(R.get('gaReg',[]),key=lambda x:-x[1][0]) if d[0]!='(not set)'][:10]
def isfb(s):
    s=(s or '').lower(); return 'facebook' in s or 'instagram' in s or s in ('fb','ig')
def sagg(rs):
    o={}
    for d,m in rs or []:
        if isfb(d[0]):
            k=(d[1],'' if d[2] in ('(not set)','(direct)','(organic)','(referral)') else d[2]); o[k]=o.get(k,0)+int(m[0])
    return o
fa=sagg(R.get('gaSrc')); fb0=sagg(R.get('gaSrcPrev'))
D['fbsrc']=sorted([[k[0],k[1],v,fb0.get(k,0)] for k,v in fa.items()]+[[k[0],k[1],0,v] for k,v in fb0.items() if k not in fa],key=lambda r:(-r[2],-r[3]))
if 'gaSrc' in R:
    a=sum(fa.values()); b=sum(fb0.values()); K.update(fbSess=a,fbSessPrev=b,fbSessChg=pct(a,b))
# --- Fanpage
ser={}
for n,et,v in (R.get('fbIns1') or [])+(R.get('fbIns2') or []):
    if dt.datetime.strptime(et,'%Y-%m-%dT%H:%M:%S%z')>NOW: continue
    d=(dt.date.fromisoformat(et[:10])-DAY).isoformat()
    ser.setdefault(d,{})[n]=v
days=sorted(d for d in ser if d<=ds(aE))[-90:]
D['fbTrend']=[{'date':d,'views':int(ser[d].get('page_media_view',0)),'eng':int(ser[d].get('page_post_engagements',0))} for d in days]
def fsum(m,a,b): return sum(ser[d].get(m,0) for d in days if a<=d<=b)
if days:
    for key,m in (('fbViews','page_media_view'),('fbEng','page_post_engagements'),('newFollows','page_daily_follows_unique')):
        a=fsum(m,*PER['ga']); b=fsum(m,*PER['gaPrev']); K[key]=int(a); K[key+'Prev']=int(b); K[key+'Chg']=pct(a,b)
if R.get('fbPage'): K['follows']=R['fbPage'].get('followers_count') or R['fbPage'].get('fan_count')
VN=ZoneInfo('Asia/Ho_Chi_Minh'); posts=[]
for p in R.get('fbPosts') or []:
    t=dt.datetime.strptime(p['created_time'],'%Y-%m-%dT%H:%M:%S%z').astimezone(VN).date()
    if t<aS: continue
    msg=(p.get('message') or p.get('story') or '(Không có nội dung)').strip()
    title=next((l.strip() for l in msg.split('\n') if l.strip()),msg)[:110]
    rc=((p.get('reactions') or {}).get('summary') or {}).get('total_count',0) or 0
    cm=((p.get('comments') or {}).get('summary') or {}).get('total_count',0) or 0
    sh=(p.get('shares') or {}).get('count',0) or 0
    posts.append([t.isoformat(),title,p.get('permalink_url') or '',rc,cm,sh,rc+cm+sh])
D['posts']=sorted(posts,key=lambda r:r[0],reverse=True)
# --- Ideas (xếp theo mức tác động; từ khóa bán hàng nặng ký hơn từ khóa thông tin)
def pname(p): return CATP.get(p,p) if p else '—'
def kws(rs,n=3): return ', '.join('“'+r[0]+'”' for r in rs[:n])+(f' +{len(rs)-n}' if len(rs)>n else '')
SPORT=[]
for _n,_g,_p in CFG['cats']:
    s=_n.lower()
    for pre in ('đồng phục ','quần và váy ','quần áo ','quần ','áo '):
        if s.startswith(pre): s=s[len(pre):]; break
    if len(s)>=3: SPORT.append((s,_p))
SPORT.sort(key=lambda x:-len(x[0]))
def qcat(q):
    return next((p for s,p in SPORT if s in q),None)
def target(q): return qcat(q[0]) or q[8]
def wrongpg(q):
    t=qcat(q[0])
    return f' Lưu ý: Google đang xếp hạng bằng {q[8]} chứ không phải danh mục {pname(t)}.' if t and q[8] and q[8]!=t else ''
cand=[]; used=set()
# 1. Từ khóa bán hàng tụt hạng (đang ở trang 1, tụt từ 1 bậc)
for q in D['queries']:
    if q[10]=='Mua' and q[2]>=100 and q[6] and q[6]<=10 and q[4] and q[4]-q[6]>=1:
        cand.append((q[2]*3,['SEO – tụt hạng',q[0],f'Từ khóa bán hàng bị tụt: xem trang nào vừa vượt lên, cập nhật nội dung và ảnh mẫu mới cho {pname(target(q))}, thêm feedback khách thật, gắn link nội bộ có chữ “{q[0]}” về trang này.'+wrongpg(q),f'Vị trí {vn(q[6],1)} → {vn(q[4],1)} · {vn(q[2])} hiển thị']))
        used.add(q[0])
# 2. Cụm "Sắp lên top", gộp theo trang nên xếp hạng
grp={}
for q in D['queries']:
    if q[7]=='Sắp lên top' and q[0] not in used: grp.setdefault(((target(q) if q[10]=='Mua' else q[8]) or q[0],q[10]=='Mua'),[]).append(q)
for (pg,buy),rs in grp.items():
    rs.sort(key=lambda r:-r[2]); imp=sum(r[2] for r in rs); used.update(r[0] for r in rs)
    if buy: act=f'Đẩy cụm {len(rs)} từ khóa lên trang 1 bằng MỘT trang ({pname(pg)}): đưa “{rs[0][0]}” vào tiêu đề/H1, viết đoạn nội dung bao các biến thể, gắn link nội bộ có chữ “{rs[0][0]}” từ trang chủ, trang sản phẩm và bài viết liên quan.'+wrongpg(rs[0])
    else: act='Bài thông tin sắp lên trang 1: mở bài bằng đoạn 40–60 chữ trả lời thẳng câu hỏi, thêm mục Hỏi đáp, cập nhật ngày; cuối bài gắn link sang danh mục áo liên quan.'
    cand.append((imp*(2 if buy else 0.5),['SEO – sắp lên top',pname(pg),act,kws(rs)+f' · vị trí {vn(rs[0][4],1)} · {vn(imp)} hiển thị']))
# 3. Từ khóa bán hàng bị chia cho nhiều trang, hoặc xếp hạng bằng trang sản phẩm thay vì danh mục
seen=set()
for q in sorted(D['queries'],key=lambda r:-r[2]):
    if q[10]!='Mua' or q[2]<100 or q[0] in used or not q[8]: continue
    t=qcat(q[0])
    if q[9]<2 and not (t and q[8]!=t): continue
    pages=sorted(QP[q[0]].items(),key=lambda kv:-kv[1]['i'])[:max(q[9],1)]
    main=t or next((u for u,_ in pages if u in CATP),pages[0][0])
    if main in seen: continue
    seen.add(main)
    rs=[r for r in D['queries'] if r[10]=='Mua' and r[2]>=30 and r[0] not in used and target(r)==main and r[8]!=main] if t else [q]
    act=(f'{q[9]} trang của DNY cùng chia lượt hiển thị nên kéo nhau xuống. ' if q[9]>=2 else '')+f'Chọn {pname(main)} làm trang chính cho “{q[0]}”: bớt dùng đúng cụm này ở tiêu đề/H1 các trang sản phẩm, từ mỗi trang sản phẩm gắn link “{q[0]}” về {pname(main)}.'
    cand.append((sum(r[2] for r in rs)*1.5,['SEO – trang tự cạnh tranh',q[0],act,'Đang xếp hạng: '+' · '.join(f'{u} ({vn(v["i"])})' for u,v in pages)+f' · vị trí {vn(q[4],1)}'+(f' · cùng cụm: {kws(rs[1:],2)}' if len(rs)>1 else '')]))
# 4. Trang ở trang 1 nhưng ít người bấm
for p in D['pages']:
    if p[4] and p[4]<=10 and p[2]>=500 and p[3]<1.5:
        if page_buy(p[0]): cand.append((p[2]*1.0,['SEO – CTR thấp',p[0],'Viết lại tiêu đề và mô tả meta hấp dẫn hơn (nêu “thiết kế theo yêu cầu”, in tên số, giá từ 180.000đ) để tăng tỉ lệ bấm.',f'{vn(p[2])} hiển thị · CTR {vn(p[3],1)}%']))
        else: cand.append((p[2]*0.3,['SEO – bài thông tin',p[0],'Google/AI Overviews đã trả lời sẵn nên ít người bấm. Đừng nhồi chữ bán hàng vào tiêu đề: viết đoạn trả lời ngắn ngay đầu bài để được AI trích dẫn tên DNY, thêm Hỏi đáp, và gắn link sang danh mục áo liên quan để có khách.',f'{vn(p[2])} hiển thị · CTR {vn(p[3],1)}%']))
# 5. Danh mục
for c in [c for c in cats if c[4]>=5 and c[3]<=c[4]*0.6]:
    cand.append(((c[4]-c[3])*60,['Danh mục',c[0],'Lượt nhấp giảm mạnh: kiểm tra vị trí từ khóa chính, cập nhật mẫu mới và nội dung trang.',f'{c[4]} → {c[3]} nhấp']))
for c in [c for c in cats if c[5]>=100 and c[5]>=c[6]*1.5]:
    cand.append(((c[5]-c[6])*1.0,['Danh mục',c[0],'Đang được Google hiển thị nhiều hơn: tranh thủ đăng bài fanpage cho nhóm này.',f'{vn(c[6])} → {vn(c[5])} hiển thị']))
cand.sort(key=lambda x:-x[0])
ideas=[r for _,r in cand[:9]]
top=sorted(posts,key=lambda r:-r[6])
if top and top[0][6]>0: ideas.append(['Fanpage',top[0][1],'Bài tương tác tốt nhất 28 ngày: làm tiếp nội dung cùng chủ đề/định dạng.',f'{vn(top[0][6])} tương tác'])
if K.get('fbViews') and K.get('fbSess') is not None and K['fbSess']/K['fbViews']<0.002:
    ideas.append(['Fanpage','Link về website','Rất ít người từ fanpage vào website: gắn link UTM vào mọi bài và bình luận ghim.',f"{vn(K['fbViews'])} lượt xem → {vn(K['fbSess'])} phiên"])
if K.get('contactsChg') is not None and K['contactsChg']<0:
    ideas.append(['Chuyển đổi','Nút Zalo/Messenger','Lượt bấm liên hệ giảm: kiểm tra nút Zalo nổi trên điện thoại, thêm CTA “Gửi logo – nhận mockup” ở trang danh mục.',f"{K['contactsPrev']} → {K['contacts']} lượt bấm"])
D['ideas']=ideas; D['k']=K
TOP=[{'title':p[1],'url':p[2],'date':p[0],'reactions':p[3],'comments':p[4],'shares':p[5],'total':p[6]} for p in top[:3]]
