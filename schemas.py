from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EmployeeFields(BaseModel):
    """Fields shared by employee creation and full replacement requests."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=18, le=100)
    salary: float = Field(ge=0, allow_inf_nan=False)
    email: EmailStr
    city: str = Field(min_length=2, max_length=100)

    @field_validator("name", "city", mode="before")
    @classmethod
    def trim_text_fields(cls, value: object) -> object:
        """Trim surrounding whitespace before length validation."""
        if isinstance(value, str):
            return value.strip()
        return value


class EmployeeCreate(EmployeeFields):
    """Validated request body used to create an employee."""


class EmployeeUpdate(EmployeeFields):
    """Validated full replacement body used by PUT."""


class EmployeeResponse(BaseModel):
    """Employee fields returned by the API; old rows may have no email yet."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    salary: float
    email: EmailStr | None
    city: str


class EmployeeEnvelope(BaseModel):
    employee: EmployeeResponse


class EmployeeListResponse(BaseModel):
    employees: list[EmployeeResponse]
    total: int
    current_page: int
    total_pages: int
    skip: int
    limit: int


class EmployeeMessageResponse(EmployeeEnvelope):
    message: str


class MessageResponse(BaseModel):
    message: str
