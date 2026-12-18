
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from starlette.middleware.sessions import SessionMiddleware

from database import Base, engine, get_db
from models import User, SupportTicket
from schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TicketCreate,
    TicketUpdate,
    TicketPatch,
    TicketResponse,
    DashboardResponse,
    AdminDashboardResponse,
    AdminTicketResponse,
    AdminTicketUpdate
)
from auth import (
    register_user,
    authenticate_user,
    get_current_user,
    get_current_admin,
    get_current_normal_user
)
from crud import (
    create_ticket,
    get_user_tickets,
    get_ticket_by_id,
    update_ticket,
    delete_ticket
)

from cache import get_cache, set_cache, invalidate_cache

from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

from logging_config import logger

# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing from the .env file.")

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Online Support Ticket Management System API",
    description="REST API for managing online support tickets",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    same_site="lax",
    https_only=False
)


# --------------------------------------------------
# GENERAL ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Online Support Ticket Management System API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "configured"
    }


# --------------------------------------------------
# AUTHENTICATION ENDPOINTS
# --------------------------------------------------

@app.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    new_user = register_user(
        db,
        user_data.name,
        str(user_data.email),
        user_data.password
    )

    if new_user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )
    logger.info("Registration completed through API: user_id=%s", new_user.id)

    return new_user


@app.post("/login")
def login(
    request: Request,
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    user = authenticate_user(
        db,
        str(login_data.email),
        login_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password, or account is inactive."
        )

    request.session["user_id"] = user.id
    request.session["role"] = user.role

    return {
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }


@app.post("/logout")
def logout(request: Request):
    if not request.session.get("user_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in."
        )
    logger.info(
    "User logged out: user_id=%s",
    request.session.get("user_id")
)

    request.session.clear()

    return {"message": "Logout successful."}


# --------------------------------------------------
# TICKET OWNERSHIP HELPER
# --------------------------------------------------

def get_ticket_for_user(
    ticket_id: int,
    current_user: User,
    db: Session
):
    """
    Find a ticket and check whether the logged-in user
    is allowed to access it.
    """

    ticket = get_ticket_by_id(db, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found."
        )

    # Admins can access tickets belonging to any user.
    # Normal users can access only their own tickets.
    if current_user.role != "admin" and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to access this ticket."
        )

    return ticket


# --------------------------------------------------
# TICKET CRUD ENDPOINTS
# --------------------------------------------------

@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)


@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_normal_user),
    db: Session = Depends(get_db)
):
    ticket = create_ticket(db, ticket_data, current_user.id)

    # Invalidate this user's ticket-list cache.
    invalidate_cache(f"user_tickets_{current_user.id}")

    logger.info(
        "Ticket created: ticket_id=%s user_id=%s",
        ticket.id,
        current_user.id
    )

    return ticket





@app.get("/tickets", response_model=list[TicketResponse])
def list_my_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Each user gets a separate cache entry.
    cache_key = f"user_tickets_{current_user.id}"

    # First, check whether the data is already cached.
    cached_tickets = get_cache(cache_key)

    if cached_tickets is not None:
        logger.info(
            "Ticket list cache hit: user_id=%s",
            current_user.id
        )
        return cached_tickets

    # If there is no valid cache entry, retrieve from database.
    logger.info(
        "Ticket list cache miss: user_id=%s",
        current_user.id
    )

    tickets = get_user_tickets(db, current_user.id)

    # Convert SQLAlchemy objects into dictionaries so that
    # cached data remains independent of the database session.
    ticket_data = [
        TicketResponse.model_validate(ticket).model_dump(mode="json")
        for ticket in tickets
    ]

    # Store the result for subsequent requests.
    set_cache(cache_key, ticket_data)

    return ticket_data



@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
def view_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = get_ticket_for_user(ticket_id, current_user, db)

    logger.info(
        "Ticket viewed: ticket_id=%s user_id=%s",
        ticket.id,
        current_user.id
    )
    return ticket



@app.put("/tickets/{ticket_id}", response_model=TicketResponse)
def replace_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = get_ticket_for_user(ticket_id, current_user, db)

    updated_ticket = update_ticket(db, ticket, ticket_data)

    invalidate_cache(f"user_tickets_{ticket.user_id}")

    logger.info(
        "Ticket updated using PUT: ticket_id=%s user_id=%s",
        ticket.id,
        current_user.id
    )

    return updated_ticket




