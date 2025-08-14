"""Scope checking utilities for Auth0 Manager"""

from typing import Set, List, Dict, Any
import base64
import json


class ScopeChecker:
    """Check and validate Auth0 scopes"""
    
    # Required scopes for different features
    USER_READ_SCOPES = {'read:users', 'read:user_idp_tokens'}
    USER_WRITE_SCOPES = {'update:users', 'delete:users'}
    ORG_READ_SCOPES = {'read:organizations', 'read:organization_members'}
    ORG_WRITE_SCOPES = {'delete:organizations', 'create:organization_members', 'delete:organization_members'}
    
    @staticmethod
    def decode_token_scopes(token: str) -> Set[str]:
        """Extract scopes from JWT token"""
        try:
            parts = token.split('.')
            if len(parts) >= 2:
                payload = parts[1]
                # Add padding if needed
                padding = 4 - len(payload) % 4
                if padding != 4:
                    payload += '=' * padding
                
                decoded = base64.urlsafe_b64decode(payload)
                claims = json.loads(decoded)
                
                # Get scopes from token
                scope_string = claims.get('scope', '')
                if scope_string:
                    return set(scope_string.split())
                
                # Also check permissions field
                permissions = claims.get('permissions', [])
                if permissions:
                    return set(permissions)
                
        except Exception:
            pass
        
        return set()
    
    @staticmethod
    def check_user_read_access(scopes: Set[str]) -> bool:
        """Check if user read access is available"""
        return bool(scopes & ScopeChecker.USER_READ_SCOPES)
    
    @staticmethod
    def check_user_write_access(scopes: Set[str]) -> bool:
        """Check if user write access is available"""
        return 'update:users' in scopes or 'delete:users' in scopes
    
    @staticmethod
    def check_org_read_access(scopes: Set[str]) -> bool:
        """Check if organization read access is available"""
        return 'read:organizations' in scopes
    
    @staticmethod
    def check_org_write_access(scopes: Set[str]) -> bool:
        """Check if organization write access is available"""
        return 'delete:organizations' in scopes
    
    @staticmethod
    def get_missing_scopes(current_scopes: Set[str]) -> Dict[str, List[str]]:
        """Get list of missing scopes by feature"""
        missing = {}
        
        # Check user scopes
        user_read_missing = ScopeChecker.USER_READ_SCOPES - current_scopes
        if user_read_missing:
            missing['User Management (Read)'] = list(user_read_missing)
        
        user_write_missing = {'update:users', 'delete:users'} - current_scopes
        if user_write_missing:
            missing['User Management (Write)'] = list(user_write_missing)
        
        # Check org scopes
        org_read_missing = ScopeChecker.ORG_READ_SCOPES - current_scopes
        if org_read_missing:
            missing['Organization Management (Read)'] = list(org_read_missing)
        
        org_write_missing = {'delete:organizations'} - current_scopes
        if org_write_missing:
            missing['Organization Management (Write)'] = list(org_write_missing)
        
        return missing
    
    @staticmethod
    def get_available_features(scopes: Set[str]) -> Dict[str, bool]:
        """Get dictionary of available features based on scopes"""
        return {
            'view_users': ScopeChecker.check_user_read_access(scopes),
            'manage_users': ScopeChecker.check_user_write_access(scopes),
            'view_organizations': ScopeChecker.check_org_read_access(scopes),
            'manage_organizations': ScopeChecker.check_org_write_access(scopes),
        }