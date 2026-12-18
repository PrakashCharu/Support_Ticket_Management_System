import pytest
from pydantic import ValidationError
from schemas import (
    UserRegister,
    UserLogin,
    TicketCreate,
    TicketUpdate,
    TicketPatch,
    AdminTicketUpdate
)

# 1. Valid user registration
def test_valid_user_registration():

    user = UserRegister(
        name="Asha Rao",
        email="asha@example.com",
        password="Support@123"
    )

    assert user.name == "Asha Rao"
    assert user.email == "asha@example.com"


# 2. Invalid email
def test_invalid_email():

    with pytest.raises(ValidationError):

        UserRegister(
            name="Asha",
            email="asha.example.com",
            password="Support@123"
        )


# 3. Short password
def test_short_password():

    with pytest.raises(ValidationError):

        UserRegister(
            name="Asha",
            email="asha@example.com",
            password="123"
        )


# 4. Empty ticket description
def test_empty_description():

    with pytest.raises(ValidationError):

        TicketCreate(
            title="Login issue",
            description="   ",
            category="Technical",
            priority="Medium"
        )


# 5. Invalid ticket priority
def test_invalid_priority():

    with pytest.raises(ValidationError):

        TicketCreate(
            title="Login issue",
            description="Unable to log in",
            category="Technical",
            priority="Urgent"
        )


# 6. Invalid ticket category
def test_invalid_category():

    with pytest.raises(ValidationError):

        TicketCreate(
            title="Invoice issue",
            description="Incorrect invoice",
            category="Accounts",
            priority="Low"
        )


# 7. Valid PATCH request
def test_valid_ticket_patch():

    update = TicketPatch(priority="High")

    assert update.priority == "High"


# 8. Empty PATCH request
def test_empty_ticket_patch():

    with pytest.raises(ValidationError):

        TicketPatch()


# 9. Valid administrator update
def test_valid_admin_update():

    update = AdminTicketUpdate(
        status="In Progress",
        priority="High"
    )

    assert update.status == "In Progress"
    assert update.priority == "High"


# 10. Invalid administrator status
def test_invalid_admin_status():

    with pytest.raises(ValidationError):

        AdminTicketUpdate(status="Pending")


# 11. PUT requires all editable fields
def test_incomplete_put_request():

    with pytest.raises(ValidationError):

        TicketUpdate(
            title="Login issue",
            priority="High"
        )


# 12. Login validation
def test_login_validation():

    login = UserLogin(
        email="asha@example.com",
        password="Support@123"
    )

    assert login.password == "Support@123"
