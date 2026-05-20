"""
User Authentication and Authorization System
Supports subscription tiers and access control
"""

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


class SubscriptionTier(Enum):
    """Subscription tiers"""
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class UserRole(Enum):
    """User roles"""
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


@dataclass
class User:
    """User data"""
    user_id: str
    email: str
    username: str
    password_hash: str
    role: UserRole = UserRole.USER
    tier: SubscriptionTier = SubscriptionTier.FREE
    
    # Subscription info
    subscription_start: Optional[datetime] = None
    subscription_end: Optional[datetime] = None
    
    # Usage tracking
    monthly_quota: int = 0
    monthly_used: int = 0
    total_usage: int = 0
    
    # Profile
    created_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    is_active: bool = True
    
    # API access
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert user to dictionary"""
        data = {
            "user_id": self.user_id,
            "email": self.email,
            "username": self.username,
            "role": self.role.value,
            "tier": self.tier.value,
            "subscription_start": self.subscription_start.isoformat() if self.subscription_start else None,
            "subscription_end": self.subscription_end.isoformat() if self.subscription_end else None,
            "monthly_quota": self.monthly_quota,
            "monthly_used": self.monthly_used,
            "total_usage": self.total_usage,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "is_active": self.is_active,
            "metadata": self.metadata
        }
        
        if include_sensitive:
            data["api_key"] = self.api_key
            
        return data
    
    def has_active_subscription(self) -> bool:
        """Check if user has active subscription"""
        if self.tier == SubscriptionTier.FREE:
            return True
        if not self.subscription_end:
            return False
        return datetime.now() < self.subscription_end
    
    def get_remaining_quota(self) -> int:
        """Get remaining monthly quota"""
        return max(0, self.monthly_quota - self.monthly_used)
    
    def can_use_service(self, cost: int = 1) -> bool:
        """Check if user can use service"""
        if not self.is_active:
            return False
        if not self.has_active_subscription():
            return False
        return self.get_remaining_quota() >= cost


class AuthManager:
    """
    Authentication and authorization manager
    """
    
    # Subscription tier configurations
    TIER_CONFIG = {
        SubscriptionTier.FREE: {
            "monthly_quota": 10,
            "max_papers": 10,
            "features": ["basic_analysis", "literature_search"],
            "price": 0
        },
        SubscriptionTier.BASIC: {
            "monthly_quota": 100,
            "max_papers": 50,
            "features": ["basic_analysis", "literature_search", "paper_generation"],
            "price": 99  # CNY per month
        },
        SubscriptionTier.PRO: {
            "monthly_quota": 500,
            "max_papers": 200,
            "features": ["basic_analysis", "literature_search", "paper_generation", 
                        "experiment_design", "priority_support"],
            "price": 299  # CNY per month
        },
        SubscriptionTier.ENTERPRISE: {
            "monthly_quota": -1,  # Unlimited
            "max_papers": 1000,
            "features": ["all_features", "api_access", "custom_integration", 
                        "dedicated_support", "sla_guarantee"],
            "price": 999  # CNY per month
        }
    }
    
    def __init__(self):
        # User storage (use database in production)
        self._users: Dict[str, User] = {}
        self._email_to_user: Dict[str, str] = {}  # email -> user_id
        self._api_key_to_user: Dict[str, str] = {}  # api_key -> user_id
        
        # Session management
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._session_timeout = timedelta(hours=24)
    
    def register_user(
        self,
        email: str,
        username: str,
        password: str,
        tier: SubscriptionTier = SubscriptionTier.FREE
    ) -> Optional[User]:
        """
        Register a new user
        
        Args:
            email: User email
            username: Username
            password: Plain text password
            tier: Subscription tier
            
        Returns:
            Created user or None if email exists
        """
        if email in self._email_to_user:
            logger.warning(f"Email already registered: {email}")
            return None
        
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        password_hash = self._hash_password(password)
        
        # Generate API credentials
        api_key = f"bio_{secrets.token_urlsafe(32)}"
        api_secret = secrets.token_urlsafe(32)
        
        # Get tier config
        tier_config = self.TIER_CONFIG.get(tier, self.TIER_CONFIG[SubscriptionTier.FREE])
        
        user = User(
            user_id=user_id,
            email=email,
            username=username,
            password_hash=password_hash,
            tier=tier,
            monthly_quota=tier_config["monthly_quota"],
            api_key=api_key,
            api_secret=api_secret
        )
        
        self._users[user_id] = user
        self._email_to_user[email] = user_id
        self._api_key_to_user[api_key] = user_id
        
        logger.info(f"User registered: {user_id}, email: {email}")
        return user
    
    def authenticate_user(self, email: str, password: str) -> Optional[str]:
        """
        Authenticate user and return session token
        
        Args:
            email: User email
            password: Plain text password
            
        Returns:
            Session token or None if authentication fails
        """
        user_id = self._email_to_user.get(email)
        if not user_id:
            return None
        
        user = self._users.get(user_id)
        if not user or not user.is_active:
            return None
        
        if not self._verify_password(password, user.password_hash):
            return None
        
        # Update last login
        user.last_login = datetime.now()
        
        # Create session
        session_token = secrets.token_urlsafe(32)
        self._sessions[session_token] = {
            "user_id": user_id,
            "created_at": datetime.now(),
            "expires_at": datetime.now() + self._session_timeout
        }
        
        logger.info(f"User authenticated: {user_id}")
        return session_token
    
    def authenticate_api_key(self, api_key: str) -> Optional[User]:
        """Authenticate using API key"""
        user_id = self._api_key_to_user.get(api_key)
        if not user_id:
            return None
        return self._users.get(user_id)
    
    def validate_session(self, session_token: str) -> Optional[User]:
        """Validate session token and return user"""
        session = self._sessions.get(session_token)
        if not session:
            return None
        
        if datetime.now() > session["expires_at"]:
            del self._sessions[session_token]
            return None
        
        user_id = session["user_id"]
        return self._users.get(user_id)
    
    def logout(self, session_token: str):
        """Logout user"""
        if session_token in self._sessions:
            del self._sessions[session_token]
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self._users.get(user_id)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        user_id = self._email_to_user.get(email)
        if user_id:
            return self._users.get(user_id)
        return None
    
    def update_user_tier(
        self,
        user_id: str,
        tier: SubscriptionTier,
        duration_months: int = 1
    ) -> bool:
        """Update user subscription tier"""
        user = self._users.get(user_id)
        if not user:
            return False
        
        tier_config = self.TIER_CONFIG.get(tier)
        if not tier_config:
            return False
        
        user.tier = tier
        user.monthly_quota = tier_config["monthly_quota"]
        user.subscription_start = datetime.now()
        user.subscription_end = datetime.now() + timedelta(days=30 * duration_months)
        
        logger.info(f"User {user_id} upgraded to {tier.value}")
        return True
    
    def record_usage(self, user_id: str, cost: int = 1) -> bool:
        """Record service usage"""
        user = self._users.get(user_id)
        if not user:
            return False
        
        if not user.can_use_service(cost):
            return False
        
        user.monthly_used += cost
        user.total_usage += cost
        
        return True
    
    def reset_monthly_usage(self):
        """Reset monthly usage for all users (call at month start)"""
        for user in self._users.values():
            user.monthly_used = 0
            # Update quota based on current tier
            tier_config = self.TIER_CONFIG.get(user.tier, self.TIER_CONFIG[SubscriptionTier.FREE])
            user.monthly_quota = tier_config["monthly_quota"]
        
        logger.info("Monthly usage reset for all users")
    
    def regenerate_api_key(self, user_id: str) -> Optional[str]:
        """Regenerate API key for user"""
        user = self._users.get(user_id)
        if not user:
            return None
        
        # Remove old API key mapping
        if user.api_key:
            del self._api_key_to_user[user.api_key]
        
        # Generate new API key
        new_api_key = f"bio_{secrets.token_urlsafe(32)}"
        user.api_key = new_api_key
        user.api_secret = secrets.token_urlsafe(32)
        
        self._api_key_to_user[new_api_key] = user_id
        
        logger.info(f"API key regenerated for user: {user_id}")
        return new_api_key
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user password"""
        user = self._users.get(user_id)
        if not user:
            return False
        
        if not self._verify_password(old_password, user.password_hash):
            return False
        
        user.password_hash = self._hash_password(new_password)
        
        # Invalidate all sessions
        sessions_to_remove = [
            token for token, session in self._sessions.items()
            if session["user_id"] == user_id
        ]
        for token in sessions_to_remove:
            del self._sessions[token]
        
        logger.info(f"Password changed for user: {user_id}")
        return True
    
    def deactivate_user(self, user_id: str) -> bool:
        """Deactivate user account"""
        user = self._users.get(user_id)
        if not user:
            return False
        
        user.is_active = False
        
        # Invalidate all sessions
        sessions_to_remove = [
            token for token, session in self._sessions.items()
            if session["user_id"] == user_id
        ]
        for token in sessions_to_remove:
            del self._sessions[token]
        
        logger.info(f"User deactivated: {user_id}")
        return True
    
    def list_users(self, tier: Optional[SubscriptionTier] = None) -> List[User]:
        """List all users, optionally filtered by tier"""
        users = list(self._users.values())
        if tier:
            users = [u for u in users if u.tier == tier]
        return users
    
    def get_tier_info(self, tier: SubscriptionTier) -> Dict[str, Any]:
        """Get tier configuration"""
        return self.TIER_CONFIG.get(tier, {})
    
    def get_all_tiers(self) -> Dict[str, Dict[str, Any]]:
        """Get all tier configurations"""
        return {
            tier.value: config
            for tier, config in self.TIER_CONFIG.items()
        }
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash password using SHA-256 with salt"""
        salt = secrets.token_hex(16)
        pwdhash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}${pwdhash}"
    
    @staticmethod
    def _verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        try:
            salt, stored_hash = hashed.split("$")
            pwdhash = hashlib.sha256((password + salt).encode()).hexdigest()
            return pwdhash == stored_hash
        except ValueError:
            return False
