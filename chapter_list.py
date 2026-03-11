"""章节列表查询：使用作者端客户端统一请求与签名。"""

from author_chapter import FanqieAuthorChapterClient

# 可选：自定义 cookies/headers，不传则用 author_chapter 默认
client = FanqieAuthorChapterClient()

resp = client.get_chapter_list(
    book_id="",
    volume_id="",
    page_index=0,
    page_count=15,
    status="0",
)
print(resp)
