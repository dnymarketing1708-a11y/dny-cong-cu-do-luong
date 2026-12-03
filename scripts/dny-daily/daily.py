import json
ERR=[]; PUBLISHED=None; STEP_ERR=None; D={}; TOP=[]
for _f in ['fetch','build','render','publish']:
    try:
        exec(open('/mnt/files/dny/'+_f+'.py',encoding='utf-8').read(),globals())
    except Exception as _ex:
        STEP_ERR=f'{_f}.py: {_ex}'[:300]; break
_errs=list(ERR)+([STEP_ERR] if STEP_ERR else [])
print(json.dumps({'updated':D.get('updated'),'published':PUBLISHED,'errors':_errs,'k':D.get('k'),'ideas':D.get('ideas'),'channels':D.get('channels'),'contacts':D.get('contacts'),'topPosts':TOP},ensure_ascii=False))
