"""Auth0 API client and management"""

import requests
import logging
import time
import random
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from urllib.parse import urljoin
from functools import wraps

from .models import User, Organization, OrganizationMember
from .scope_checker import ScopeChecker
from config.rate_limits import get_rate_limit_config


class Auth0Client:
    """Auth0 Management API client"""
    
    def __init__(self, domain: Optional[str] = None, 
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None):
        """Initialize Auth0 client
        
        Args:
            domain: Auth0 tenant domain
            client_id: Management API client ID
            client_secret: Management API client secret
        """
        self.access_token = None
        self.token_expires_at = None
        self.api_base_url = None
        self.available_scopes = set()
        self.logger = logging.getLogger(__name__)
        
        # Load rate limiting configuration
        rate_config = get_rate_limit_config()
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = rate_config['min_request_interval']
        self.max_request_interval = rate_config['max_request_interval']
        self.rate_limit_reset_time = 0
        self.consecutive_429_errors = 0
        self.max_retries = rate_config['max_retries']
        self.backoff_base = rate_config['backoff_base']
        self.max_backoff = rate_config['max_backoff']
        self.jitter_max = rate_config.get('jitter_max', 0.1)
        
        # Caching
        self.cache = {}
        self.cache_ttl = rate_config['cache_ttl']
        
        # Track rate limit headers and request counts
        self.rate_limit_remaining = None
        self.rate_limit_reset = None
        self.rate_limit_limit = None
        
        # Request tracking for proactive rate limiting
        self.request_timestamps = []  # Track last N request times
        self.request_window = 60  # Track requests in 60 second window
        
        # Tenant type configuration
        self.tenant_type = "free"  # Default to free tier for safety
        self.requests_per_second = rate_config['requests_per_second']
        self.requests_per_minute = rate_config['requests_per_minute']
        
        if domain:
            # Clean domain - remove https:// if present
            if domain.startswith('https://'):
                domain = domain[8:]
            elif domain.startswith('http://'):
                domain = domain[7:]
            
            self.domain = domain
            self.api_base_url = f"https://{domain}/api/v2/"
        else:
            self.domain = None
        
        self.client_id = client_id
        self.client_secret = client_secret
    
    def set_credentials(self, domain: str, client_id: str, client_secret: str):
        """Set Auth0 credentials
        
        Args:
            domain: Auth0 tenant domain
            client_id: Management API client ID
            client_secret: Management API client secret
        """
        # Clean domain - remove https:// if present
        if domain.startswith('https://'):
            domain = domain[8:]
        elif domain.startswith('http://'):
            domain = domain[7:]
        
        self.domain = domain
        self.client_id = client_id
        self.client_secret = client_secret
        self.api_base_url = f"https://{domain}/api/v2/"
        self.access_token = None
        self.token_expires_at = None
    
    def get_access_token(self) -> str:
        """Get or refresh Management API access token
        
        Returns:
            Access token string
            
        Raises:
            ValueError: If credentials not configured
            requests.RequestException: If token request fails
        """
        # Check if token is still valid
        if self.access_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at:
                return self.access_token
        
        # Validate credentials
        if not all([self.domain, self.client_id, self.client_secret]):
            raise ValueError("Auth0 credentials not configured")
        
        # Request new token
        token_url = f"https://{self.domain}/oauth/token"
        payload = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "audience": f"https://{self.domain}/api/v2/"
        }
        
        try:
            response = requests.post(token_url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            self.access_token = data['access_token']
            expires_in = data.get('expires_in', 86400)
            # Set expiration 60 seconds before actual expiry for safety
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in - 60)
            
            # Extract and store available scopes
            self.available_scopes = ScopeChecker.decode_token_scopes(self.access_token)
            if self.available_scopes:
                self.logger.info(f"Token has scopes: {', '.join(self.available_scopes)}")
            else:
                self.logger.warning("No scopes found in token")
            
            self.logger.info("Successfully obtained Auth0 access token")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to get access token: {e}")
            raise
    
    def _should_throttle(self) -> tuple[bool, float]:
        """Check if we should throttle requests proactively
        
        Returns:
            Tuple of (should_throttle, wait_time_seconds)
        """
        current_time = time.time()
        
        # Clean old timestamps (older than window)
        self.request_timestamps = [
            ts for ts in self.request_timestamps 
            if current_time - ts < self.request_window
        ]
        
        # Check requests per second
        recent_second = [
            ts for ts in self.request_timestamps 
            if current_time - ts < 1
        ]
        if len(recent_second) >= self.requests_per_second:
            wait_time = 1.0 - (current_time - recent_second[0])
            return True, wait_time
        
        # Check requests per minute
        if len(self.request_timestamps) >= self.requests_per_minute:
            wait_time = self.request_window - (current_time - self.request_timestamps[0])
            return True, wait_time
        
        # Check if we're approaching rate limit based on headers
        if self.rate_limit_remaining is not None:
            # If less than 20% remaining, slow down significantly
            if self.rate_limit_limit and self.rate_limit_remaining < self.rate_limit_limit * 0.2:
                # Calculate time until reset
                if self.rate_limit_reset:
                    time_until_reset = max(0, self.rate_limit_reset - current_time)
                    if time_until_reset > 0 and self.rate_limit_remaining > 0:
                        # Space out remaining requests evenly
                        optimal_interval = time_until_reset / self.rate_limit_remaining
                        last_request_ago = current_time - self.last_request_time if self.last_request_time else 999
                        if last_request_ago < optimal_interval:
                            return True, optimal_interval - last_request_ago
            
            # Critical: less than 5 requests remaining
            if self.rate_limit_remaining <= 5:
                self.logger.warning(f"CRITICAL: Only {self.rate_limit_remaining} requests remaining!")
                # Wait longer between requests
                return True, 2.0
        
        return False, 0
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make authenticated request to Auth0 Management API with proactive rate limiting
        
        Args:
            method: HTTP method
            endpoint: API endpoint path
            **kwargs: Additional request parameters
            
        Returns:
            Response data (dict or list)
            
        Raises:
            ValueError: If domain not configured
            requests.RequestException: If request fails
        """
        if not self.api_base_url:
            raise ValueError("Auth0 domain not configured")
        
        # Check cache for GET requests
        if method == "GET":
            cache_key = f"{endpoint}:{str(kwargs.get('params', {}))}"
            cached_data = self._get_cached(cache_key)
            if cached_data is not None:
                self.logger.debug(f"Cache hit for {cache_key}")
                return cached_data
        
        # Proactive rate limit check
        should_throttle, wait_time = self._should_throttle()
        if should_throttle:
            self.logger.info(f"Proactively throttling: waiting {wait_time:.2f}s to avoid rate limit")
            time.sleep(wait_time)
        
        # Implement rate limiting
        current_time = time.time()
        
        # If we're in rate limit cooldown period, wait
        if current_time < self.rate_limit_reset_time:
            wait_time = self.rate_limit_reset_time - current_time
            self.logger.info(f"Rate limited, waiting {wait_time:.1f}s")
            time.sleep(wait_time)
            current_time = time.time()
        
        # Ensure minimum interval between requests with jitter
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            # Add jitter to prevent thundering herd
            jitter = random.uniform(0, self.jitter_max)
            time.sleep(sleep_time + jitter)
        
        # Get access token
        token = self.get_access_token()
        
        # Prepare headers
        headers = kwargs.pop('headers', {})
        headers['Authorization'] = f"Bearer {token}"
        headers['Content-Type'] = 'application/json'
        
        # Build URL
        url = urljoin(self.api_base_url, endpoint)
        
        # Set timeout if not specified
        if 'timeout' not in kwargs:
            kwargs['timeout'] = 30
        
        # Retry logic with exponential backoff
        retry_count = 0
        
        while retry_count <= self.max_retries:
            try:
                self.last_request_time = time.time()
                response = requests.request(method, url, headers=headers, **kwargs)
                
                # Handle rate limiting (429 Too Many Requests)
                if response.status_code == 429:
                    self.consecutive_429_errors += 1
                    retry_after = int(response.headers.get('X-RateLimit-Reset', 
                                                           response.headers.get('Retry-After', 60)))
                    
                    # Exponential backoff with jitter
                    backoff_time = min(self.backoff_base ** self.consecutive_429_errors, self.max_backoff)
                    # Add jitter (10-20% of backoff time)
                    jitter = random.uniform(0.1, 0.2) * backoff_time
                    wait_time = max(retry_after, backoff_time + jitter)
                    
                    self.logger.warning(f"Rate limit hit (429), waiting {wait_time:.1f}s before retry (includes jitter)")
                    self.rate_limit_reset_time = time.time() + wait_time
                    
                    # Increase minimum request interval
                    self.min_request_interval = min(self.min_request_interval * 2, self.max_request_interval)
                    
                    if retry_count < self.max_retries:
                        time.sleep(wait_time)
                        retry_count += 1
                        continue
                    else:
                        raise requests.exceptions.RequestException(f"Rate limit exceeded after {self.max_retries} retries")
                
                # Track successful request
                self.request_timestamps.append(time.time())
                
                # Track rate limit headers
                if 'X-RateLimit-Limit' in response.headers:
                    self.rate_limit_limit = int(response.headers['X-RateLimit-Limit'])
                
                if 'X-RateLimit-Remaining' in response.headers:
                    self.rate_limit_remaining = int(response.headers['X-RateLimit-Remaining'])
                    
                    # Log warnings at different thresholds
                    if self.rate_limit_limit:
                        percentage = (self.rate_limit_remaining / self.rate_limit_limit) * 100
                        if percentage <= 10:
                            self.logger.error(f"⚠️ CRITICAL: Only {self.rate_limit_remaining}/{self.rate_limit_limit} requests remaining ({percentage:.1f}%)")
                        elif percentage <= 20:
                            self.logger.warning(f"⚠️ WARNING: {self.rate_limit_remaining}/{self.rate_limit_limit} requests remaining ({percentage:.1f}%)")
                        elif percentage <= 50:
                            self.logger.info(f"Rate limit: {self.rate_limit_remaining}/{self.rate_limit_limit} requests remaining")
                
                if 'X-RateLimit-Reset' in response.headers:
                    self.rate_limit_reset = int(response.headers['X-RateLimit-Reset'])
                
                # Reset consecutive 429 errors on success
                if response.status_code != 429:
                    self.consecutive_429_errors = 0
                    # Gradually decrease minimum request interval on success if we have headroom
                    if self.rate_limit_remaining is None or self.rate_limit_remaining > 50:
                        self.min_request_interval = max(self.min_request_interval * 0.9, 0.5)  # Min 500ms for free tier
                
                response.raise_for_status()
                
                # Return JSON if response has content
                result = {}
                if response.content:
                    result = response.json()
                
                # Cache successful GET requests
                if method == "GET" and response.status_code == 200:
                    cache_key = f"{endpoint}:{str(kwargs.get('params', {}))}"
                    self._set_cached(cache_key, result)
                
                return result
                
            except requests.exceptions.RequestException as e:
                # Check if we have a response and if it's a 429 error
                if hasattr(e, 'response') and e.response is not None and e.response.status_code == 429:
                    if retry_count < self.max_retries:
                        retry_count += 1
                        # Handle 429 in exception with jitter
                        self.consecutive_429_errors += 1
                        backoff_time = min(self.backoff_base ** self.consecutive_429_errors, self.max_backoff)
                        jitter = random.uniform(0.1, 0.2) * backoff_time
                        wait_time = backoff_time + jitter
                        self.logger.warning(f"Rate limit hit in exception (429), waiting {wait_time:.1f}s before retry")
                        time.sleep(wait_time)
                        continue
                
                # Log and re-raise for non-429 errors or after max retries
                self.logger.error(f"API request failed: {method} {endpoint} - {e}")
                if hasattr(e, 'response') and e.response is not None:
                    self.logger.error(f"Response: {e.response.text}")
                raise
        
        raise requests.exceptions.RequestException(f"Failed after {self.max_retries} retries")
    
    def _get_cached(self, key: str) -> Optional[Any]:
        """Get cached data if not expired
        
        Args:
            key: Cache key
            
        Returns:
            Cached data or None if not found/expired
        """
        if key in self.cache:
            data, timestamp = self.cache[key]
            if time.time() - timestamp < self.cache_ttl:
                return data
            else:
                del self.cache[key]
        return None
    
    def _set_cached(self, key: str, data: Any):
        """Store data in cache
        
        Args:
            key: Cache key
            data: Data to cache
        """
        self.cache[key] = (data, time.time())
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()
        self.logger.info("Cache cleared")
    
    def can_make_requests(self, count: int = 1) -> tuple[bool, str]:
        """Check if we can safely make N requests without hitting rate limit
        
        Args:
            count: Number of requests we want to make
            
        Returns:
            Tuple of (can_proceed, message)
        """
        current_time = time.time()
        
        # Check recent requests
        recent_minute = len([
            ts for ts in self.request_timestamps 
            if current_time - ts < 60
        ])
        
        # Check if adding these requests would exceed minute limit
        if recent_minute + count > self.requests_per_minute:
            wait_time = 60 - (current_time - self.request_timestamps[0]) if self.request_timestamps else 60
            return False, f"Would exceed rate limit ({recent_minute + count} > {self.requests_per_minute}/min). Wait {wait_time:.0f}s."
        
        # Check remaining quota from headers
        if self.rate_limit_remaining is not None:
            if self.rate_limit_remaining < count:
                reset_in = max(0, self.rate_limit_reset - current_time) if self.rate_limit_reset else 60
                return False, f"Insufficient API quota: {self.rate_limit_remaining} remaining, need {count}. Reset in {reset_in:.0f}s."
            
            if self.rate_limit_remaining < count * 2:
                # Warning but allow
                return True, f"⚠️ Low quota warning: Only {self.rate_limit_remaining} requests remaining"
        
        # Check cache availability
        cache_available = len(self.cache)
        if cache_available > 0:
            return True, f"✓ Can proceed ({cache_available} cached responses available)"
        
        return True, "✓ Can proceed"
    
    def get_rate_limit_status(self) -> Dict[str, Any]:
        """Get current rate limit status
        
        Returns:
            Dictionary with rate limit information
        """
        current_time = time.time()
        
        # Calculate requests in last minute
        recent_requests = len([
            ts for ts in self.request_timestamps 
            if current_time - ts < 60
        ])
        
        return {
            "remaining": self.rate_limit_remaining,
            "limit": self.rate_limit_limit,
            "reset_time": self.rate_limit_reset,
            "reset_in_seconds": max(0, self.rate_limit_reset - current_time) if self.rate_limit_reset else None,
            "current_interval": self.min_request_interval,
            "consecutive_429s": self.consecutive_429_errors,
            "cache_size": len(self.cache),
            "recent_requests": recent_requests,
            "requests_per_minute_limit": self.requests_per_minute,
            "percentage_used": (1 - (self.rate_limit_remaining / self.rate_limit_limit)) * 100 
                              if self.rate_limit_remaining and self.rate_limit_limit else None
        }
    
    def test_connection(self) -> bool:
        """Test Auth0 connection and credentials
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to get token
            token = self.get_access_token()
            if not token:
                return False
            
            # Check what endpoints we can access based on scopes
            if ScopeChecker.check_user_read_access(self.available_scopes):
                # Try users endpoint if we have user scopes
                params = {"per_page": 1, "page": 0}
                self._make_request("GET", "users", params=params)
            elif ScopeChecker.check_org_read_access(self.available_scopes):
                # Try organizations endpoint if we have org scopes
                params = {"per_page": 1, "page": 0}
                self._make_request("GET", "organizations", params=params)
            else:
                # No read scopes available
                self.logger.warning("No read scopes available, but token is valid")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False
    
    def get_available_features(self) -> Dict[str, bool]:
        """Get available features based on current scopes"""
        return ScopeChecker.get_available_features(self.available_scopes)
    
    def get_missing_scopes(self) -> Dict[str, List[str]]:
        """Get missing scopes by feature"""
        return ScopeChecker.get_missing_scopes(self.available_scopes)
    
    # User management methods
    
    def search_users(self, query: Optional[str] = None, 
                    search_engine: str = "v3",
                    per_page: int = 100) -> List[User]:
        """Search users using Auth0 search
        
        Args:
            query: Lucene query string
            search_engine: Search engine version (v2 or v3)
            per_page: Results per page
            
        Returns:
            List of User objects
        """
        params = {
            "search_engine": search_engine,
            "per_page": per_page,
            "page": 0
        }
        
        if query:
            params["q"] = query
        
        all_users = []
        
        while True:
            try:
                response = self._make_request("GET", "users", params=params)
                
                if isinstance(response, list):
                    users_data = response
                    all_users.extend([User.from_auth0(u) for u in users_data])
                    
                    # Check if we got all results
                    if len(users_data) < per_page:
                        break
                    
                    params['page'] += 1
                else:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error fetching users page {params['page']}: {e}")
                break
        
        self.logger.info(f"Fetched {len(all_users)} users")
        return all_users
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get a specific user by ID
        
        Args:
            user_id: User ID
            
        Returns:
            User object or None if not found
        """
        try:
            response = self._make_request("GET", f"users/{user_id}")
            return User.from_auth0(response)
        except Exception as e:
            self.logger.error(f"Error fetching user {user_id}: {e}")
            return None
    
    def delete_users(self, user_ids: List[str]) -> Dict[str, bool]:
        """Delete multiple users
        
        Args:
            user_ids: List of user IDs to delete
            
        Returns:
            Dictionary mapping user_id to success status
        """
        results = {}
        
        for user_id in user_ids:
            try:
                self._make_request("DELETE", f"users/{user_id}")
                results[user_id] = True
                self.logger.info(f"Deleted user: {user_id}")
            except Exception as e:
                results[user_id] = False
                self.logger.error(f"Failed to delete user {user_id}: {e}")
        
        return results
    
    def block_user(self, user_id: str, blocked: bool = True) -> bool:
        """Block or unblock a user
        
        Args:
            user_id: User ID
            blocked: True to block, False to unblock
            
        Returns:
            True if successful
        """
        try:
            self._make_request("PATCH", f"users/{user_id}", json={"blocked": blocked})
            action = "blocked" if blocked else "unblocked"
            self.logger.info(f"User {user_id} {action}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to block/unblock user {user_id}: {e}")
            return False
    
    def update_user(self, user_id: str, data: Dict[str, Any]) -> bool:
        """Update user properties
        
        Args:
            user_id: User ID
            data: Data to update (e.g., {'email_verified': True, 'blocked': False})
            
        Returns:
            True if successful
        """
        try:
            self._make_request("PATCH", f"users/{user_id}", json=data)
            self.logger.info(f"Updated user {user_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to update user {user_id}: {e}")
            return False
    
    def update_user_metadata(self, user_id: str, 
                           metadata: Dict[str, Any],
                           is_app_metadata: bool = False) -> bool:
        """Update user metadata
        
        Args:
            user_id: User ID
            metadata: Metadata dictionary
            is_app_metadata: True for app_metadata, False for user_metadata
            
        Returns:
            True if successful
        """
        try:
            key = "app_metadata" if is_app_metadata else "user_metadata"
            self._make_request("PATCH", f"users/{user_id}", json={key: metadata})
            self.logger.info(f"Updated {key} for user {user_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to update metadata for user {user_id}: {e}")
            return False
    
    # Organization management methods
    
    def get_organizations(self, per_page: int = 100) -> List[Organization]:
        """Get all organizations
        
        Args:
            per_page: Results per page
            
        Returns:
            List of Organization objects
        """
        params = {
            "per_page": per_page,
            "page": 0
        }
        
        all_orgs = []
        
        while True:
            try:
                response = self._make_request("GET", "organizations", params=params)
                
                if isinstance(response, list):
                    orgs_data = response
                    all_orgs.extend([Organization.from_auth0(o) for o in orgs_data])
                    
                    if len(orgs_data) < per_page:
                        break
                    
                    params['page'] += 1
                else:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error fetching organizations: {e}")
                break
        
        self.logger.info(f"Fetched {len(all_orgs)} organizations")
        return all_orgs
    
    def get_organization_members(self, org_id: str, use_cache: bool = True) -> List[OrganizationMember]:
        """Get members of an organization with caching
        
        Args:
            org_id: Organization ID
            use_cache: Whether to use cached data if available
            
        Returns:
            List of OrganizationMember objects
        """
        # Check cache first for member counts
        cache_key = f"org_members:{org_id}"
        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                return cached
        
        params = {
            "per_page": 100,
            "page": 0
        }
        
        members = []
        
        while True:
            try:
                response = self._make_request("GET", f"organizations/{org_id}/members", params=params)
                
                if isinstance(response, list):
                    members_data = response
                    members.extend([OrganizationMember.from_auth0(m) for m in members_data])
                    
                    if len(members_data) < params['per_page']:
                        break
                    
                    params['page'] += 1
                else:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error fetching organization members: {e}")
                # Return partial results if we have any
                if members:
                    self.logger.info(f"Returning {len(members)} members fetched before error")
                break
        
        # Cache the result
        if members or not members:  # Cache even empty results
            self._set_cached(cache_key, members)
        
        return members
    
    def delete_organization(self, org_id: str) -> bool:
        """Delete an organization
        
        Args:
            org_id: Organization ID
            
        Returns:
            True if successful
        """
        try:
            self._make_request("DELETE", f"organizations/{org_id}")
            self.logger.info(f"Deleted organization: {org_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to delete organization {org_id}: {e}")
            return False
    
    def add_organization_member(self, org_id: str, user_id: str) -> bool:
        """Add a member to an organization
        
        Args:
            org_id: Organization ID
            user_id: User ID
            
        Returns:
            True if successful
        """
        try:
            self._make_request("POST", f"organizations/{org_id}/members", 
                             json={"members": [user_id]})
            self.logger.info(f"Added user {user_id} to organization {org_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to add member to organization: {e}")
            return False
    
    def remove_organization_member(self, org_id: str, user_id: str) -> bool:
        """Remove a member from an organization
        
        Args:
            org_id: Organization ID
            user_id: User ID
            
        Returns:
            True if successful
        """
        try:
            self._make_request("DELETE", f"organizations/{org_id}/members/{user_id}")
            self.logger.info(f"Removed user {user_id} from organization {org_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to remove member from organization: {e}")
            return False