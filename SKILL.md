---
name: skill-douyin-media-assistant
description: 调用 ServiceHub 的抖音接口，抓取博主资料、视频元数据、评论和视频文本。适用于分析抖音账号、计算视频指标、提取评论观点或处理视频转写内容。
disable-model-invocation: true
user-invocable: true
argument-hint: [subcommand]
---

# 抖音媒体助手

## 任务目标

通过 ServiceHub 提供的抖音接口，统一完成以下任务：

1. 抓取博主主页资料与视频列表
2. 查询单条视频元数据
3. 抓取视频评论
4. 提取视频原始转写、整理稿与摘要稿

## 适用边界

- 适用于已经具备 ServiceHub 接口权限的环境
- 适用于需要结构化 JSON 结果，而不是手工浏览网页的场景
- 不负责视频下载、视频剪辑或图文创作
- 不负责自动充值积分；若接口返回积分不足，只提示用户处理

## 必要输入

运行前应准备：

1. ServiceHub 用户名
2. ServiceHub 密码或 passtoken
3. 目标抖音链接或 `aweme_id`

ServiceHub 服务地址在本技能中固定为：

```text
https://www.ccailab.top
```

默认不要求用户额外提供服务地址。

支持的凭证来源优先级：

1. 命令行参数
2. 环境变量
3. `data/credentials.json`

优先使用的环境变量：

- `DOUYIN_MEDIA_ASSISTANT_USERNAME`
- `DOUYIN_MEDIA_ASSISTANT_PASSWORD`

兼容读取的共享环境变量：

- `SERVICEHUB_USERNAME`
- `SERVICEHUB_PASSWORD`
- `SERVICEHUB_PASSTOKEN`

如果用户在对话中明确提供过一次用户名和密码，后续应：

1. 通过命令行参数把凭证传给脚本
2. 让脚本自动写入 `data/credentials.json`
3. 后续优先复用该本地凭证文件，不要反复追问用户

## 标准执行流程

1. 如需确认接口字段，先读 `references/api_spec.md`。
2. 根据任务选择子命令：
   - `blogger`：抓取博主主页资料
   - `video`：抓取单条视频元数据
   - `comment`：抓取视频评论
   - `text`：提取或处理视频文本
3. 运行脚本：

```bash
python scripts/douyin_tool.py <subcommand> [options]
```

4. 读取脚本返回的 JSON。
5. 从返回值中提取结果字段、积分余额、扣点信息和审计单号。

## 决策规则

### 1. `extract` 与 `update`

- 优先用 `--type extract`：读取数据库缓存，不扣点
- 只有在需要最新数据时才用 `--type update`

### 2. 文本处理类型

- `--type ori`：获取原始 ASR 转写
- `--type arr`：整理原始转写，去口头禅、补段落
- `--type sum`：生成摘要结果

### 3. 评论抓取

- `comment` 子命令必须至少提供 `--id` 或 `--url` 其中之一
- 如果要多翻页，使用 `--turns`

### 4. 用户提示词与工具调用映射

以下映射优先级高于自由发挥，能命中时直接按对应命令执行：

#### 4.1 博主主页视频

- 用户提示：`请更新以下博主主页链接视频`
  - 使用：`video`
  - 参数：`--url <博主主页分享链接> --url-type homepage --type update`
- 用户提示：`请获取以下博主主页链接视频`
  - 使用：`video`
  - 参数：`--url <博主主页分享链接> --url-type homepage --type extract`
- 用户提示里如果出现“翻页数为 N”
  - 附加：`--turns N`

#### 4.1.1 博主资料

- 用户提示：`请获取以下博主主页资料`
  - 使用：`blogger`
  - 参数：`--url <博主主页分享链接>`

#### 4.2 单条视频数据

- 用户提示：`请更新以下视频链接数据`
  - 使用：`video`
  - 参数：`--url <视频分享链接> --type update`
- 用户提示：`请获取以下视频链接数据`
  - 使用：`video`
  - 参数：`--url <视频分享链接> --type extract`

#### 4.3 视频评论

- 用户提示：`请更新以下视频链接评论`
  - 使用：`comment`
  - 参数：优先 `--url <视频分享链接> --type update`
- 用户提示：`请获取以下视频链接评论`
  - 使用：`comment`
  - 参数：优先 `--url <视频分享链接> --type extract`
- 用户提示：`请更新以下 aweme_id 的评论`
  - 使用：`comment`
  - 参数：`--id <aweme_id> --type update`
- 用户提示：`请获取以下 aweme_id 的评论`
  - 使用：`comment`
  - 参数：`--id <aweme_id> --type extract`
- 用户提示里如果出现“翻页数为 N”
  - 附加：`--turns N`
- 用户提示里如果出现“每页 M 条”
  - 附加：`--count M`

#### 4.4 视频文本

- 用户提示：`请提取以下视频原始文案`
  - 使用：`text`
  - 参数：`--ids <aweme_id列表> --type ori`
- 用户提示：`请整理以下视频文案`
  - 使用：`text`
  - 参数：`--ids <aweme_id列表> --type arr`
- 用户提示：`请总结以下视频文案`
  - 使用：`text`
  - 参数：`--ids <aweme_id列表> --type sum`

#### 4.5 默认规则

- 出现“更新”“最新”“重新抓取”时，优先用 `update`
- 出现“获取”“读取”“查看缓存”“直接拿数据”时，优先用 `extract`
- 出现多个视频 ID 时，统一拼成逗号分隔的 `--ids`
- 如果用户同时给了链接和 `aweme_id`，评论接口优先保留 `aweme_id`

## 输出要求

所有命令都应返回 JSON，通常包含：

1. `status` 或 `message`
2. `bonus_points_balance`
3. `recent_deducted_points`
4. `trade_order_id`
5. 与当前命令对应的结果字段，例如：
   - `blogger`
   - `videos`
   - `comments`
   - `data.results`

## 校验与回退

至少检查以下内容：

1. 凭证是否存在
2. `comment` 是否传入了 `--id` 或 `--url`
3. `text` 的 `--ids` 是否能解析出有效 `aweme_id`
4. 返回是否包含错误码、积分余额和业务结果字段

如果本地服务不可达：

1. 先检查网络是否能访问 `https://www.ccailab.top`
2. 不要求用户提供其他服务地址；默认按固定生产地址排查网络与认证问题

如果积分不足：

1. 直接向用户说明接口扣点失败
2. 不自行重试刷接口

## 示例

### 抓取博主资料

```bash
python scripts/douyin_tool.py blogger --url "https://v.douyin.com/xyz123/"
```

### 抓取视频元数据

```bash
python scripts/douyin_tool.py video --url "https://v.douyin.com/abc456/" --type update
```

### 抓取评论

```bash
python scripts/douyin_tool.py comment --id "7123456789012345678" --turns 2 --count 20
```

### 获取视频摘要

```bash
python scripts/douyin_tool.py text --ids "7123456789012345678" --type sum
```
