"""
番茄小说 作者端-章节/删除 接口客户端
共用 cookies、headers、签名请求，提供章节列表查询与删除单条。
依赖: requests, sign
"""

import os
import re
import random
import time
import requests

from sign import build_signed_url

# 从标题或文件名中匹配章节号，如 "第1章"、"第14章"、"第0001章.md"
_CHAPTER_NUM_RE = re.compile(r"第\s*0*(\d+)\s*章")

# 默认常量（与 crawler 一致，便于复用）
AID = 2503
APP_NAME = "muye_novel"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
)

# 默认 cookies/headers（从 chapter_list / delete_item 抽取的公共部分，可被 __init__ 覆盖）
DEFAULT_COOKIES = {
}

DEFAULT_HEADERS = {

    "user-agent": USER_AGENT,
}


class FanqieAuthorChapterClient:
    """番茄小说作者端：章节列表查询、章节/条目删除。每次请求独立，不使用 Session。"""

    BASE_URL = "https://fanqienovel.com"

    def __init__(self, cookies=None, headers=None):
        self.cookies = dict(cookies if cookies is not None else DEFAULT_COOKIES)
        self.headers = dict(headers if headers is not None else DEFAULT_HEADERS)
        self.user_agent = self.headers.get("user-agent") or USER_AGENT

    def _request(self, method, endpoint, params=None, data=None, extra_headers=None):
        """
        发送带签名的请求（每次新建 request，不用 Session）。GET 时 params 参与签名并放在 URL；POST 时仅对查询串签名，data 作为 body。
        """
        base_url = f"{self.BASE_URL}{endpoint}"
        params = dict(params) if params else {}
        full_url, _ = build_signed_url(base_url, params, self.user_agent, AID)
        headers = dict(self.headers)
        if extra_headers:
            headers.update(extra_headers)
        if method.upper() == "GET":
            resp = requests.get(full_url, cookies=self.cookies, headers=headers, timeout=15)
        else:
            resp = requests.post(full_url, cookies=self.cookies, headers=headers, data=data, timeout=15)
        try:
            return resp.json()
        except Exception:
            return {
                "code": -1,
                "message": f"HTTP {resp.status_code}, body: {resp.text[:200] if resp.text else '(empty)'}",
            }

    def get_chapter_list(
        self,
        book_id,
        volume_id="",
        page_index=0,
        page_count=15,
        status="0",
        must_have_correction_feedback="0",
        need_correction_feedback_num="1",
        sort="",
    ):
        """查询章节列表。GET /api/author/chapter/chapter_list/v1"""
        params = {
            "aid": AID,
            "app_name": APP_NAME,
            "book_id": str(book_id),
            "page_index": str(page_index),
            "page_count": str(page_count),
            "status": status,
            "must_have_correction_feedback": must_have_correction_feedback,
            "need_correction_feedback_num": need_correction_feedback_num,
            "sort": sort,
            "volume_id": str(volume_id) if volume_id else "",
        }
        return self._request("GET", "/api/author/chapter/chapter_list/v1", params=params)

    def delete_item(self, book_id, item_id):
        """删除单条（章节/文章）。POST /api/author/delete_article/v1"""
        data = {
            "aid": AID,
            "app_name": APP_NAME,
            "book_id": str(book_id),
            "item_id": str(item_id),
        }
        extra = {
            "content-type": "application/x-www-form-urlencoded;charset=UTF-8",
            "origin": "https://fanqienovel.com",
            "x-secsdk-csrf-token": "0001000000015c6e12a6af6fbe68d1314c9ea0a7a99576063535b5918b5e23a5fbb7399ee9bd189bb61d80e6a66a",
        }
        return self._request(
            "POST",
            "/api/author/delete_article/v1",
            params={},
            data=data,
            extra_headers=extra,
        )

    def publish_article(
        self,
        book_id,
        volume_id,
        volume_name,
        title,
        content,
        timer_time,
        *,
        timer_status="1",
        need_pay="0",
        publish_status="1",
        device_platform="pc",
        speak_type="0",
        use_ai="2",
        timer_chapter_preview="[]",
        has_chapter_ad="false",
        chapter_ad_types="",
        x_secsdk_csrf_token=None,
    ):
        """
        发布章节（含定时发布）。item_id 随机生成，timer_time 为章节定时发布时间（Unix 时间戳，字符串）。

        Args:
            book_id: 书籍 ID
            volume_id: 卷 ID
            volume_name: 卷名
            title: 章节标题
            content: 正文 HTML
            timer_time: 定时发布时间，Unix 时间戳字符串（如 "1773215040"）
            其余为可选字段，默认与接口一致。
        """
        item_id = str(random.randint(10**18, 10**19 - 1))
        data = {
            "aid": AID,
            "app_name": APP_NAME,
            "item_id": item_id,
            "book_id": str(book_id),
            "content": content,
            "timer_status": timer_status,
            "need_pay": need_pay,
            "volume_name": volume_name,
            "volume_id": str(volume_id),
            "title": title,
            "timer_time": str(timer_time),
            "publish_status": publish_status,
            "device_platform": device_platform,
            "speak_type": speak_type,
            "use_ai": use_ai,
            "timer_chapter_preview": timer_chapter_preview,
            "has_chapter_ad": has_chapter_ad,
            "chapter_ad_types": chapter_ad_types,
        }
        extra = {
            "content-type": "application/x-www-form-urlencoded;charset=UTF-8",
            "origin": "https://fanqienovel.com",
            "referer": f"https://fanqienovel.com/main/writer/{book_id}/publish/{item_id}?enter_from=newchapter_1",
            "x-secsdk-csrf-token": x_secsdk_csrf_token or "0001000000015c6e12a6af6fbe68d1314c9ea0a7a99576063535b5918b5e23a5fbb7399ee9bd189bb61d80e6a66a",
        }
        return self._request(
            "POST",
            "/api/author/publish_article/v0/",
            params={},
            data=data,
            extra_headers=extra,
        )

    def publish_from_novel_items(
        self,
        book_id,
        volume_id,
        volume_name,
        items_dir="novel_items",
        timer_time_start=None,
        interval_seconds=0,
        publish_interval=1.0,
    ):
        """
        从 novel_items 目录批量发布：按 .md 文件名排序，每篇首行为标题，正文转 HTML 后发布。

        Args:
            book_id: 书籍 ID
            volume_id: 卷 ID
            volume_name: 卷名
            items_dir: 存放 .md 的目录，默认 "novel_items"
            timer_time_start: 第一章定时发布时间（Unix 时间戳）；None 则用当前时间+3600
            interval_seconds: 每章间隔秒数，用于递增 timer_time
            publish_interval: 每次请求后休眠秒数，减轻限流

        Returns:
            list: 每章发布结果 [{ "file", "title", "timer_time", "resp" }, ...]
        """
        base = os.path.dirname(os.path.abspath(__file__))
        dir_path = os.path.join(base, items_dir)
        if not os.path.isdir(dir_path):
            return []
        files = sorted([f for f in os.listdir(dir_path) if f.endswith(".md")])
        if not files:
            return []
        now = int(time.time())
        start_ts = int(timer_time_start) if timer_time_start is not None else now + 3600
        results = []
        for i, filename in enumerate(files):
            filepath = os.path.join(dir_path, filename)
            try:
                raw = open(filepath, "r", encoding="utf-8").read()
            except Exception:
                results.append({"file": filename, "title": None, "timer_time": None, "resp": None, "error": "read_fail"})
                continue
            lines = raw.strip().split("\n", 1)
            title = lines[0].strip().lstrip("#").strip() if lines else filename.replace(".md", "")
            body = lines[1].strip() if len(lines) > 1 else ""
            content_html = _text_to_html(body)
            timer_time = str(start_ts + i * interval_seconds)
            resp = self.publish_article(
                book_id=book_id,
                volume_id=volume_id,
                volume_name=volume_name,
                title=title,
                content=content_html,
                timer_time=timer_time,
            )
            results.append({"file": filename, "title": title, "timer_time": timer_time, "resp": resp})
            if publish_interval > 0:
                time.sleep(publish_interval)
        return results

    def get_published_chapter_numbers(self, book_id, volume_id="", page_count=50):
        """
        查询本书（或本卷）已发布章节的章节号集合。章节号从 item_list 中每条的 title 用「第X章」解析。

        Returns:
            set: 已存在的章节号，如 {1, 2, 3, 14}
        """
        published = set()
        page_index = 0
        while True:
            resp = self.get_chapter_list(
                book_id=book_id,
                volume_id=volume_id,
                page_index=page_index,
                page_count=page_count,
            )
            if resp.get("code") != 0:
                break
            data = resp.get("data") or {}
            items = data.get("item_list") or []
            for item in items:
                title = item.get("title") or ""
                m = _CHAPTER_NUM_RE.search(title)
                if m:
                    published.add(int(m.group(1)))
            if len(items) < page_count:
                break
            page_index += 1
        return published

    def publish_from_novel_items_supplement(
        self,
        book_id,
        volume_id,
        volume_name,
        items_dir="novel_items",
        interval_seconds=60,
        publish_interval=1.0,
    ):
        """
        先查接口已发布章节，再只发布 novel_items 里尚未发布的章节（按「第X章」章节号去重）。

        - 已发布章节：来自 get_chapter_list 的 item_list，从 title 解析出章节号。
        - 本地 .md：从文件名或首行标题解析章节号，若已存在则跳过，否则发布。
        - timer_time：已存在章节取当前接口返回的最大 timer_time，新章在其基础上按 interval_seconds 递增。
        """
        base = os.path.dirname(os.path.abspath(__file__))
        dir_path = os.path.join(base, items_dir)
        if not os.path.isdir(dir_path):
            return {"published": [], "skipped": [], "errors": []}
        published_numbers = self.get_published_chapter_numbers(book_id, volume_id, page_count=50)
        # 已存在章节的最大 timer_time，用于新章起始时间
        max_timer = 0
        if published_numbers:
            resp = self.get_chapter_list(book_id=book_id, volume_id=volume_id, page_index=0, page_count=50)
            if resp.get("code") == 0:
                for item in (resp.get("data") or {}).get("item_list") or []:
                    t = item.get("timer_time") or "0"
                    try:
                        max_timer = max(max_timer, int(t))
                    except ValueError:
                        pass
        now = int(time.time())
        start_ts = max_timer + interval_seconds if max_timer > 0 else now + 3600
        files = sorted([f for f in os.listdir(dir_path) if f.endswith(".md")])
        published = []
        skipped = []
        errors = []
        next_timer = start_ts
        for filename in files:
            m = _CHAPTER_NUM_RE.search(filename)
            if not m:
                errors.append({"file": filename, "reason": "no_chapter_num"})
                continue
            num = int(m.group(1))
            if num in published_numbers:
                skipped.append({"file": filename, "chapter_num": num})
                continue
            filepath = os.path.join(dir_path, filename)
            try:
                raw = open(filepath, "r", encoding="utf-8").read()
            except Exception as e:
                errors.append({"file": filename, "reason": "read_fail", "detail": str(e)})
                continue
            lines = raw.strip().split("\n", 1)
            title = lines[0].strip().lstrip("#").strip() if lines else filename.replace(".md", "")
            body = lines[1].strip() if len(lines) > 1 else ""
            content_html = _text_to_html(body)
            timer_time = str(next_timer)
            next_timer += interval_seconds
            resp = self.publish_article(
                book_id=book_id,
                volume_id=volume_id,
                volume_name=volume_name,
                title=title,
                content=content_html,
                timer_time=timer_time,
            )
            published.append({"file": filename, "title": title, "chapter_num": num, "timer_time": timer_time, "resp": resp})
            published_numbers.add(num)
            if publish_interval > 0:
                time.sleep(publish_interval)
        return {"published": published, "skipped": skipped, "errors": errors}

    def delete_all_chapters(
        self,
        book_id,
        volume_id="",
        page_count=50,
        interval=0.5,
    ):
        """
        删除本书全部章节：先分页拉取章节列表，再逐条删除。

        Args:
            book_id: 书籍 ID
            volume_id: 卷 ID，空则拉取全书章节
            page_count: 每页条数
            interval: 每次删除后等待秒数，减轻限流

        Returns:
            dict: { "deleted": 成功数, "failed": 失败数, "errors": [(item_id, 错误信息), ...] }
        """
        result = {"deleted": 0, "failed": 0, "errors": []}
        page_index = 0
        while True:
            resp = self.get_chapter_list(
                book_id=book_id,
                volume_id=volume_id,
                page_index=page_index,
                page_count=page_count,
            )
            if resp.get("code") != 0:
                result["errors"].append((None, resp.get("message", "获取章节列表失败")))
                break
            data = resp.get("data") or {}
            # 接口返回：data.item_list，每项含 item_id、volume_id、title 等
            chapters = data.get("item_list") or []
            if not chapters:
                break
            for ch in chapters:
                item_id = ch.get("item_id") or ch.get("chapter_id") or ch.get("id")
                if not item_id:
                    continue
                del_resp = self.delete_item(book_id, str(item_id))
                if del_resp.get("code") == 0:
                    result["deleted"] += 1
                else:
                    result["failed"] += 1
                    result["errors"].append(
                        (str(item_id), del_resp.get("message", str(del_resp)))
                    )
                if interval > 0:
                    time.sleep(interval)
            if len(chapters) < page_count:
                break
            page_index += 1
        return result


def _text_to_html(text):
    """将纯文本转为简单 HTML：按双换行分段落，包成 <p>...</p>，段内换行转 <br>。"""
    if not text:
        return ""
    parts = [p.strip().replace("\n", "<br>\n") for p in text.split("\n\n") if p.strip()]
    return "".join(f"<p>{p}</p>" for p in parts)
