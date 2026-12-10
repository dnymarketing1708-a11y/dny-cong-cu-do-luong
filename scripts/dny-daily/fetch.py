import json, datetime as dt, re
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
CFG=json.load(open('/mnt/files/dny/config.json'))
PROP=CFG['ga_property']; SITE=CFG['gsc_site']; PAGE=CFG['fb_page']
NOW=dt.datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')); TODAY=NOW.date()
DAY=dt.timedelta(1)
def ds(d): return d.isoformat()
gE=TODAY-3*DAY; gS=gE-27*DAY; gPE=gS-DAY; gPS=gPE-27*DAY
aE=TODAY-DAY; aS=aE-27*DAY; aPE=aS-DAY; aPS=aPE-27*DAY
PER={'gsc':[ds(gS),ds(gE)],'gscPrev':[ds(gPS),ds(gPE)],'ga':[ds(aS),ds(aE)],'gaPrev':[ds(aPS),ds(aPE)]}
ERR=[]
def _rows(o):
    if isinstance(o,dict):
        if isinstance(o.get('rows'),list): return o['rows']
        for v in o.values():
            r=_rows(v)
            if r is not None: return r
    return None
def call(slug,args,tries=2):
    last=None
    for i in range(tries):
        r,e=run_composio_tool(slug,args)
        if not e: return r
        last=e
    raise RuntimeError(str(last)[:220])
def gsc(dims,s,e,limit=5000):
    out=[];start=0
    while True:
        r=call('GOOGLE_SEARCH_CONSOLE_SEARCH_ANALYTICS_QUERY',{'site_url':SITE,'start_date':ds(s),'end_date':ds(e),'dimensions':dims,'row_limit':limit,'start_row':start})
        rows=_rows(r) or []; out+=rows
        if len(rows)<limit or start>=20000: break
        start+=limit
    return [{'k':x.get('keys') or [],'c':x.get('clicks') or 0,'i':x.get('impressions') or 0,'p':x.get('position') or 0} for x in out]
def ga(dims,mets,s,e,flt=None,limit=10000):
    a={'property':PROP,'dateRanges':[{'startDate':ds(s),'endDate':ds(e)}],'metrics':[{'name':m} for m in mets],'limit':limit}
    if dims: a['dimensions']=[{'name':d} for d in dims]
    if flt: a['dimensionFilter']=flt
    r=call('GOOGLE_ANALYTICS_RUN_REPORT',a)
    return [([v.get('value') for v in x.get('dimensionValues',[])],[float(v.get('value') or 0) for v in x.get('metricValues',[])]) for x in (_rows(r) or [])]
def fbdata(r):
    d=r.get('data',r) if isinstance(r,dict) else {}
    return d.get('data',[]) if isinstance(d,dict) else []
def fbins(s,e):
    r=call('FACEBOOK_GET_PAGE_INSIGHTS',{'page_id':PAGE,'metrics':'page_media_view,page_post_engagements,page_daily_follows_unique','period':'day','since':ds(s),'until':ds(e)})
    out=[]
    for m in fbdata(r):
        for v in m.get('values') or []:
            val=v.get('value'); val=sum(val.values()) if isinstance(val,dict) else (val or 0)
            out.append([m.get('name'),v.get('end_time'),val])
    return out
def fbposts():
    r=call('FACEBOOK_GET_PAGE_POSTS',{'page_id':PAGE,'limit':100,'since':ds(aS),'fields':'id,message,story,created_time,permalink_url,reactions.summary(true).limit(0),comments.summary(true).limit(0),shares'})
    return fbdata(r)
def fbpage():
    r=call('FACEBOOK_GET_PAGE_DETAILS',{'page_id':PAGE,'fields':'id,name,followers_count,fan_count'})
    return r.get('data',r)
HOST={'filter':{'fieldName':'hostName','inListFilter':{'values':['dny.com.vn','www.dny.com.vn']}}}
CLICK={'filter':{'fieldName':'eventName','stringFilter':{'matchType':'EXACT','value':'click'}}}
JOBS={
 'gscDate':('Search Console',lambda:gsc(['date'],gE-88*DAY,gE,1000)),
 'gscQ':('Search Console',lambda:gsc(['query'],gS,gE)),
 'gscQPrev':('Search Console',lambda:gsc(['query'],gPS,gPE)),
 'gscQP':('Search Console',lambda:gsc(['query','page'],gS,gE)),
 'gscP':('Search Console',lambda:gsc(['page'],gS,gE)),
 'gscPPrev':('Search Console',lambda:gsc(['page'],gPS,gPE)),
 'gaTrend':('GA4',lambda:ga(['date'],['sessions','totalUsers'],aE-89*DAY,aE)),
 'gaTot':('GA4',lambda:ga([],['sessions','engagementRate'],aS,aE)),
 'gaTotPrev':('GA4',lambda:ga([],['sessions','engagementRate'],aPS,aPE)),
 'gaChan':('GA4',lambda:ga(['sessionDefaultChannelGroup'],['sessions','engagementRate'],aS,aE)),
 'gaChanPrev':('GA4',lambda:ga(['sessionDefaultChannelGroup'],['sessions'],aPS,aPE)),
 'gaClick':('GA4',lambda:ga(['linkUrl'],['eventCount'],aS,aE,CLICK)),
 'gaClickPrev':('GA4',lambda:ga(['linkUrl'],['eventCount'],aPS,aPE,CLICK)),
 'gaLand':('GA4',lambda:ga(['landingPage'],['sessions','engagementRate'],aS,aE,None,100)),
 'gaDev':('GA4',lambda:ga(['deviceCategory'],['sessions'],aS,aE)),
 'gaReg':('GA4',lambda:ga(['region'],['sessions'],aS,aE,None,50)),
 'gaViews':('GA4',lambda:ga(['pagePath'],['screenPageViews'],aS,aE,HOST)),
 'gaViewsPrev':('GA4',lambda:ga(['pagePath'],['screenPageViews'],aPS,aPE,HOST)),
 'gaSrc':('GA4',lambda:ga(['sessionSource','sessionSourceMedium','sessionCampaignName'],['sessions'],aS,aE)),
 'gaSrcPrev':('GA4',lambda:ga(['sessionSource','sessionSourceMedium','sessionCampaignName'],['sessions'],aPS,aPE)),
 'fbIns1':('Fanpage',lambda:fbins(TODAY-100*DAY,TODAY-50*DAY)),
 'fbIns2':('Fanpage',lambda:fbins(TODAY-50*DAY,TODAY)),
 'fbPosts':('Fanpage',fbposts),
 'fbPage':('Fanpage',fbpage),
}
RAW={}
def _run(n):
    try: return n,JOBS[n][1](),None
    except Exception as ex: return n,None,str(ex)
with ThreadPoolExecutor(max_workers=12) as ex:
    for n,res,err in ex.map(_run,list(JOBS)):
        if err is None: RAW[n]=res
        else:
            src=JOBS[n][0]; msg=f'{src}: {err[:160]}'
            if not any(m.startswith(src+':') for m in ERR): ERR.append(msg)
json.dump({'RAW':RAW,'ERR':ERR,'PER':PER},open('/mnt/files/dny/raw.json','w'),ensure_ascii=False)
