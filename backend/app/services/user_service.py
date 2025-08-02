from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import bcrypt
import jwt
from email_validator import validate_email, EmailNotValidError

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserLogin
from app.core.config import settings

class UserService:
    """用户服务类"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
    
    async def get_users(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        department: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        """获取用户列表"""
        query = db.query(User)
        
        if search:
            search_filter = or_(
                User.username.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        if department:
            query = query.filter(User.department == department)
        
        if role:
            query = query.filter(User.role == role)
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.offset(skip).limit(limit).all()
    
    async def get_user_by_id(self, db: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return db.query(User).filter(User.id == user_id).first()
    
    async def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return db.query(User).filter(User.username == username).first()
    
    async def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return db.query(User).filter(User.email == email).first()
    
    async def create_user(self, db: Session, user_data: UserCreate) -> User:
        """创建用户"""
        # 验证邮箱格式
        try:
            validate_email(user_data.email)
        except EmailNotValidError:
            raise ValueError("邮箱格式不正确")
        
        # 检查用户名是否已存在
        existing_user = await self.get_user_by_username(db, user_data.username)
        if existing_user:
            raise ValueError(f"用户名 {user_data.username} 已存在")
        
        # 检查邮箱是否已存在
        existing_email = await self.get_user_by_email(db, user_data.email)
        if existing_email:
            raise ValueError(f"邮箱 {user_data.email} 已存在")
        
        # 加密密码
        hashed_password = self._hash_password(user_data.password)
        
        # 创建用户
        user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            department=user_data.department,
            role=user_data.role or "user",
            permissions=user_data.permissions or {},
            is_active=True
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    async def update_user(
        self, 
        db: Session, 
        user_id: int, 
        user_update: UserUpdate
    ) -> Optional[User]:
        """更新用户信息"""
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return None
        
        update_data = user_update.dict(exclude_unset=True)
        
        # 如果更新邮箱，检查是否已存在
        if 'email' in update_data:
            try:
                validate_email(update_data['email'])
            except EmailNotValidError:
                raise ValueError("邮箱格式不正确")
            
            existing_email = await self.get_user_by_email(db, update_data['email'])
            if existing_email and existing_email.id != user_id:
                raise ValueError(f"邮箱 {update_data['email']} 已存在")
        
        # 如果更新用户名，检查是否已存在
        if 'username' in update_data:
            existing_user = await self.get_user_by_username(db, update_data['username'])
            if existing_user and existing_user.id != user_id:
                raise ValueError(f"用户名 {update_data['username']} 已存在")
        
        # 如果更新密码，进行加密
        if 'password' in update_data:
            update_data['hashed_password'] = self._hash_password(update_data.pop('password'))
        
        # 更新字段
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        return user
    
    async def delete_user(self, db: Session, user_id: int) -> bool:
        """删除用户（软删除）"""
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return False
        
        user.is_active = False
        user.updated_at = datetime.utcnow()
        db.commit()
        return True
    
    async def authenticate_user(
        self, 
        db: Session, 
        login_data: UserLogin
    ) -> Optional[User]:
        """用户认证"""
        # 支持用户名或邮箱登录
        if '@' in login_data.username:
            user = await self.get_user_by_email(db, login_data.username)
        else:
            user = await self.get_user_by_username(db, login_data.username)
        
        if not user:
            return None
        
        if not user.is_active:
            raise ValueError("用户账户已被禁用")
        
        if not self._verify_password(login_data.password, user.hashed_password):
            return None
        
        # 更新最后登录时间
        user.last_login_at = datetime.utcnow()
        db.commit()
        
        return user
    
    def create_access_token(self, user_id: int, username: str) -> str:
        """创建访问令牌"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        payload = {
            "sub": str(user_id),
            "username": username,
            "exp": expire,
            "type": "access"
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, user_id: int, username: str) -> str:
        """创建刷新令牌"""
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        payload = {
            "sub": str(user_id),
            "username": username,
            "exp": expire,
            "type": "refresh"
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """验证令牌"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("令牌已过期")
        except jwt.JWTError:
            raise ValueError("令牌无效")
    
    async def get_current_user(self, db: Session, token: str) -> Optional[User]:
        """根据令牌获取当前用户"""
        try:
            payload = self.verify_token(token)
            user_id = int(payload.get("sub"))
            user = await self.get_user_by_id(db, user_id)
            
            if not user or not user.is_active:
                return None
            
            return user
        except Exception:
            return None
    
    async def refresh_access_token(
        self, 
        db: Session, 
        refresh_token: str
    ) -> Optional[str]:
        """刷新访问令牌"""
        try:
            payload = self.verify_token(refresh_token)
            
            if payload.get("type") != "refresh":
                raise ValueError("令牌类型错误")
            
            user_id = int(payload.get("sub"))
            username = payload.get("username")
            
            user = await self.get_user_by_id(db, user_id)
            if not user or not user.is_active:
                return None
            
            # 创建新的访问令牌
            new_access_token = self.create_access_token(user_id, username)
            return new_access_token
            
        except Exception:
            return None
    
    async def change_password(
        self, 
        db: Session, 
        user_id: int, 
        old_password: str, 
        new_password: str
    ) -> bool:
        """修改密码"""
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return False
        
        # 验证旧密码
        if not self._verify_password(old_password, user.hashed_password):
            raise ValueError("原密码错误")
        
        # 更新密码
        user.hashed_password = self._hash_password(new_password)
        user.updated_at = datetime.utcnow()
        db.commit()
        
        return True
    
    async def reset_password(
        self, 
        db: Session, 
        email: str
    ) -> bool:
        """重置密码（发送重置邮件）"""
        user = await self.get_user_by_email(db, email)
        if not user:
            return False
        
        # 生成重置令牌
        reset_token = self._generate_reset_token(user.id)
        
        # 这里应该发送邮件，暂时只返回成功
        # TODO: 实现邮件发送功能
        
        return True
    
    async def confirm_password_reset(
        self, 
        db: Session, 
        reset_token: str, 
        new_password: str
    ) -> bool:
        """确认密码重置"""
        try:
            payload = jwt.decode(reset_token, self.secret_key, algorithms=[self.algorithm])
            
            if payload.get("type") != "reset":
                raise ValueError("令牌类型错误")
            
            user_id = int(payload.get("sub"))
            user = await self.get_user_by_id(db, user_id)
            
            if not user:
                return False
            
            # 更新密码
            user.hashed_password = self._hash_password(new_password)
            user.updated_at = datetime.utcnow()
            db.commit()
            
            return True
            
        except Exception:
            return False
    
    async def update_user_permissions(
        self, 
        db: Session, 
        user_id: int, 
        permissions: Dict[str, Any]
    ) -> bool:
        """更新用户权限"""
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return False
        
        user.permissions = permissions
        user.updated_at = datetime.utcnow()
        db.commit()
        
        return True
    
    async def get_user_activity(
        self, 
        db: Session, 
        user_id: int, 
        days: int = 30
    ) -> Dict[str, Any]:
        """获取用户活动统计"""
        user = await self.get_user_by_id(db, user_id)
        if not user:
            return {}
        
        # 这里应该查询用户的活动记录
        # 暂时返回模拟数据
        return {
            "user_id": user_id,
            "login_count": 0,
            "last_login": user.last_login_at,
            "briefs_created": 0,
            "recommendations_generated": 0,
            "period_days": days
        }
    
    def _hash_password(self, password: str) -> str:
        """加密密码"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, password: str, hashed_password: str) -> bool:
        """验证密码"""
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )
    
    def _generate_reset_token(self, user_id: int) -> str:
        """生成密码重置令牌"""
        expire = datetime.utcnow() + timedelta(hours=1)  # 1小时有效期
        payload = {
            "sub": str(user_id),
            "exp": expire,
            "type": "reset"
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    async def check_user_permission(
        self, 
        user: User, 
        permission: str
    ) -> bool:
        """检查用户权限"""
        if not user.is_active:
            return False
        
        # 超级管理员拥有所有权限
        if user.role == "admin":
            return True
        
        # 检查具体权限
        if user.permissions and permission in user.permissions:
            return user.permissions[permission]
        
        # 默认权限设置
        default_permissions = {
            "user": {
                "read_briefs": True,
                "create_briefs": True,
                "update_own_briefs": True,
                "delete_own_briefs": True,
                "generate_recommendations": True,
                "view_bloggers": True
            },
            "manager": {
                "read_briefs": True,
                "create_briefs": True,
                "update_briefs": True,
                "delete_briefs": True,
                "generate_recommendations": True,
                "view_bloggers": True,
                "manage_bloggers": True,
                "view_users": True
            }
        }
        
        role_permissions = default_permissions.get(user.role, {})
        return role_permissions.get(permission, False)