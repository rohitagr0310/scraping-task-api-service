"""
UI router — serves Jinja2 HTML pages for the browser.

All routes here are public at the transport layer (no Bearer token required to
receive the page); authentication is enforced client-side via localStorage JWT
and every subsequent API call uses Authorization: Bearer <token>.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=RedirectResponse)
async def ui_root():
    return RedirectResponse(url="/ui/login")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/dashboard", response_class=HTMLResponse)
async def user_dashboard_page(request: Request):
    return templates.TemplateResponse("user_dashboard.html", {"request": request})


@router.get("/chat", response_class=HTMLResponse)
async def user_chat_page(request: Request):
    return templates.TemplateResponse("user_chat.html", {"request": request})


@router.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard_page(request: Request):
    return templates.TemplateResponse("admin_dashboard.html", {"request": request})


@router.get("/admin/users", response_class=HTMLResponse)
async def admin_users_page(request: Request):
    return templates.TemplateResponse("admin_users.html", {"request": request})


@router.get("/admin/products", response_class=HTMLResponse)
async def admin_products_page(request: Request):
    return templates.TemplateResponse("admin_products.html", {"request": request})


@router.get("/admin/scraper-runs", response_class=HTMLResponse)
async def admin_scraper_runs_page(request: Request):
    return templates.TemplateResponse("admin_scraper_runs.html", {"request": request})


@router.get("/admin/embedding-runs", response_class=HTMLResponse)
async def admin_embedding_runs_page(request: Request):
    return templates.TemplateResponse("admin_embedding_runs.html", {"request": request})


@router.get("/admin/activity-logs", response_class=HTMLResponse)
async def admin_activity_logs_page(request: Request):
    return templates.TemplateResponse("admin_activity_logs.html", {"request": request})


@router.get("/admin/change-preference-logs", response_class=HTMLResponse)
async def admin_change_preference_logs_page(request: Request):
    return templates.TemplateResponse(
        "admin_change_preference_logs.html", {"request": request}
    )


@router.get("/admin/chat", response_class=HTMLResponse)
async def admin_chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})


@router.get("/admin", response_class=RedirectResponse)
async def admin_index():
    return RedirectResponse(url="/ui/admin/products")
