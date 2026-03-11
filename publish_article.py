"""发布章节（含定时）：使用作者端客户端，item_id 随机，timer_time 为定时发布时间。"""

from author_chapter import FanqieAuthorChapterClient

client = FanqieAuthorChapterClient()

# 示例：发布一章，定时发布时间为 Unix 时间戳（如 1773215040 表示到该时间点发布）
resp = client.publish_article(
    book_id="",
    volume_id="",
    volume_name="第一卷：默认",
    title="第1章 灭门之夜",
    content="<p>江海大学东门外的「聚贤楼」，今晚格外热闹。</p><p><br></p><p>……</p>",
    timer_time="1773215040",  # 章节定时发布的时间（Unix 时间戳字符串）
)
print(resp)
