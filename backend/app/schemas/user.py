from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    department: Optional[str] = Field(None, max_length=50, description="部门")
    role: str = Field("operator", description="角色")
    
    @validator('role')
    def validate_role(cls, v):
        allowed_roles = ['admin', 'manager', 'operator']
        if v not in allowed_roles:
            raise ValueError(f'角色必须是以下之一: {", ".join(allowed_roles)}')
        return v

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="密码")
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('密码长度至少6位')
        return v

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    
    @validator('role')
    def validate_role(cls, v):
        if v is not None:
            allowed_roles = ['admin', 'manager', 'operator']
            if v not in allowed_roles:
                raise ValueError(f'角色必须是以下之一: {", ".join(allowed_roles)}')
        return v

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    username: Optional[str] = None

class PasswordChange(BaseModel):
    current_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=6, description="新密码")
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError('新密码长度至少6位')
        return v

class PasswordReset(BaseModel):
    email: EmailStr = Field(..., description="邮箱地址")

class PasswordResetConfirm(BaseModel):
    token: str = Field(..., description="重置令牌")
    new_password: str = Field(..., min_length=6, description="新密码")
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError('新密码长度至少6位')
        return v

class UserPermissions(BaseModel):
    can_create_brief: bool = True
    can_edit_brief: bool = True
    can_delete_brief: bool = False
    can_generate_recommendations: bool = True
    can_export_data: bool = True
    can_manage_users: bool = False
    can_view_analytics: bool = True

class UserProfile(UserResponse):
    permissions: UserPermissions
    recent_activities: List[dict] = []
    statistics: dict = {}