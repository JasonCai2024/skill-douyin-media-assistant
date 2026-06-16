# skill-douyin-media-assistant

`skill-douyin-media-assistant` 用于在 Claude Code / OpenCode 环境中调用 ServiceHub 的抖音相关接口，统一完成博主资料抓取、视频元数据查询、评论提取，以及视频音频转写/整理/摘要。

对用户的推荐使用方式不是记忆子命令，而是直接说自然语言需求，由 AI 助手自动识别意图、补问缺失信息，并在确认后执行。

## 能力范围

1. 抓取抖音博主主页资料与视频列表
2. 查询单条抖音视频元数据
3. 抓取视频评论
4. 提取视频原始转写、整理稿与摘要稿
5. 支持 `extract` / `update` 两种调用模式

## 推荐交互方式

推荐把它当成“单入口对话式技能包”使用：

1. 用户只描述自然语言需求
2. AI 助手判断该走 `blogger / video / comment / text` 中的哪一类
3. 如果缺少链接、`aweme_id`、页数、文案类型等关键信息，AI 助手主动追问
4. 如果涉及 `update` 扣点或批量处理，AI 助手先确认
5. 然后再调用 `scripts/douyin_tool.py`

适合的用户说法例如：

- `帮我看下这个博主最近发了什么视频`
- `抓一下这个视频的评论`
- `把这几个视频的文案整理一下`
- `帮我总结这个视频的核心观点`

## 目录结构

```text
skill-douyin-media-assistant/
├─ SKILL.md
├─ README.md
├─ INSTALL.md
├─ .env.example
├─ .gitignore
├─ requirements.txt
├─ commands/
│  └─ skill-douyin-media-assistant.md
├─ data/
│  └─ .gitkeep
├─ references/
│  └─ api_spec.md
└─ scripts/
   └─ douyin_tool.py
```

## 获取与安装

```bash
git clone https://github.com/JasonCai2024/skill-douyin-media-assistant.git
cd skill-douyin-media-assistant
pip install -r requirements.txt
```

复制到 Claude Code / OpenCode 技能目录时，推荐路径：

```text
.claude/skills/skill-douyin-media-assistant/
```

## 凭证安全

禁止在仓库中硬编码任何真实账号、密码、token 或 webhook。

推荐凭证来源优先级：

1. 命令行参数
2. 环境变量
3. `data/credentials.json`

ServiceHub 服务地址默认固定为：

```text
https://www.ccailab.top
```

正常使用时不要求用户额外提供服务地址。

支持的环境变量：

- `DOUYIN_MEDIA_ASSISTANT_USERNAME`
- `DOUYIN_MEDIA_ASSISTANT_PASSWORD`
- `SERVICEHUB_USERNAME`
- `SERVICEHUB_PASSWORD`
- `SERVICEHUB_PASSTOKEN`

如果使用 `.env`，可从 `.env.example` 复制后填写：

```bash
cp .env.example .env
```

如果用户在对话中明确提供过用户名和密码，AI 助手应在首次执行时通过 `--username`、`--password` 传给脚本。脚本会自动把它们写入本地 `data/credentials.json`，后续优先复用，不应反复追问。

## 底层命令示例

```bash
python scripts/douyin_tool.py blogger --url "https://v.douyin.com/xyz123/"
python scripts/douyin_tool.py video --url "https://v.douyin.com/abc456/" --type update
python scripts/douyin_tool.py video --url "https://v.douyin.com/xyz123/" --url-type homepage --type extract --turns 1
python scripts/douyin_tool.py comment --id "7123456789012345678" --turns 2 --count 20
python scripts/douyin_tool.py text --ids "7123456789012345678" --type sum
```

## 对话路由原则

建议 AI 助手按以下方式把自然语言请求映射为脚本调用：

1. `请更新以下博主主页链接视频`：
   `video --url-type homepage --type update`
2. `请获取以下博主主页链接视频`：
   `video --url-type homepage --type extract`
3. `请获取以下博主主页资料`：
   `blogger --url <主页分享链接>`
4. `请更新以下视频链接数据`：
   `video --url-type videourl --type update`
5. `请获取以下视频链接数据`：
   `video --url-type videourl --type extract`
6. `请更新以下视频评论`：
   `comment --type update`
7. `请获取以下视频评论`：
   `comment --type extract`
8. `请提取以下视频原始文案 / 整理文案 / 总结文案`：
   `text --type ori / arr / sum`

补充规则：

1. 提示词出现“翻页数为 N”时，映射到 `--turns N`
2. 提示词出现“每页 M 条”时，评论接口映射到 `--count M`
3. 提示词出现“更新”“重新抓取”“拿最新”时，优先映射到 `--type update`
4. 提示词出现“获取”“读取缓存”“直接读取”时，优先映射到 `--type extract`
5. 如果缺关键参数，先追问，不直接失败
6. 如果是 `update` 或批量任务，建议执行前确认一次

## 用户体验设计

这个技能的设计目标不是让用户记住命令，而是把复杂性收敛到 AI 助手内部：

1. 用户不需要知道 `blogger / video / comment / text`
2. 用户不需要知道 `--type --turns --count --url-type --ids`
3. AI 助手负责把自然语言意图转换成脚本参数
4. AI 助手负责把脚本返回的 JSON 再整理成可读结论

## 设计决策

1. 脚本只负责稳定调用 ServiceHub 接口，避免技能正文中重复拼接 HTTP 请求。
2. 默认不内置真实凭证，保证技能目录可直接进入 GitHub 仓库。
3. 引用的接口细节放在 `references/api_spec.md`，保持 `SKILL.md` 简洁。
4. 凭证默认仅写入本地 `data/credentials.json`，并通过 `.gitignore` 排除，不进入版本库。
