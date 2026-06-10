"""Tutorial router: serves interactive HTML tutorial pages."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader

_templates_dir = Path(__file__).resolve().parent.parent / "templates"
_env = Environment(loader=FileSystemLoader(str(_templates_dir)), autoescape=True)

router = APIRouter(tags=["tutorial"])

CHAPTERS = [
    {"id": "ch0", "title": "Web API 基础", "template": "chapters/ch00_api_basics.html"},
    {"id": "ch1", "title": "Python 核心特性", "template": "chapters/ch01_primer.html"},
    {"id": "ch2", "title": "第一个 FastAPI 应用", "template": "chapters/ch02_first_app.html"},
    {"id": "ch3", "title": "Pydantic 数据校验", "template": "chapters/ch03_pydantic.html"},
    {"id": "ch4", "title": "数据库集成", "template": "chapters/ch04_database.html"},
    {"id": "ch5", "title": "依赖注入", "template": "chapters/ch05_di.html"},
    {"id": "ch6", "title": "认证与授权", "template": "chapters/ch06_auth.html"},
    {"id": "ch7", "title": "中间件与错误处理", "template": "chapters/ch07_middleware.html"},
    {"id": "ch8", "title": "测试", "template": "chapters/ch08_testing.html"},
    {"id": "ch9", "title": "进阶主题", "template": "chapters/ch09_advanced.html"},
    {"id": "ch10", "title": "面试冲刺", "template": "chapters/ch10_interview.html"},
]


def _render(template_name: str, context: dict[str, object]) -> HTMLResponse:
    """Render a Jinja2 template and return HTMLResponse."""
    template = _env.get_template(template_name)
    html = template.render(**context)
    return HTMLResponse(content=html)


def _chapter_index(chapter_id: str) -> int | None:
    for i, ch in enumerate(CHAPTERS):
        if ch["id"] == chapter_id:
            return i
    return None


@router.get("/", response_class=HTMLResponse)
async def tutorial_index(request: Request) -> HTMLResponse:
    """Tutorial landing page (also serves as the site root)."""
    return _render("index.html", {"request": request, "chapters": CHAPTERS})


@router.get("/tutorial", response_class=HTMLResponse)
async def tutorial_chapters(request: Request) -> HTMLResponse:
    """Chapter index page."""
    return _render("index.html", {"request": request, "chapters": CHAPTERS})


@router.get("/tutorial/{chapter_id}", response_class=HTMLResponse)
async def tutorial_chapter(request: Request, chapter_id: str) -> HTMLResponse:
    """Individual chapter page."""
    idx = _chapter_index(chapter_id)
    if idx is None:
        return _render("index.html", {"request": request, "chapters": CHAPTERS}, )

    chapter = CHAPTERS[idx]
    prev_chapter = CHAPTERS[idx - 1] if idx > 0 else None
    next_chapter = CHAPTERS[idx + 1] if idx < len(CHAPTERS) - 1 else None

    return _render(
        chapter["template"],
        {
            "request": request,
            "chapters": CHAPTERS,
            "chapter": chapter,
            "chapter_index": idx,
            "prev_chapter": prev_chapter,
            "next_chapter": next_chapter,
        },
    )
