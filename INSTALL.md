# 安装说明

## 1. 环境要求

- Python `3.10+`
- 可访问 `https://www.ccailab.top`

## 2. 安装依赖

```bash
pip install -r requirements.txt
```

当前仅依赖：

- `python-dotenv`：用于自动读取本地 `.env`

## 3. 配置本地凭证

可选方式一：环境变量或 `.env`

```bash
DOUYIN_MEDIA_ASSISTANT_USERNAME=
DOUYIN_MEDIA_ASSISTANT_PASSWORD=
```

可选方式二：首次运行时通过命令行传入：

```bash
python scripts/douyin_tool.py \
  --username "<ServiceHub用户名>" \
  --password "<ServiceHub密码或passtoken>" \
  --save-credentials \
  blogger --url "<博主主页分享链接>"
```

首次成功执行后，脚本会把凭证写入本地：

```text
data/credentials.json
```

该文件已被 `.gitignore` 忽略，不会进入 Git 仓库。

## 4. 快速自检

```bash
python scripts/douyin_tool.py --help
python -m py_compile scripts/douyin_tool.py
```
