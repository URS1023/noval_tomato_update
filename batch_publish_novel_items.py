"""从 novel_items 批量发布：先查接口已发布章节，再只补充发布未发布的章节。"""

from author_chapter import FanqieAuthorChapterClient

client = FanqieAuthorChapterClient()

# 书籍与卷信息（按你的实际填写）
BOOK_ID = ""
VOLUME_ID = ""
VOLUME_NAME = "第一卷：默认"

# 补充发布：先拉取已发布列表，只发布本地有但线上没有的章节；新章定时间隔（秒）
result = client.publish_from_novel_items_supplement(
    book_id=BOOK_ID,
    volume_id=VOLUME_ID,
    volume_name=VOLUME_NAME,
    items_dir="novel_items",
    interval_seconds=60,
    publish_interval=1.0,
)

print("已发布（本次）:", len(result["published"]))
for r in result["published"]:
    code = r["resp"].get("code") if r.get("resp") else -1
    print("  ", r["file"], r["title"], "-> code=%s" % code)

print("已跳过（线上已有）:", len(result["skipped"]))
for r in result["skipped"]:
    print("  ", r["file"], "第%d章" % r["chapter_num"])

if result["errors"]:
    print("错误:", len(result["errors"]))
    for e in result["errors"]:
        print("  ", e)
