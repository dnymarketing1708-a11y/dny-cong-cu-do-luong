tpl=open('/mnt/files/dny/template.html',encoding='utf-8').read()
OUT=tpl.replace('__DATA__',json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),1)
open('/mnt/files/dny/DNY-Cong-cu-do-luong.html','w',encoding='utf-8').write(OUT)
