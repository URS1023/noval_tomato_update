from author_chapter import FanqieAuthorChapterClient

client = FanqieAuthorChapterClient()
# 删除整本书全部章节
r = client.delete_all_chapters(book_id="")
print(r)  # {"deleted": 100, "failed": 0, "errors": []}

# 只删某卷，且每删一条等 1 秒
r = client.delete_all_chapters(
    book_id="",
    volume_id="",
    interval=0,
)
print(r)