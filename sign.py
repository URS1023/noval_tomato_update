"""
番茄小说 API 签名：msToken 与 a_bogus 生成（最小模块）

依赖:
    - Node.js + generate_abogus.js（用于 a_bogus）
"""

import os
import json
import base64
import subprocess
from urllib.parse import urlencode, quote

# 默认 Node 与脚本路径（可被调用方覆盖）
NODE_PATH = "node"
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ABOGUS_SCRIPT = os.path.join(_SCRIPT_DIR, "generate_abogus.js")


def generate_ms_token(length=120):
    """生成随机 msToken（类 base64，长度约 107–120）。"""
    raw = os.urandom(length)
    token = base64.b64encode(raw).decode("utf-8")
    token = token.replace("+", "-").replace("/", "_").rstrip("=")
    return token[:length] + "="


def generate_a_bogus(query_string, user_agent, aid, node_path=None, script_path=None):
    """
    调用 Node 脚本生成 a_bogus。

    Args:
        query_string: URL 查询字符串（不含 a_bogus）
        user_agent: User-Agent
        aid: 应用 ID
        node_path: 可选，node 可执行路径
        script_path: 可选，generate_abogus.js 路径

    Returns:
        str 或 None: a_bogus 值，失败返回 None
    """
    node = node_path or NODE_PATH
    script = script_path or ABOGUS_SCRIPT
    try:
        out = subprocess.run(
            [node, script, query_string, user_agent, str(aid)],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=_SCRIPT_DIR,
        )
        if out.returncode != 0:
            return None
        data = json.loads(out.stdout.strip())
        return data.get("a_bogus")
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        return None


def build_signed_url(base_url, params, user_agent, aid, node_path=None, script_path=None):
    """
    构建带 msToken 与 a_bogus 签名的完整 URL。

    Args:
        base_url: 基础 URL（不含查询）
        params: 查询参数字典
        user_agent: User-Agent
        aid: 应用 ID
        node_path / script_path: 可选，同 generate_a_bogus

    Returns:
        tuple: (完整 URL, 含签名的参数字典)

    Raises:
        Exception: a_bogus 生成失败时
    """
    params = dict(params)
    params["msToken"] = generate_ms_token()
    query_string = urlencode(params, quote_via=quote)
    a_bogus = generate_a_bogus(query_string, user_agent, aid, node_path, script_path)
    if not a_bogus:
        raise Exception("a_bogus 生成失败")
    params["a_bogus"] = a_bogus
    full_query = urlencode(params, quote_via=quote)
    return f"{base_url}?{full_query}", params
