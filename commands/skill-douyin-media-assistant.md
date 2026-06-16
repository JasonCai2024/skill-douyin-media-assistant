---
description: 调用 ServiceHub 的抖音接口，抓取博主、视频、评论和视频文本数据。
argument-hint: [natural-language request]
---

Use the skill at `~/.claude/skills/skill-douyin-media-assistant/`.

This is a conversational skill, not a user-facing command list.

Preferred interaction model:

1. Infer whether the user wants `blogger`, `video`, `comment`, or `text`.
2. Ask follow-up questions when required information is missing.
3. Use safe defaults when the user did not specify them.
4. Confirm before paid `update` operations or larger batch jobs.
5. Then call the Python script.

Typical follow-up patterns:

- Missing link or `aweme_id`:
  - `请把要处理的抖音分享链接或 aweme_id 发给我。`
- Comment request without scope:
  - `默认抓 1 页、每页 20 条评论，可以吗？`
- Video data request without freshness requirement:
  - `你是要直接读取缓存，还是强制更新最新数据？默认我会先走缓存模式。`
- Text request without output type:
  - `你是要原始转写、整理稿，还是摘要稿？`

Execution examples:

```bash
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py --username "<ServiceHub用户名>" --password "<ServiceHub密码>" blogger --url "<博主主页分享链接>"
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py video --url "<博主主页分享链接>" --url-type homepage --type extract --turns 1
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py video --url "<视频分享链接>" --type update
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py comment --id "<aweme_id>" --turns 2 --count 20
python ~/.claude/skills/skill-douyin-media-assistant/scripts/douyin_tool.py text --ids "<aweme_id1,aweme_id2>" --type sum
```

Intent mapping:

- `请更新以下博主主页链接视频，翻页数为 1: <链接>` -> `video --url-type homepage --type update --turns 1`
- `请获取以下博主主页链接视频: <链接>` -> `video --url-type homepage --type extract`
- `请更新以下视频链接数据: <链接>` -> `video --url-type videourl --type update`
- `请获取以下视频链接数据: <链接>` -> `video --url-type videourl --type extract`
- `请更新以下视频链接评论: <链接>` -> `comment --url <链接> --type update`
- `请获取以下视频链接评论: <链接>` -> `comment --url <链接> --type extract`

If the user provided credentials once in dialogue, pass them through `--username` and `--password` on the first run. The script will persist them into `data/credentials.json` for later reuse.

Do not force the user to remember these command forms. They are implementation details for the assistant, not required user syntax.
