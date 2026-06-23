# Douyin Media Assistant API Specification

This document provides technical reference for the ServiceHub Douyin endpoints.

---

## 1. Blogger Profile & Videos `/api/video/douyin-blogger`
Fetches a blogger's detailed profile and list of latest videos.

* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
```json
{
  "username": "your_servicehub_username",
  "passtoken": "your_servicehub_passtoken",
  "blog_url": "https://v.douyin.com/xyz123/"
}
```
* **Response Payload (DouyinBloggerResponse)**:
```json
{
  "success": true,
  "message": "博主信息获取成功",
  "blogger": {
    "nickname": "John Doe",
    "sec_uid": "MS4wLjABAAAA...",
    "avatar_thumb": "https://...",
    "follower_count": 125000,
    "aweme_count": 89
  },
  "tikhub_call": 1,
  "bonus_points_balance": 984.0,
  "recent_deducted_points": 8.0
}
```
* **Points Policy**:
  - Cache Hit (`tikhub_call` = 0): 0 points.
  - Network Pull (`tikhub_call` > 0): Deducts points calculated as `tikhub_call * tikhub_cost * multiplier` (usually 8 points per TikHub API call).

---

## 2. Individual Video Metadata `/api/video/douyin-data`
Fetches individual video details using a share link.

* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
```json
{
  "username": "your_servicehub_username",
  "passtoken": "your_servicehub_passtoken",
  "raw_url_inputs": "https://v.douyin.com/abc456/",
  "url_type": "videourl", // or "homepage"
  "url_process_type": "update", // or "extract"
  "page_turns": 1,
  "start_date": "20260601" // Optional. Date filter format YYYYMMDD, only valid for homepage and update mode.
}
```
* **Response Payload (VideoResponse)**:
```json
{
  "message": "抖音视频处理成功",
  "videos": [
    {
      "aweme_id": "7123456789012345678",
      "desc": "视频说明文案",
      "digg_count": 1024,
      "comment_count": 256,
      "audio_addr": "https://...",
      "play_addr": "https://...",
      "duration": 45
    }
  ],
  "bonus_points_balance": 976.0,
  "recent_deducted_points": 8.0,
  "trade_order_id": "51f28b4c-9f8e-4b47-b847-1bcf35e2365e",
  "params": {
    "url_type": "videourl",
    "url_process_type": "update"
  }
}
```
* **Points Policy**:
  - `url_process_type == "extract"`: 0 points (reads from database cache).
  - `url_process_type == "update"`: 8 points per video (calls API).

---

## 3. Video Comments `/api/video/douyin-comment`
Fetches top-level comments under a specific video.

* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
```json
{
  "username": "your_servicehub_username",
  "passtoken": "your_servicehub_passtoken",
  "video_url": "https://v.douyin.com/abc456/",
  "aweme_id": null,
  "url_process_type": "update",
  "page_turns": 1,
  "cursor": "0",
  "count": 20
}
```
* **Response Payload (VideoCommentResponse)**:
```json
{
  "comments": [
    {
      "cid": "123456789",
      "text": "评论内容",
      "digg_count": 42,
      "create_time": 1600000000
    }
  ],
  "has_more": true,
  "cursor": "20",
  "bonus_points_balance": 968.0,
  "recent_deducted_points": 8.0,
  "trade_order_id": "c1c2b3c4-d5e6-4f7g-8h9i-0j1k2l3m4n5o"
}
```
* **Points Policy**:
  - `url_process_type == "extract"`: 0 points (cache-only).
  - `url_process_type == "update"`: 8 points per page turn (calls API).

---

## 4. Video Texts (Original ASR, Arranged, Summarized)
Extracts spoken audio transcripts and processes them via LLMs.

### 4.1 Original ASR transcript: `/api/video/douyin-text-ori`
* **Request Payload**:
```json
{
  "username": "your_servicehub_username",
  "passtoken": "your_servicehub_passtoken",
  "aweme_ids": ["7123456789012345678"]
}
```

### 4.2 Arranged transcript: `/api/video/douyin-text-arr`
* **Request Payload**: (Same as above)

### 4.3 Summarized transcript: `/api/video/douyin-text-sum`
* **Request Payload**: (Same as above)

* **Response Payload (DouyinTextBatchResponse)**:
```json
{
  "code": "200",
  "message": "处理成功",
  "params": {
    "aweme_ids": ["7123456789012345678"]
  },
  "data": {
    "results": [
      {
        "aweme_id": "7123456789012345678",
        "success": true,
        "video_text_ori": "提取出的原始文字...",
        "video_text_arr": "整理后的规整文字...",
        "video_text_sum": "核心摘要..."
      }
    ],
    "bonus_points_balance": 920.0,
    "recent_deducted_points": 48.0,
    "trade_order_id": "18f92b4c-9f8e-4b47-b847-1bcf35e2365e"
  }
}
```
* **Points Policy**:
  - `douyin-text-ori`: Deducts points based on audio duration: `duration_seconds * cost_per_second * multiplier`.
  - `douyin-text-arr` / `douyin-text-sum`: Deducts points based on LLM input/output tokens used: `(input_tokens + output_tokens) * price_per_token * multiplier`.
