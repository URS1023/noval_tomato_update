# 番茄小说作者端工具 (noval_tomato_update)

基于番茄小说 (fanqienovel) 作者端接口的本地工具：签名请求、章节列表、发布/删除章节，以及从 `novel_items` 目录批量补充发布。

## 依赖

- **Python**：`requests`
- **Node.js**：用于生成 `a_bogus` 参数  
  - 安装：`npm install @moonr/abogus`  
  - 需存在同目录下的 `generate_abogus.js`

## 项目结构

| 文件 / 目录 | 说明 |
|-------------|------|
| `sign.py` | 签名模块：生成 msToken、a_bogus，构建带签名 URL |
| `author_chapter.py` | 作者端客户端：章节列表、删除、发布、批量发布/补充发布 |
| `crawler.py` | 爬虫/统计：书籍列表、账号信息、书籍统计等（使用 sign） |
| `chapter_list.py` | 示例：查询某书某卷的章节列表 |
| `delete_item.py` | 示例：删除单条章节 |
| `delete_all_chapter.py` | 示例：删除本书全部章节 |
| `publish_article.py` | 示例：发布单章（含定时，item_id 随机） |
| `batch_publish_novel_items.py` | **推荐**：从 `novel_items` 先查已发布再补充发布 |
| `novel_items/` | 存放章节 `.md` 文件，首行为标题，其余为正文 |

## 使用方式

### 1. 配置 Cookie / 请求头

在 `author_chapter.py` 中可修改 `DEFAULT_COOKIES`、`DEFAULT_HEADERS`，或在代码里构造 `FanqieAuthorChapterClient(cookies=..., headers=...)`。Cookie 需为有效登录态。

### 2. 查询章节列表

```python
from author_chapter import FanqieAuthorChapterClient

client = FanqieAuthorChapterClient()
resp = client.get_chapter_list(book_id="...", volume_id="...")
# resp["data"]["item_list"] 为章节列表
```

或直接运行：`python chapter_list.py`（需在脚本内填好 book_id、volume_id）。

### 3. 删除章节

- 单条：`client.delete_item(book_id="...", item_id="...")`
- 全书章节：`client.delete_all_chapters(book_id="...")`  
或运行 `python delete_all_chapter.py`。

### 4. 发布单章

```python
client.publish_article(
    book_id="...",
    volume_id="...",
    volume_name="第一卷：默认",
    title="第1章 标题",
    content="<p>正文 HTML</p>",
    timer_time="1773215040",  # 定时发布时间，Unix 时间戳字符串
)
```

或运行 `python publish_article.py` 并按需改参数。

### 5. 从 novel_items 批量补充发布（推荐）

- 章节文件：放在 `novel_items/` 下，如 `第0001章.md`、`第0002章.md`。
- 每篇 **首行** 为标题（如 `# 第1章 灭门之夜`），**其余** 为正文（纯文本，会自动转成简单 HTML）。
- 运行前在 `batch_publish_novel_items.py` 中填写 `BOOK_ID`、`VOLUME_ID`、`VOLUME_NAME`。
- 执行：`python batch_publish_novel_items.py`。

逻辑：先请求接口获取当前已发布章节（按「第X章」解析章节号），再只发布本地有、线上没有的章节；已存在的会跳过并打印「已跳过」。

## 接口与数据说明

- **章节列表**：`GET /api/author/chapter/chapter_list/v1`，返回 `data.item_list`，每项含 `item_id`、`title`、`volume_id`、`timer_time` 等。
- **删除章节**：`POST /api/author/delete_article/v1`，body 中传 `book_id`、`item_id`。
- **发布章节**：`POST /api/author/publish_article/v0/`，body 中传 `book_id`、`volume_id`、`volume_name`、`title`、`content`、`timer_time` 等；`item_id` 在客户端随机生成。

所有请求均通过 `sign.build_signed_url` 生成带 msToken、a_bogus 的 URL 或查询串，不依赖 Session，每次独立发请求。
