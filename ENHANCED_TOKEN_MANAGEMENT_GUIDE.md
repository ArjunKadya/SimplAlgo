# Enhanced Token Management System

## Overview

The Enhanced Token Management System provides automatic detection and handling of Zerodha Kite session token expiry. It eliminates the need for manual token checking and provides robust recovery mechanisms.

## Features

### 🔍 **Automatic Token Validation**
- Proactive token validation using multiple API endpoints
- Comprehensive error pattern detection
- Detailed validation history and statistics

### 🚨 **Smart Expiry Detection**
- Multiple validation strategies (profile, margins, positions)
- Pattern-based error analysis
- Middleware-level expiry interception

### 🔄 **Automatic Recovery**
- Fresh login URL generation with timestamps
- Environment file token updates
- Service restart capabilities

### 📢 **Multi-Channel Notifications**
- Console notifications
- File-based alerts
- Extensible for email/SMS/webhook notifications

### 🤖 **Offline Mode Fallback**
- Automatic switch to AI-only mode when token expires
- Clear service availability indicators
- Seamless transition back to online mode

### 📊 **Comprehensive Monitoring**
- Continuous background monitoring
- Configurable check intervals
- Real-time status reporting

## Quick Start

### 1. Basic Integration

```python
from enhanced_token_integration import create_app_with_enhanced_token_management

# Create FastAPI app with enhanced token management
app = create_app_with_enhanced_token_management()

# The app now includes:
# - Automatic token monitoring
# - Expiry detection middleware
# - Recovery endpoints
# - Status reporting
```

### 2. Manual Token Validation

```python
from backend.services.enhanced_token_manager import get_enhanced_token_manager

# Get token manager
token_manager = await get_enhanced_token_manager()

# Validate current token
validation_result = await token_manager.validate_token()

if validation_result.status == TokenStatus.VALID:
    print("✅ Token is valid")
else:
    print(f"❌ Token issue: {validation_result.message}")
```

### 3. Start Monitoring

```python
# Start automatic monitoring
await token_manager.start_monitoring()

# Or via API
# POST /api/v3/token/monitoring/start
```

## API Endpoints

### Token Status and Validation

```bash
# Check current token status
GET /api/v3/token/status

# Manually validate token
POST /api/v3/token/validate

# Test API connection
POST /api/v3/token/test-connection
```

### Token Management

```bash
# Refresh token manually
POST /api/v3/token/refresh
Content-Type: application/json
{
  "new_token": "your_new_access_token"
}

# Get validation history
GET /api/v3/token/history?limit=50
```

### Monitoring Control

```bash
# Start automatic monitoring
POST /api/v3/token/monitoring/start

# Stop monitoring
POST /api/v3/token/monitoring/stop

# Get monitoring configuration
GET /api/v3/token/monitoring/config

# Update monitoring settings
POST /api/v3/token/monitoring/config
Content-Type: application/json
{
  "check_interval_minutes": 30,
  "fallback_to_offline_mode": true
}
```

### Recovery Assistance

```bash
# Get recovery instructions
GET /api/v3/token/recovery/instructions
```

## Configuration

### TokenExpiryConfig Options

```python
from backend.services.enhanced_token_manager import TokenExpiryConfig, NotificationChannel

config = TokenExpiryConfig(
    check_interval_minutes=30,        # How often to check token validity
    max_retry_attempts=3,             # Retry attempts on validation failure
    retry_delay_seconds=60,           # Delay between retries
    notification_channels=[           # Notification methods
        NotificationChannel.CONSOLE,
        NotificationChannel.FILE
    ],
    auto_restart_services=True,       # Auto-restart services after token refresh
    fallback_to_offline_mode=True     # Switch to offline mode on expiry
)
```

### Environment Variables

```bash
# Required for token management
ZERODHA_API_KEY=your_api_key
ZERODHA_API_SECRET=your_api_secret
KITE_ACCESS_TOKEN=your_current_access_token

# Optional
ZERODHA_REDIRECT_URL=https://your-app.com/callback
```

## Notification Channels

### Console Notifications
- Real-time alerts in console/logs
- Color-coded status messages
- Immediate visibility

### File Notifications
- JSON-formatted alerts in `logs/token_alerts.json`
- Persistent history for analysis
- Machine-readable format

### Extensible Channels
```python
# Add custom notification handlers
async def custom_notification_handler(data):
    # Send email, SMS, webhook, etc.
    pass

token_manager.notification_callbacks[NotificationChannel.EMAIL] = custom_notification_handler
```

## Error Handling Patterns

### Automatic Detection
The system detects token expiry through multiple patterns:

```python
# Status code patterns
401, 403  # Unauthorized/Forbidden

# Error message patterns
- "token.*invalid"
- "token.*expired" 
- "session.*expired"
- "unauthorized"
- "authentication.*failed"
```

### Recovery Flow

1. **Detection**: Token expiry detected via API response or exception
2. **Notification**: Alerts sent through configured channels
3. **URL Generation**: Fresh login URL created with timestamp
4. **Offline Mode**: System switches to AI-only mode
5. **Instructions**: Detailed recovery steps provided
6. **Monitoring**: Continues checking for token refresh

## Usage Examples

### Basic Status Check

```python
# Check if token is working
response = requests.get('http://localhost:8000/api/v3/token/status')
data = response.json()

if data['data']['current_validation']['status'] == 'valid':
    print("Token is working!")
else:
    print("Token needs attention:", data['data']['current_validation']['message'])
```

### Handle Token Expiry

