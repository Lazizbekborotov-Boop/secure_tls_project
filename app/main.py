from datetime import datetime

from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import User
from app.auth import hash_password, verify_password, validate_password_policy

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

Base.metadata.create_all(bind=engine)


def parse_date(date_str: str | None):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None


def get_certificate_status(valid_to: str | None):
    cert_date = parse_date(valid_to)
    if not cert_date:
        return {"label": "Unknown", "days_left": None, "css": "badge-warning"}

    now = datetime.now()
    delta = cert_date - now
    days_left = delta.days

    if days_left < 0:
        return {"label": "Expired", "days_left": days_left, "css": "badge-warning"}
    if days_left <= 30:
        return {"label": "Expiring Soon", "days_left": days_left, "css": "badge-warning"}

    return {"label": "Valid", "days_left": days_left, "css": "badge-safe"}


def get_current_user(request: Request, db: Session):
    username = request.cookies.get("username")
    if not username:
        return None
    return db.query(User).filter(User.username == username).first()


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    username = request.cookies.get("username")
    role = request.cookies.get("role")

    current_user = get_current_user(request, db)

    total_users = db.query(User).count()
    total_admins = db.query(User).filter(User.role == "admin").count()
    total_normal_users = db.query(User).filter(User.role == "user").count()

    current_user_cert = None
    if current_user:
        current_user_cert = get_certificate_status(current_user.cert_valid_to)

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "username": username,
            "role": role,
            "current_user": current_user,
            "current_user_cert": current_user_cert,
            "total_users": total_users,
            "total_admins": total_admins,
            "total_normal_users": total_normal_users,
        },
    )


@app.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request, db: Session = Depends(get_db)):
    username = request.cookies.get("username")
    role = request.cookies.get("role")

    current_user = get_current_user(request, db)
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)

    cert_info = get_certificate_status(current_user.cert_valid_to)

    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "username": username,
            "role": role,
            "current_user": current_user,
            "cert_info": cert_info,
        },
    )


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        "register.html",
        {"request": request, "error": None},
    )


@app.post("/register", response_class=HTMLResponse)
def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form("user"),
    db: Session = Depends(get_db),
):
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": "Bu username allaqachon mavjud."},
        )

    valid, message = validate_password_policy(password)
    if not valid:
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": message},
        )

    if role not in ["admin", "user"]:
        role = "user"

    new_user = User(
        username=username,
        password_hash=hash_password(password),
        role=role,
        cert_subject=f"CN={username} Client",
        cert_issuer="CN=Lazizbek Root CA",
        cert_serial=f"SERIAL-{username.upper()}",
        cert_valid_from="2026-03-06",
        cert_valid_to="2028-03-06",
        last_login=None,
    )

    db.add(new_user)
    db.commit()

    return RedirectResponse(url="/login", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {"request": request, "error": None},
    )


@app.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Login yoki parol noto‘g‘ri."},
        )

    user.last_login = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.commit()

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="username", value=user.username, httponly=True)
    response.set_cookie(key="role", value=user.role, httponly=True)
    return response


@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("username")
    response.delete_cookie("role")
    return response


@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    username = request.cookies.get("username")
    role = request.cookies.get("role")

    if not username:
        return RedirectResponse(url="/login", status_code=303)

    if role != "admin":
        return templates.TemplateResponse(
            "forbidden.html",
            {"request": request},
        )

    users = db.query(User).all()

    user_rows = []
    valid_count = 0
    expiring_count = 0
    expired_count = 0

    for user in users:
        cert = get_certificate_status(user.cert_valid_to)

        if cert["label"] == "Valid":
            valid_count += 1
        elif cert["label"] == "Expiring Soon":
            expiring_count += 1
        elif cert["label"] == "Expired":
            expired_count += 1

        user_rows.append(
            {
                "id": user.id,
                "username": user.username,
                "role": user.role,
                "last_login": user.last_login,
                "cert_subject": user.cert_subject,
                "cert_issuer": user.cert_issuer,
                "cert_serial": user.cert_serial,
                "cert_valid_to": user.cert_valid_to,
                "cert_status": cert["label"],
                "cert_days_left": cert["days_left"],
                "cert_css": cert["css"],
            }
        )

    response = templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "username": username,
            "users": user_rows,
            "total_users": len(user_rows),
            "total_admins": len([u for u in user_rows if u["role"] == "admin"]),
            "total_normal_users": len([u for u in user_rows if u["role"] == "user"]),
            "valid_count": valid_count,
            "expiring_count": expiring_count,
            "expired_count": expired_count,
            "toast_message": request.cookies.get("toast_message"),
        },
    )

    if request.cookies.get("toast_message"):
        response.delete_cookie("toast_message")

    return response


@app.post("/admin/delete-user/{user_id}")
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db)):
    username = request.cookies.get("username")
    role = request.cookies.get("role")

    if not username:
        return RedirectResponse(url="/login", status_code=303)

    if role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    current_user = db.query(User).filter(User.username == username).first()
    target_user = db.query(User).filter(User.id == user_id).first()

    if not target_user:
        raise HTTPException(status_code=404, detail="User topilmadi")

    if current_user and target_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Admin o‘zini o‘chira olmaydi")

    deleted_username = target_user.username

    db.delete(target_user)
    db.commit()

    response = RedirectResponse(url="/admin", status_code=303)
    response.set_cookie(
        key="toast_message",
        value=f"{deleted_username} muvaffaqiyatli o‘chirildi",
        max_age=5,
        httponly=True,
    )
    return response