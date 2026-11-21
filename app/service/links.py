"""ชั้น service: เก็บกฎทางธุรกิจของแอปลิงก์สั้น"""

import secrets
import string
from datetime import datetime, timezone

from app.repository import Link, LinkRepository

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


class InvalidUrlError(Exception):
    """URL ไม่ขึ้นต้นด้วย http:// หรือ https://"""


class LinkNotFoundError(Exception):
    """ไม่พบรหัสลิงก์"""


class LinkService:
    def __init__(self, repo: LinkRepository, base_url: str) -> None:
        self.repo = repo
        self.base_url = base_url.rstrip("/")

    def short_url(self, code: str) -> str:
        return f"{self.base_url}/{code}"

    def check_storage(self) -> None:
        self.repo.ping()

    def _new_code(self) -> str:
        return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))

    def create(self, url: str) -> Link:
        """ตรวจ URL แล้วสร้างลิงก์ใหม่"""
        if not url.startswith(("http://", "https://")):
            raise InvalidUrlError("URL ต้องขึ้นต้นด้วย http:// หรือ https://")
        link = Link(
            code=self._new_code(),
            url=url,
            clicks=0,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.repo.add(link)
        return link

    def get(self, code: str) -> Link:
        link = self.repo.get(code)
        if link is None:
            raise LinkNotFoundError("ไม่พบลิงก์นี้")
        return link

    def follow(self, code: str) -> str:
        """คืน URL จริงของรหัสนี้ และนับคลิกเพิ่ม 1"""
        link = self.get(code)
        self.repo.increment_clicks(code)
        return link.url
