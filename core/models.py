"""Data models for Auth0 Manager"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from datetime import datetime


@dataclass
class User:
    """Auth0 User model"""
    
    user_id: str
    email: str
    name: str
    created_at: str
    last_login: Optional[str] = None
    email_verified: bool = False
    blocked: bool = False
    app_metadata: Dict[str, Any] = field(default_factory=dict)
    user_metadata: Dict[str, Any] = field(default_factory=dict)
    picture: Optional[str] = None
    connection: Optional[str] = None
    
    @classmethod
    def from_auth0(cls, data: Dict[str, Any]) -> 'User':
        """Create User from Auth0 response"""
        return cls(
            user_id=data.get('user_id', ''),
            email=data.get('email', ''),
            name=data.get('name', ''),
            created_at=data.get('created_at', ''),
            last_login=data.get('last_login'),
            email_verified=data.get('email_verified', False),
            blocked=data.get('blocked', False),
            app_metadata=data.get('app_metadata', {}),
            user_metadata=data.get('user_metadata', {}),
            picture=data.get('picture'),
            connection=data.get('identities', [{}])[0].get('connection') if data.get('identities') else None
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'name': self.name,
            'created_at': self.created_at,
            'last_login': self.last_login,
            'email_verified': self.email_verified,
            'blocked': self.blocked,
            'connection': self.connection
        }
    
    @property
    def created_date(self) -> str:
        """Get formatted creation date"""
        if self.created_at:
            try:
                dt = datetime.fromisoformat(self.created_at.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d')
            except:
                return self.created_at[:10] if len(self.created_at) >= 10 else self.created_at
        return ''
    
    @property
    def last_login_date(self) -> str:
        """Get formatted last login date"""
        if self.last_login:
            try:
                dt = datetime.fromisoformat(self.last_login.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d')
            except:
                return self.last_login[:10] if len(self.last_login) >= 10 else self.last_login
        return 'Never'


@dataclass
class Organization:
    """Auth0 Organization model"""
    
    id: str
    name: str
    display_name: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    branding: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_auth0(cls, data: Dict[str, Any]) -> 'Organization':
        """Create Organization from Auth0 response"""
        return cls(
            id=data.get('id', ''),
            name=data.get('name', ''),
            display_name=data.get('display_name', ''),
            metadata=data.get('metadata', {}),
            branding=data.get('branding', {})
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'metadata': self.metadata
        }


@dataclass
class OrganizationMember:
    """Organization member model"""
    
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    
    @classmethod
    def from_auth0(cls, data: Dict[str, Any]) -> 'OrganizationMember':
        """Create member from Auth0 response"""
        return cls(
            user_id=data.get('user_id', ''),
            email=data.get('email', ''),
            name=data.get('name', ''),
            picture=data.get('picture')
        )


class QueryBuilder:
    """Helper class to build Auth0 search queries"""
    
    @staticmethod
    def email_wildcard(pattern: str) -> str:
        """Build email wildcard query"""
        pattern = pattern.strip().replace("*", "")
        return f'email:*{pattern}*' if pattern else ''
    
    @staticmethod
    def email_regex(pattern: str) -> str:
        """Build email regex query"""
        return f'email:/{pattern}/' if pattern else ''
    
    @staticmethod
    def name_wildcard(pattern: str) -> str:
        """Build name wildcard query"""
        pattern = pattern.strip().replace("*", "")
        return f'name:*{pattern}*' if pattern else ''
    
    @staticmethod
    def name_regex(pattern: str) -> str:
        """Build name regex query"""
        return f'name:/{pattern}/' if pattern else ''
    
    @staticmethod
    def created_after(date: str) -> str:
        """Build created after date query"""
        return f'created_at:[{date} TO *]'
    
    @staticmethod
    def created_before(date: str) -> str:
        """Build created before date query"""
        return f'created_at:[* TO {date}]'
    
    @staticmethod
    def last_login_after(date: str) -> str:
        """Build last login after date query"""
        return f'last_login:[{date} TO *]'
    
    @staticmethod
    def last_login_before(date: str) -> str:
        """Build last login before date query"""
        return f'last_login:[* TO {date}]'
    
    @staticmethod
    def combine_queries(queries: List[str], operator: str = "AND") -> str:
        """Combine multiple queries with operator"""
        valid_queries = [q for q in queries if q]
        if not valid_queries:
            return ""
        if len(valid_queries) == 1:
            return valid_queries[0]
        return f" {operator} ".join(f"({q})" for q in valid_queries)