"""
抖音 API 服务模块（MVP）

说明：
- 使用 Cookie 登录态访问 Web 接口
- 当前仅支持“喜欢/收藏”单列表读取
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx


class DouyinService:
    """抖音 API 服务封装（Cookie 模式）"""

    BASE_URL = "https://www.douyin.com"
    API_BASE = "https://www.douyin.com/aweme/v1/web"

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
        "Referer": "https://www.douyin.com/",
        "Origin": "https://www.douyin.com",
    }

    def __init__(self, cookies: Optional[Dict[str, str]] = None):
        self.cookies = cookies or {}
        self.client = httpx.AsyncClient(timeout=30.0, headers=self.HEADERS)

    async def close(self):
        await self.client.aclose()

    async def get_user_info(self) -> Dict[str, Any]:
        """获取当前登录用户信息"""
        url = f"{self.API_BASE}/user/profile/self/"
        params = {
            "aid": "6383",
            "device_platform": "webapp",
            "channel": "channel_pc_web",
        }
        resp = await self.client.get(url, params=params, cookies=self.cookies)
        data = resp.json()
        if data.get("status_code") not in (0, None):
            raise Exception(data.get("status_msg") or "获取抖音用户信息失败")

        user = (data.get("user") or data.get("data", {}).get("user") or {})
        if not user:
            raise Exception("抖音登录态无效，请重新导入 Cookie")
        return user

    async def get_user_favorites(self) -> List[Dict[str, Any]]:
        """MVP：抖音仅返回一个“喜欢/收藏”逻辑分组"""
        preview = await self.get_favorite_content(media_id=1, pn=1, ps=1)
        info = preview.get("info") or {}
        return [
            {
                "id": 1,
                "title": info.get("title") or "抖音喜欢",
                "media_count": info.get("media_count", 0),
                "is_default": True,
            }
        ]

    async def get_favorite_content(self, media_id: int, pn: int = 1, ps: int = 20) -> Dict[str, Any]:
        """获取抖音喜欢列表（统一成项目现有结构）"""
        count = max(1, min(ps, 35))
        cursor = max(0, pn - 1) * count

        url = f"{self.API_BASE}/aweme/favorite/"
        params = {
            "aid": "6383",
            "device_platform": "webapp",
            "channel": "channel_pc_web",
            "count": count,
            "max_cursor": cursor,
            "min_cursor": 0,
        }
        resp = await self.client.get(url, params=params, cookies=self.cookies)
        data = resp.json()

        if data.get("status_code") not in (0, None):
            raise Exception(data.get("status_msg") or "获取抖音喜欢列表失败")

        aweme_list = data.get("aweme_list") or []
        medias: List[Dict[str, Any]] = []
        for item in aweme_list:
            aweme_id = str(item.get("aweme_id") or "").strip()
            if not aweme_id:
                continue
            author = item.get("author") or {}
            video = item.get("video") or {}
            cover = (video.get("cover") or {}).get("url_list") or []
            title = (item.get("desc") or "").strip() or f"抖音视频 {aweme_id}"
            medias.append(
                {
                    "bvid": f"dy_{aweme_id}",
                    "title": title,
                    "cover": cover[0] if cover else None,
                    "duration": int((video.get("duration") or 0) / 1000) if video.get("duration") else None,
                    "intro": item.get("desc") or "",
                    "upper": {
                        "name": author.get("nickname") or "",
                        "mid": author.get("uid") or 0,
                    },
                    "attr": 0,
                    "url": f"https://www.douyin.com/video/{aweme_id}",
                }
            )

        total = int(data.get("total") or 0)
        has_more = bool(data.get("has_more", 0))

        return {
            "info": {
                "id": 1,
                "title": "抖音喜欢",
                "media_count": total if total > 0 else len(medias),
                "platform": "douyin",
            },
            "medias": medias,
            "has_more": has_more,
            "max_cursor": data.get("max_cursor"),
        }

    async def get_all_favorite_videos(self, media_id: int) -> List[Dict[str, Any]]:
        """全量获取抖音喜欢视频"""
        all_videos: List[Dict[str, Any]] = []
        cursor = 0
        count = 35

        while True:
            url = f"{self.API_BASE}/aweme/favorite/"
            params = {
                "aid": "6383",
                "device_platform": "webapp",
                "channel": "channel_pc_web",
                "count": count,
                "max_cursor": cursor,
                "min_cursor": 0,
            }
            resp = await self.client.get(url, params=params, cookies=self.cookies)
            data = resp.json()
            if data.get("status_code") not in (0, None):
                raise Exception(data.get("status_msg") or "获取抖音喜欢列表失败")

            page_items = data.get("aweme_list") or []
            for item in page_items:
                aweme_id = str(item.get("aweme_id") or "").strip()
                if not aweme_id:
                    continue
                author = item.get("author") or {}
                video = item.get("video") or {}
                cover = (video.get("cover") or {}).get("url_list") or []
                title = (item.get("desc") or "").strip() or f"抖音视频 {aweme_id}"
                all_videos.append(
                    {
                        "bvid": f"dy_{aweme_id}",
                        "title": title,
                        "cover": cover[0] if cover else None,
                        "duration": int((video.get("duration") or 0) / 1000) if video.get("duration") else None,
                        "intro": item.get("desc") or "",
                        "upper": {
                            "name": author.get("nickname") or "",
                            "mid": author.get("uid") or 0,
                        },
                        "attr": 0,
                        "url": f"https://www.douyin.com/video/{aweme_id}",
                    }
                )

            has_more = bool(data.get("has_more", 0))
            if not has_more:
                break
            cursor = int(data.get("max_cursor") or 0)

        return all_videos