@app.patch("/tickets/{ticket_id}", response_model=TicketResponse)
def partially_update_ticket(
    ticket_id: int,
    ticket_data: TicketPatch,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = get_ticket_for_user(ticket_id, current_user, db)

    updated_ticket = update_ticket(db, ticket, ticket_data)

    invalidate_cache(f"user_tickets_{ticket.user_id}")

    logger.info(
        "Ticket updated using PATCH: ticket_id=%s user_id=%s",
        ticket.id,
        current_user.id
    )

    return updated_ticket




@app.delete("/tickets/{ticket_id}")
def remove_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = get_ticket_for_user(ticket_id, current_user, db)

    # Save the owner ID before deleting the database record.
    owner_id = ticket.user_id
    ticket_id_to_delete = ticket.id

    delete_ticket(db, ticket)

    invalidate_cache(f"user_tickets_{owner_id}")

    logger.info(
        "Ticket deleted: ticket_id=%s user_id=%s",
        ticket_id_to_delete,
        current_user.id
    )

    return {"message": "Ticket deleted successfully."}




# --------------------------------------------------
# NORMAL USER DASHBOARD
# --------------------------------------------------

@app.get("/dashboard", response_model=DashboardResponse)
def user_dashboard(
    current_user: User = Depends(get_current_normal_user),
    db: Session = Depends(get_db)
):
    tickets = get_user_tickets(db, current_user.id)

    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets if ticket.status == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in tickets if ticket.status == "In Progress"
    )

    resolved_tickets = sum(
        1 for ticket in tickets if ticket.status == "Resolved"
    )

    recent_tickets = tickets[:5]

    # Log successful dashboard access
    logger.info(
        f"User dashboard accessed: user_id={current_user.id}, "
        f"total_tickets={total_tickets}"
    )

    return {
        "welcome_message": f"Welcome back, {current_user.name}!",
        "user_id": current_user.id,
        "user_name": current_user.name,
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "resolved_tickets": resolved_tickets,
        "recent_tickets": recent_tickets
    }



# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@app.get(
    "/admin/dashboard",
    response_model=AdminDashboardResponse
)
def admin_dashboard(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    total_users = db.query(User).count()

    total_tickets = db.query(SupportTicket).count()

    open_tickets = (
        db.query(SupportTicket)
        .filter(SupportTicket.status == "Open")
        .count()
    )

    in_progress_tickets = (
        db.query(SupportTicket)
        .filter(SupportTicket.status == "In Progress")
        .count()
    )

    resolved_tickets = (
        db.query(SupportTicket)
        .filter(SupportTicket.status == "Resolved")
        .count()
    )

    closed_tickets = (
        db.query(SupportTicket)
        .filter(SupportTicket.status == "Closed")
        .count()
    )

    # Log successful admin dashboard access
    logger.info(
        f"Admin dashboard accessed: admin_id={current_admin.id}, "
        f"total_users={total_users}, "
        f"total_tickets={total_tickets}"
    )

    return {
        "total_users": total_users,
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "resolved_tickets": resolved_tickets,
        "closed_tickets": closed_tickets
    }



# --------------------------------------------------
# ADMIN USER MANAGEMENT
# --------------------------------------------------

@app.get("/admin/users", response_model=list[UserResponse])
def list_all_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    users = (
        db.query(User)
        .order_by(User.created_at.desc())
        .all()
    )

    logger.info(
        "Admin viewed all users: admin_id=%s",
        current_admin.id
    )

    return users


# --------------------------------------------------
# ADMIN TICKET MANAGEMENT
# --------------------------------------------------

@app.get(
    "/admin/tickets",
    response_model=list[AdminTicketResponse]
)
def list_all_tickets(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    tickets = (
        db.query(SupportTicket)
        .order_by(SupportTicket.created_at.desc())
        .all()
    )

    logger.info(
        "Admin viewed all tickets: admin_id=%s",
        current_admin.id
    )

    return tickets


@app.patch(
    "/admin/tickets/{ticket_id}",
    response_model=TicketResponse
)

def admin_update_ticket(
    ticket_id: int,
    ticket_data: AdminTicketUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    ticket = get_ticket_by_id(db, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found."
        )

    update_data = ticket_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(ticket, field, value)

    from datetime import datetime, timezone
    ticket.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ticket)
    invalidate_cache(f"user_tickets_{ticket.user_id}")

    logger.info(
        "Admin updated ticket: ticket_id=%s admin_id=%s",
        ticket.id,
        current_admin.id
    )

    return ticket


# --------------------------------------------------
# APPLICATION ERROR HANDLERS
# --------------------------------------------------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(
        "Request validation failed: method=%s path=%s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=422,
        content={
            "detail": "Request validation failed. Please check the submitted data."
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code in (401, 403, 404, 409, 422):
        logger.warning(
            "HTTP request rejected: method=%s path=%s status=%s",
            request.method,
            request.url.path,
            exc.status_code
        )

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers
    )


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.exception(
        "Database error: method=%s path=%s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred. Please try again later."}
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unexpected application error: method=%s path=%s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected server error occurred."}
    )