```python
try:
    # Your trading operations
    orders = await kite.get_orders()
except Exception as e:
    if "token" in str(e).lower():
        # Get recovery instructions
        response = requests.get('http://localhost:8000/api/v3/token/recovery/instructions')
        instructions = response.json()['data']
        
        print("Token expired! Recovery URL:", instructions['login_url'])
```

### Monitor Token Health

```python
import asyncio

async def monitor_token_health():
    while True:
        response = requests.get('http://localhost:8000/api/v3/token/status')
        data = response.json()
        
        status = data['data']['current_validation']['status']
        print(f"Token status: {status}")
        
        if status != 'valid':
            print("⚠️ Token needs attention!")
            break
            
        await asyncio.sleep(300)  # Check every 5 minutes
```

## Testing

### Run Comprehensive Tests

```bash
# Run the token management test suite
python test_enhanced_token_management.py
```

### Manual Testing

```bash
# Test integration
python enhanced_token_integration.py

# Check specific functionality
curl -X GET "http://localhost:8000/api/v3/token/status"
curl -X POST "http://localhost:8000/api/v3/token/validate"
```

## Monitoring Dashboard

The system provides comprehensive monitoring through the status endpoint:

```json
{
  "status": "success",
  "data": {
    "current_validation": {
      "status": "valid",
      "message": "Token validation successful",
      "timestamp": "2025-08-25T10:30:00"
    },
    "system_status": {
      "monitoring_active": true,
      "statistics": {
        "total_validations": 145,
        "successful_validations": 142,
        "failed_validations": 3,
        "token_refreshes": 2,
        "uptime": "2 days, 14:23:45"
      },
      "recent_validations": [...]
    }
  }
}
```

## Best Practices

### 1. Enable Automatic Monitoring
```python
# Start monitoring on application startup
await token_manager.start_monitoring()
```

### 2. Set Up Notifications
```python
# Configure multiple notification channels
config = TokenExpiryConfig(
    notification_channels=[
        NotificationChannel.CONSOLE,
        NotificationChannel.FILE
    ]
)
```

### 3. Handle Offline Mode Gracefully
```python
# Check system status before trading operations
status = token_manager.get_status_report()
if not status['monitoring_active']:
    print("System in offline mode - limited functionality")
```

### 4. Regular Health Checks
```python
# Implement periodic health checks
async def health_check():
    validation = await token_manager.validate_token()
    return validation.status == TokenStatus.VALID
```

### 5. Graceful Degradation
```python
# Provide alternative flows when token is expired
if token_status != 'valid':
    # Switch to backtesting mode
    # Use cached data
    # Provide read-only access
```

## Troubleshooting

### Common Issues

#### Token Validation Fails
```bash
# Check API credentials
GET /api/v3/token/status

# Verify configuration
GET /api/v3/token/monitoring/config
```

#### Monitoring Not Working
```python
# Check if monitoring is active
token_manager = await get_enhanced_token_manager()
print(f"Monitoring active: {token_manager.monitoring_active}")

# Restart monitoring
token_manager.stop_monitoring()
await token_manager.start_monitoring()
```

#### Missing Notifications
```python
# Verify notification channels
config = token_manager.config
print(f"Channels: {config.notification_channels}")

# Check log files
# logs/token_alerts.json
# logs/token_manager_YYYYMMDD.log
```

### Debug Mode

```python
# Enable debug logging
import logging
logging.getLogger('backend.services.enhanced_token_manager').setLevel(logging.DEBUG)
```

## Advanced Features

### Custom Validation Logic
```python
# Add custom validation tests
class CustomTokenManager(EnhancedTokenManager):
    async def _test_custom_endpoint(self, kite):
        # Add your custom validation logic
        response = await kite.custom_endpoint()
        if not response:
            raise Exception("Custom validation failed")
```

### Integration with External Systems
```python
# Webhook notifications
async def webhook_notification(data):
    import httpx
    async with httpx.AsyncClient() as client:
        await client.post('https://your-webhook.com/alerts', json=data)

token_manager.notification_callbacks[NotificationChannel.WEBHOOK] = webhook_notification
```

### Metrics and Analytics
```python
# Track token performance
stats = token_manager.stats
success_rate = stats['successful_validations'] / stats['total_validations']
print(f"Token success rate: {success_rate:.2%}")
```

## Security Considerations

1. **Token Storage**: Tokens are stored in environment files - ensure proper file permissions
2. **Logging**: Avoid logging sensitive token data - system logs only metadata
3. **Network**: All API calls use HTTPS for secure communication
4. **Access Control**: Limit access to token management endpoints in production

## Performance Impact

- **Validation Overhead**: ~100-200ms per validation check
- **Memory Usage**: <5MB for token manager and history
- **Network**: 1-3 API calls per validation (profile, margins, positions)
- **Background Monitoring**: Configurable interval (default: 30 minutes)

## Support and Maintenance

### Log Files
- `logs/token_manager_YYYYMMDD.log` - Main token management logs
- `logs/token_alerts.json` - Alert history
- `logs/token_expiry_events.json` - Expiry event details
- `logs/system_status.json` - Current system status

### Metrics Tracking
- Total validations performed
- Success/failure rates
- Token refresh frequency
- System uptime

### Regular Maintenance
- Review validation history for patterns
- Update notification configurations
- Monitor system performance metrics
- Update error detection patterns as needed

## Version History

### v2.0.0 (Current)
- ✅ Enhanced token validation with multiple endpoints
- ✅ Automatic expiry detection and handling
- ✅ Multi-channel notification system
- ✅ Offline mode fallback
- ✅ Comprehensive API endpoints
- ✅ Real-time monitoring and statistics
- ✅ Middleware-level token interception
- ✅ Automated recovery mechanisms
