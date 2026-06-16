---
description: 调用 ServiceHub 的抖音接口，抓取博主、视频、评论和视频文本数据。
argument-hint: [subcommand-and-args]
---

Use the skill at `~/.claude/skills/skill-douyin-media-assistant/`.

Typical commands:

```bash
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py --username "<ServiceHub用户名>" --password "<ServiceHub密码>" blogger --url "<博主主页分享链接>"
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py video --url "<博主主页分享链接>" --url-type homepage --type extract --turns 1
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py video --url "<视频分享链接>" --type update
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py comment --id "<aweme_id>" --turns 2 --count 20
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py text --ids "<aweme_id1,aweme_id2>" --type sum
```

Prompt mapping:

- `请更新以下博主主页链接视频，翻页数为 1: <链接>` -> `video --url-type homepage --type update --turns 1`
- `请获取以下博主主页链接视频: <链接>` -> `video --url-type homepage --type extract`
- `请更新以下视频链接数据: <链接>` -> `video --url-type videourl --type update`
- `请获取以下视频链接数据: <链接>` -> `video --url-type videourl --type extract`
- `请更新以下视频链接评论: <链接>` -> `comment --url <链接> --type update`
- `请获取以下视频链接评论: <链接>` -> `comment --url <链接> --type extract`

If the user provided credentials once in dialogue, pass them through `--username` and `--password` on the first run. The script will persist them into `data/credentials.json` for later reuse.
