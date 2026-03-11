"""删除单条（章节/文章）：使用作者端客户端统一请求与签名。"""

from author_chapter import FanqieAuthorChapterClient

# 可选：自定义 cookies/headers，不传则用 author_chapter 默认
client = FanqieAuthorChapterClient()

resp = client.delete_item(
    book_id="",
    item_id="",
)
print(resp)
