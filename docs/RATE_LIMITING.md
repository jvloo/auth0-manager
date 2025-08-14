# Proactive Rate Limiting and Performance Optimization

Auth0 Manager implements **proactive** rate limiting to **prevent** 429 errors rather than handling them after they occur. The system monitors API usage in real-time and stops operations before hitting limits.

## Rate Limits

### Auth0 API Limits

Auth0 enforces the following rate limits for Management API v2:

- **Free Tier**: 1,000 requests per minute
- **Developer**: 5,000 requests per minute  
- **Professional**: 15,000 requests per minute
- **Enterprise**: Custom limits

### Proactive Implementation

Auth0 Manager **prevents** rate limit errors through:

1. **Pre-Flight Checks**
   - Estimates API calls needed before operations
   - Blocks operations that would exceed limits
   - Shows warnings when quota is low

2. **Real-Time Monitoring**
   - Tracks `X-RateLimit-Remaining` header
   - Monitors requests per second/minute locally
   - Visual indicators show quota status

3. **Emergency Stop Mechanism**
   - Automatically stops operations when quota < 10
   - Preserves remaining API calls for critical operations
   - Shows progress of partial completion

4. **Smart Caching**
   - GET requests cached for 60 seconds
   - Organization member counts cached
   - Reduces API calls by 70-90% on subsequent operations

5. **Adaptive Pacing**
   - Automatically adjusts request intervals
   - Slows down when approaching limits
   - Speeds up when quota is plentiful

6. **Batch Processing with Intelligence**
   - Organizations processed in small batches
   - Real-time quota checking between batches
   - Graceful degradation under pressure

## Features

### Automatic Rate Limit Handling

When Auth0 returns a 429 (Too Many Requests) error:

1. App reads the `Retry-After` header
2. Applies exponential backoff calculation
3. Waits the longer of the two values
4. Retries the request automatically
5. Shows progress to user during wait

### Cache Management

#### Automatic Caching
- All successful GET requests are cached
- Cache expires after 60 seconds
- Subsequent identical requests use cache

#### Manual Cache Control
- **Clear Cache** button in Organization tab
- Clears all cached API responses
- Forces fresh data on next scan

### Progress Indicators

During rate limiting:
- Status bar shows "Rate limited, waiting X seconds..."
- Progress bar indicates activity
- Operation continues automatically after wait

## Configuration

Rate limits can be configured in `config/rate_limits.py`:

```python
DEFAULT_RATE_LIMITS = {
    "requests_per_minute": 1000,      # Auth0 limit
    "min_request_interval": 0.1,      # 100ms between requests
    "max_request_interval": 2.0,      # Max 2s between requests
    "batch_size": 5,                  # Items per batch
    "batch_delay": 0.5,               # Delay between batches
    "cache_ttl": 60,                  # Cache for 60 seconds
    "max_retries": 3,                 # Retry failed requests
    "backoff_base": 2,                # Exponential base
    "max_backoff": 60,                # Max wait time
}
```

## Best Practices

### For Users

1. **Use Scan Wisely**
   - First scan fetches fresh data
   - Subsequent scans use cache (60s)
   - Use "Clear Cache" for immediate fresh data

2. **Handle Large Organizations**
   - Organizations with many members take longer
   - Processing shows progress in status bar
   - Be patient during initial scan

3. **Batch Operations**
   - Select multiple items before operating
   - Reduces total API calls
   - More efficient than one-by-one

### For Developers

1. **Always Use Caching**
   ```python
   # Good - uses cache if available
   members = auth_client.get_organization_members(org_id, use_cache=True)
   
   # Only when fresh data needed
   members = auth_client.get_organization_members(org_id, use_cache=False)
   ```

2. **Batch API Calls**
   ```python
   # Process in batches
   for i in range(0, len(items), batch_size):
       batch = items[i:i+batch_size]
       process_batch(batch)
       time.sleep(batch_delay)  # Prevent rate limiting
   ```

3. **Handle 429 Errors**
   ```python
   try:
       response = make_api_call()
   except HTTPError as e:
       if e.response.status_code == 429:
           # Already handled by Auth0Client
           pass
   ```

## Troubleshooting

### "429 Too Many Requests" Errors

**Symptoms:**
- Error messages about rate limits
- Operations failing repeatedly
- Slow performance

**Solutions:**
1. Wait 60 seconds for rate limit reset
2. Clear cache and try again
3. Reduce batch size in settings
4. Increase delays between operations

### Slow Performance

**Symptoms:**
- Operations taking long time
- UI appears frozen
- Progress not updating

**Solutions:**
1. Check network connection
2. Verify Auth0 service status
3. Clear cache if data seems stale
4. Restart application

### Cache Issues

**Symptoms:**
- Old data showing
- Changes not reflected
- Counts incorrect

**Solutions:**
1. Click "Clear Cache" button
2. Wait 60 seconds for auto-expire
3. Restart application for full reset

## Performance Tips

### Optimize Scans
- Initial scan: Gets all data
- Refresh: Uses cached data
- Clear Cache: Forces fresh data

### Reduce API Calls
- Use filters before scanning
- Select items in bulk
- Export before deleting

### Monitor Usage
- Watch status bar for rate limits
- Note processing progress
- Check Auth0 dashboard for usage

## Technical Details

### Rate Limit Headers

Auth0 returns these headers:
- `X-RateLimit-Limit`: Requests allowed
- `X-RateLimit-Remaining`: Requests left
- `X-RateLimit-Reset`: Reset timestamp
- `Retry-After`: Seconds to wait

### Cache Keys

Cache uses these patterns:
- `endpoint:params` - For GET requests
- `org_members:org_id` - For member counts

### Retry Logic

```
1st attempt → Fail (429) → Wait 2s → Retry
2nd attempt → Fail (429) → Wait 4s → Retry  
3rd attempt → Fail (429) → Wait 8s → Retry
4th attempt → Fail → Give up, show error
```

## Proactive vs Reactive Approach

### ❌ Old Reactive Approach
```
1. Make API request
2. Get 429 error
3. Wait and retry
4. Repeat until success
5. Show errors to user
```

### ✅ New Proactive Approach
```
1. Check quota before operation
2. Estimate API calls needed  
3. Block operation if would exceed
4. Show warnings for low quota
5. Emergency stop if critical
6. Never show 429 errors to user
```

### Benefits

- **No more 429 errors**: Users never see rate limit failures
- **Predictable performance**: Operations complete or fail fast
- **Quota preservation**: Always keeps some API calls available
- **Better UX**: Clear warnings instead of mysterious failures
- **Efficiency**: Caching reduces API usage by 70-90%

## Visual Indicators

The interface shows real-time rate limit status:

- 🟢 **Green (>50% quota)**: "✓ Can proceed"
- 🟡 **Yellow (20-50% quota)**: "⚠️ Caution: Low quota"  
- 🟠 **Orange (<20% quota)**: "⚠️ WARNING: Very low quota"
- 🔴 **Red (<10% quota)**: "🚨 CRITICAL: Emergency stop"

## Future Improvements

Planned enhancements:
- Visual rate limit dashboard
- Predictive quota forecasting  
- Background cache warming
- Per-operation quota allocation
- Smart retry scheduling
- Usage analytics and trends

---

**Author:** Xavier Loo  
**Last Updated:** 2025  
**Version:** 1.0.0