# Khôi phục script báo cáo DNY vào workbench Composio.
# Chạy trong COMPOSIO_REMOTE_WORKBENCH: exec(open('/mnt/files/restore.py').read())  hoặc dán nội dung file này vào.
import base64, os
os.makedirs('/mnt/files/dny', exist_ok=True)
for f in ['fetch.py','build.py','render.py','publish.py','daily.py','config.json','template.html']:
    r,e=run_composio_tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'dnymarketing1708-a11y','repo':'dny-cong-cu-do-luong','path':'scripts/dny-daily/'+f})
    if e: raise RuntimeError(f+': '+str(e))
    c=r['data']['content']
    open('/mnt/files/dny/'+f,'wb').write(base64.b64decode(c['content']))
print('Đã khôi phục', os.listdir('/mnt/files/dny'))
