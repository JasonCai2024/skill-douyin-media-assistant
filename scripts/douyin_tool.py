#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""抖音媒体助手命令行工具。"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
except ImportError:
    pass


REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
DEFAULT_CREDENTIALS_PATH = DATA_DIR / "credentials.json"
DEFAULT_BASE_URL = "https://www.ccailab.top"


def load_credentials(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def save_credentials(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def first_non_empty(*values: str) -> str:
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def resolve_runtime_config(args: argparse.Namespace, credentials_path: Path) -> dict:
    file_payload = load_credentials(credentials_path)
    servicehub_file = file_payload.get("servicehub", {}) if isinstance(file_payload.get("servicehub"), dict) else {}

    username = first_non_empty(
        args.username,
        os.getenv("DOUYIN_MEDIA_ASSISTANT_USERNAME", ""),
        os.getenv("SERVICEHUB_USERNAME", ""),
        str(servicehub_file.get("username", "")),
    )
    password = first_non_empty(
        args.password,
        os.getenv("DOUYIN_MEDIA_ASSISTANT_PASSWORD", ""),
        os.getenv("SERVICEHUB_PASSWORD", ""),
        os.getenv("SERVICEHUB_PASSTOKEN", ""),
        str(servicehub_file.get("password", "")),
        str(servicehub_file.get("passtoken", "")),
    )

    should_persist = bool(args.save_credentials or args.username or args.password)
    if should_persist:
        save_credentials(
            credentials_path,
            {
                "servicehub": {
                    "username": username,
                    "password": password,
                }
            },
        )

    return {
        "base_url": DEFAULT_BASE_URL,
        "username": username,
        "password": password,
        "credentials_path": str(credentials_path),
        "credentials_loaded_from_file": credentials_path.exists(),
        "credentials_persisted": should_persist,
    }


def ensure_credentials(config: dict) -> None:
    missing = []
    if not config["username"]:
        missing.append("username")
    if not config["password"]:
        missing.append("password")
    if missing:
        raise ValueError(
            "缺少 ServiceHub 凭证："
            + ", ".join(missing)
            + "。请通过命令行参数、环境变量或 data/credentials.json 提供。"
        )


def make_post_request(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            res_body = response.read().decode("utf-8")
            return json.loads(res_body)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8")
        try:
            return {"status": "error", "http_code": exc.code, "detail": json.loads(err_body)}
        except Exception:
            return {"status": "error", "http_code": exc.code, "detail": err_body}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="抖音媒体助手命令行工具")
    parser.add_argument("--username", default="", help="ServiceHub 用户名")
    parser.add_argument("--password", default="", help="ServiceHub 密码或 passtoken")
    parser.add_argument("--credentials-file", default=str(DEFAULT_CREDENTIALS_PATH), help="本地凭证文件路径")
    parser.add_argument("--save-credentials", action="store_true", help="将当前传入凭证写回本地凭证文件")

    subparsers = parser.add_subparsers(dest="command", required=True, help="子命令")

    p_blogger = subparsers.add_parser("blogger", help="抓取博主主页资料和视频列表")
    p_blogger.add_argument("--url", required=True, help="博主主页分享链接")

    p_video = subparsers.add_parser("video", help="抓取单个视频元数据")
    p_video.add_argument("--url", required=True, help="视频分享链接")
    p_video.add_argument("--type", choices=["extract", "update"], default="update", help="extract 读缓存，update 强制更新")
    p_video.add_argument("--url-type", choices=["homepage", "videourl"], default="videourl", help="URL 类型")
    p_video.add_argument("--turns", type=int, default=1, help="翻页次数")
    p_video.add_argument("--start-date", default="", help="开始日期，格式 YYYYMMDD（例如 20260601），仅在 update 模式且 url-type 为 homepage 时有效")

    p_comment = subparsers.add_parser("comment", help="抓取视频评论")
    p_comment.add_argument("--url", help="视频分享链接")
    p_comment.add_argument("--id", help="视频 aweme_id")
    p_comment.add_argument("--type", choices=["extract", "update"], default="update", help="extract 读缓存，update 强制更新")
    p_comment.add_argument("--turns", type=int, default=1, help="翻页次数")
    p_comment.add_argument("--cursor", default="0", help="评论游标")
    p_comment.add_argument("--count", type=int, default=20, help="每页评论数")

    p_text = subparsers.add_parser("text", help="提取、整理或总结视频文本")
    p_text.add_argument("--ids", required=True, help="逗号分隔的 aweme_id 列表")
    p_text.add_argument("--type", choices=["ori", "arr", "sum"], default="ori", help="ori 原始转写，arr 整理，sum 摘要")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    credentials_path = Path(args.credentials_file).resolve()
    config = resolve_runtime_config(args, credentials_path)

    try:
        ensure_credentials(config)
        if args.command == "comment" and not (args.id or args.url):
            raise ValueError("comment 子命令至少需要提供 --id 或 --url 之一。")
    except ValueError as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "invalid_runtime_config",
                    "message": str(exc),
                    "credentials_path": config["credentials_path"],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2

    base_url = config["base_url"]
    auth_payload = {
        "username": config["username"],
        "passtoken": config["password"],
    }

    if args.command == "blogger":
        url = f"{base_url}/api/video/douyin-blogger"
        payload = {
            **auth_payload,
            "blog_url": args.url,
            "input_homepage_url": args.url,
        }
        res = make_post_request(url, payload)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "video":
        url = f"{base_url}/api/video/douyin-data"
        payload = {
            **auth_payload,
            "raw_url_inputs": args.url,
            "url_type": args.url_type,
            "url_process_type": args.type,
            "page_turns": args.turns,
        }
        if args.start_date and args.type == "update" and args.url_type == "homepage":
            payload["start_date"] = args.start_date
        res = make_post_request(url, payload)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "comment":
        url = f"{base_url}/api/video/douyin-comment"
        payload = {
            **auth_payload,
            "url_process_type": args.type,
            "page_turns": args.turns,
            "cursor": args.cursor,
            "count": args.count,
        }
        if args.id:
            payload["aweme_id"] = args.id
        if args.url:
            payload["video_url"] = args.url
        res = make_post_request(url, payload)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    aweme_ids = [item.strip() for item in args.ids.split(",") if item.strip()]
    if not aweme_ids:
        print(json.dumps({"ok": False, "error": "invalid_ids", "message": "未提供有效 aweme_id"}, ensure_ascii=False, indent=2))
        return 2

    url = f"{base_url}/api/video/douyin-text-{args.type}"
    payload = {
        **auth_payload,
        "aweme_ids": aweme_ids,
    }
    res = make_post_request(url, payload)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
