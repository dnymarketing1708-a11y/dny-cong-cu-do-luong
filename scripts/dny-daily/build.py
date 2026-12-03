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
qs=[]
for q,x in Q.items():
    c,i,p=x['c'],x['i'],x['p']; o=Q0.get(q); ctr=c/i*100 if i else 0
    cp=int(o['c']) if o else 0; pp=r1(o['p']) if o else None; lab=''
    if cp-c>=5: lab='Giảm mạnh'
    elif p and 11<=p<=20 and i>=30: lab='Sắp lên top'
    elif p and p<=10 and i>=100 and ctr<1.5: lab='CTR thấp'
    elif not o and i>=20: lab='Mới'
    qs.append([q,int(c),int(i),round(ctr,1),r1(p),cp,pp,lab])
for q,o in Q0.items():
    if q not in Q and o['c']>=5: qs.append([q,0,0,0.0,None,int(o['c']),r1(o['p']),'Giảm mạnh'])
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
# --- Ideas
ideas=[]
for q in sorted([q for q in D['queries'] if q[7]=='Sắp lên top'],key=lambda r:-r[2])[:4]:
    ideas.append(['SEO',q[0],'Đẩy lên trang 1: đưa từ khóa vào tiêu đề/H1, viết thêm nội dung, gắn link nội bộ từ trang danh mục.',f'Vị trí {vn(q[4],1)} · {vn(q[2])} hiển thị'])
for p in sorted([p for p in D['pages'] if p[4] and p[4]<=10 and p[2]>=500 and p[3]<1.5],key=lambda r:-r[2])[:3]:
    ideas.append(['SEO',p[0],'Viết lại tiêu đề và mô tả meta hấp dẫn hơn (nêu “thiết kế theo yêu cầu”, in tên số) để tăng tỉ lệ bấm.',f'{vn(p[2])} hiển thị · CTR {vn(p[3],1)}%'])
for c in sorted([c for c in cats if c[4]>=5 and c[3]<=c[4]*0.6],key=lambda c:c[3]-c[4])[:3]:
    ideas.append(['Danh mục',c[0],'Lượt nhấp giảm mạnh: kiểm tra vị trí từ khóa chính, cập nhật mẫu mới và nội dung trang.',f'{c[4]} → {c[3]} nhấp'])
for c in sorted([c for c in cats if c[5]>=100 and c[5]>=c[6]*1.5],key=lambda c:-(c[5]-c[6]))[:2]:
    ideas.append(['Danh mục',c[0],'Đang được Google hiển thị nhiều hơn: tranh thủ đăng bài fanpage cho nhóm này.',f'{vn(c[6])} → {vn(c[5])} hiển thị'])
top=sorted(posts,key=lambda r:-r[6])
if top and top[0][6]>0: ideas.append(['Fanpage',top[0][1],'Bài tương tác tốt nhất 28 ngày: làm tiếp nội dung cùng chủ đề/định dạng.',f'{vn(top[0][6])} tương tác'])
if K.get('fbViews') and K.get('fbSess') is not None and K['fbSess']/K['fbViews']<0.002:
    ideas.append(['Fanpage','Link về website','Rất ít người từ fanpage vào website: gắn link UTM vào mọi bài và bình luận ghim.',f"{vn(K['fbViews'])} lượt xem → {vn(K['fbSess'])} phiên"])
if K.get('contactsChg') is not None and K['contactsChg']<0:
    ideas.append(['Chuyển đổi','Nút Zalo/Messenger','Lượt bấm liên hệ giảm: kiểm tra nút Zalo nổi trên điện thoại, thêm CTA “Gửi logo – nhận mockup” ở trang danh mục.',f"{K['contactsPrev']} → {K['contacts']} lượt bấm"])
D['ideas']=ideas; D['k']=K
TOP=[{'title':p[1],'url':p[2],'date':p[0],'reactions':p[3],'comments':p[4],'shares':p[5],'total':p[6]} for p in top[:3]]
