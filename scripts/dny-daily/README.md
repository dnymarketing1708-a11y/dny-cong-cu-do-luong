# Script báo cáo sáng DNY SPORT (bản sao lưu)

Bản sao các file chạy trong workbench Composio tại `/mnt/files/dny/`. Việc tự động "Báo cáo sáng DNY SPORT" (8:41 mỗi ngày) chạy:

```
exec(open('/mnt/files/dny/daily.py').read())
```

Thứ tự: `fetch.py` (lấy GA4, Search Console, Fanpage) → `build.py` (tính chỉ số, gợi ý việc nên làm) → `render.py` (ghép số liệu vào `template.html`) → `publish.py` (commit `DNY-Cong-cu-do-luong.html`). Dòng cuối in JSON tóm tắt.

`config.json`: property GA4, site Search Console, ID fanpage, repo và danh sách 34 danh mục.

## Nếu thư mục `/mnt/files/dny/` bị mất

Mở COMPOSIO_REMOTE_WORKBENCH và dán nội dung `restore.py` để tải lại các file từ thư mục này, rồi chạy lại lệnh ở trên.

Lưu ý: khi sửa script trong workbench, nhớ cập nhật lại bản sao ở đây.
