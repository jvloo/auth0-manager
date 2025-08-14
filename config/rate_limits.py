"""Rate limiting configuration for Auth0 API"""

# Auth0 Official Rate Limits per tenant type
AUTH0_RATE_LIMITS = {
    "free": {
        "requests_per_second": 2,
        "burst_limit": 10,
        "description": "Free and trial tenants"
    },
    "paid": {
        "requests_per_second": 15,
        "burst_limit": 50,
        "description": "Paid tenants"
    },
    "spa": {
        "requests_per_minute_per_user": 10,
        "description": "SPAs using Management API v2"
    }
}

# Default configuration (assumes free tier for safety)
DEFAULT_RATE_LIMITS = {
    # Auth0 Free tier: 2 req/s (120 req/min)
    "requests_per_second": 2,
    "requests_per_minute": 120,
    
    # Minimum time between requests (500ms for free tier = 2 req/s)
    "min_request_interval": 0.5,
    
    # Maximum time between requests when rate limited
    "max_request_interval": 2.0,
    
    # Batch size for bulk operations (stay well under burst limit)
    "batch_size": 5,
    
    # Delay between batches (seconds) - conservative for free tier
    "batch_delay": 1.0,
    
    # Cache TTL in seconds
    "cache_ttl": 60,
    
    # Max retries for 429 errors (Auth0 best practice)
    "max_retries": 3,
    
    # Exponential backoff base (Auth0 recommends doubling)
    "backoff_base": 2,
    
    # Maximum backoff time (seconds)
    "max_backoff": 60,
    
    # Add jitter to prevent thundering herd (0-0.1s random delay)
    "jitter_max": 0.1,
}

# Specific limits by operation type
OPERATION_LIMITS = {
    "user_search": {
        "per_page": 100,
        "max_pages": 50,
    },
    "organization_scan": {
        "batch_size": 5,
        "member_fetch_delay": 0.2,
    },
    "bulk_delete": {
        "batch_size": 10,
        "batch_delay": 1.0,
    },
}

def get_rate_limit_config():
    """Get rate limit configuration"""
    return DEFAULT_RATE_LIMITS.copy()

def get_operation_limit(operation: str):
    """Get limits for specific operation"""
    return OPERATION_LIMITS.get(operation, {})