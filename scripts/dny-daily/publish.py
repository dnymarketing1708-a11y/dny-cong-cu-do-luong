r,e=run_composio_tool('GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS',{'owner':CFG['gh_owner'],'repo':CFG['gh_repo'],'path':CFG['gh_path'],'branch':'main','content':OUT,'message':'Cập nhật số liệu '+D['updated']})
if e: raise RuntimeError('GitHub: '+str(e)[:200])
PUBLISHED=NOW.strftime('%H:%M %d/%m/%Y')
