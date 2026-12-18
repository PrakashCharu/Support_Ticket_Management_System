from datetime import datetime
from typing import Literal
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator
)

# ==========================================
# 1. USER REGISTRATION SCHEMA
# ==========================================

class UserRegister(BaseModel):

    name: str = Field(min_length=1, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty.")

        return value


# ==========================================
# 2. USER LOGIN SCHEMA
# ==========================================

class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(min_length=1, max_length=128)


# ==========================================
# 3. USER RESPONSE SCHEMA
# ==========================================

class UserResponse(BaseModel):

    id: int
    name: str
    email: EmailStr
    role: Literal["user", "admin"]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# 4. TICKET CREATION SCHEMA
# ==========================================

class TicketCreate(BaseModel):

    title: str = Field(min_length=1, max_length=200)

    description: str = Field(min_length=1)

    category: Literal["Technical", "Billing", "General"]

    priority: Literal["Low", "Medium", "High"] = "Medium"

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


# ==========================================
# 5. TICKET PUT UPDATE SCHEMA
# ==========================================

class TicketUpdate(BaseModel):

    title: str = Field(min_length=1, max_length=200)

    description: str = Field(min_length=1)

    category: Literal["Technical", "Billing", "General"]

    priority: Literal["Low", "Medium", "High"]

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


# ==========================================
# 6. TICKET PATCH UPDATE SCHEMA
# ==========================================

class TicketPatch(BaseModel):

    title: str | None = Field(default=None, min_length=1, max_length=200)

    description: str | None = Field(default=None, min_length=1)

    category: Literal["Technical", "Billing", "General"] | None = None

    priority: Literal["Low", "Medium", "High"] | None = None

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value):
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("This field cannot be empty.")

        return value

    @model_validator(mode="after")
    def validate_patch_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        return self


# ==========================================
# 7. ADMINISTRATOR TICKET PATCH SCHEMA
# ==========================================

class AdminTicketUpdate(BaseModel):

    status: Literal[
        "Open",
        "In Progress",
        "Resolved",
        "Closed"
    ] | None = None

    priority: Literal["Low", "Medium", "High"] | None = None

    @model_validator(mode="after")
    def validate_admin_update(self):

        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        return self


# ==========================================
# 8. TICKET RESPONSE SCHEMA
# ==========================================

class TicketResponse(BaseModel):

    id: int
    title: str
    description: str
    category: str
    priority: str
    status: str
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# 9. ADMINISTRATOR TICKET RESPONSE
# ==========================================

class TicketOwnerSummary(BaseModel):

    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class AdminTicketResponse(TicketResponse):

    owner: TicketOwnerSummary


# ==========================================
# 10. USER DASHBOARD RESPONSE
# ==========================================


class DashboardResponse(BaseModel):
    welcome_message: str
    user_id: int
    user_name: str
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    recent_tickets: list[TicketResponse]



# ==========================================
# 11. ADMIN DASHBOARD RESPONSE
# ==========================================

class AdminDashboardResponse(BaseModel):

    total_users: int

    total_tickets: int

    open_tickets: int

    in_progress_tickets: int

    resolved_tickets: int

    closed_tickets: int
