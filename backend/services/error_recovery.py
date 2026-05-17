"""
Robust Error Handling and Recovery System for Personal Trading Platform
Implements comprehensive error handling, retry mechanisms, and recovery strategies
"""

import asyncio
import logging
import traceback
import functools
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable, Union, Type
from dataclasses import dataclass, field
from enum import Enum
import json
import time
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = 1         # Minor issues, logging only
    MEDIUM = 2      # Warnings, retry automatically
    HIGH = 3        # Errors, require intervention
    CRITICAL = 4    # System failure, alert immediately


class ErrorCategory(Enum):
    """Error category classification"""
    NETWORK = "network"
    API = "api"
    DATABASE = "database"
    TRADING = "trading"
    VALIDATION = "validation"
    SYSTEM = "system"
    AUTHENTICATION = "authentication"


@dataclass
class ErrorContext:
    """Error context information"""
    function_name: str
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    user_action: Optional[str] = None
    session_id: Optional[str] = None
    additional_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RetryConfig:
    """Retry configuration"""
    max_attempts: int = 3
    initial_delay: float = 1.0
    backoff_factor: float = 2.0
    max_delay: float = 60.0
    exceptions: tuple = (Exception,)
    should_retry: Optional[Callable[[Exception], bool]] = None


class TradingError(Exception):
    """Base exception for trading system errors"""
    
    def __init__(self, message: str, category: ErrorCategory = ErrorCategory.SYSTEM,
                 severity: ErrorSeverity = ErrorSeverity.MEDIUM, 
                 context: Optional[ErrorContext] = None,
                 recoverable: bool = True):
        super().__init__(message)
        self.category = category
        self.severity = severity
        self.context = context
        self.recoverable = recoverable
        self.timestamp = datetime.now()


class NetworkError(TradingError):
    """Network related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.NETWORK, **kwargs)


class APIError(TradingError):
    """API related errors"""
    def __init__(self, message: str, status_code: Optional[int] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.API, **kwargs)
        self.status_code = status_code


class TradingOperationError(TradingError):
    """Trading operation errors"""
    def __init__(self, message: str, order_id: Optional[str] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.TRADING, 
                        severity=ErrorSeverity.HIGH, **kwargs)
        self.order_id = order_id


class DatabaseError(TradingError):
    """Database related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.DATABASE, **kwargs)


class ErrorRecoveryManager:
    """
    Comprehensive error handling and recovery system
    Features:
    - Automatic retry with exponential backoff
    - Circuit breaker pattern
    - Error classification and routing
    - Recovery strategies
    - Alert system integration
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._default_config()
        
        # Error tracking
        self.error_history: deque = deque(maxlen=1000)
        self.error_counts: Dict[str, int] = defaultdict(int)
        self.recovery_attempts: Dict[str, int] = defaultdict(int)
        
        # Circuit breakers per function/service
        self.circuit_breakers: Dict[str, Dict[str, Any]] = {}
        
        # Recovery strategies
        self.recovery_strategies: Dict[ErrorCategory, List[Callable]] = {
            ErrorCategory.NETWORK: [self._retry_with_backoff, self._check_network_connectivity],
            ErrorCategory.API: [self._retry_with_backoff, self._refresh_auth_token],
            ErrorCategory.DATABASE: [self._retry_with_backoff, self._check_database_connection],
            ErrorCategory.TRADING: [self._log_critical_error, self._notify_user],
            ErrorCategory.AUTHENTICATION: [self._refresh_auth_token, self._re_authenticate],
        }
        
        # Alert handlers
        self.alert_handlers: List[Callable] = []
        
        # Recovery statistics
        self.recovery_stats = {
            'total_errors': 0,
            'recovered_errors': 0,
            'failed_recoveries': 0,
            'circuit_breaker_trips': 0
        }
    
    def _default_config(self) -> Dict[str, Any]:
        """Default error handling configuration"""
        return {
            'circuit_breaker_threshold': 5,
            'circuit_breaker_timeout': 300,  # 5 minutes
            'max_recovery_attempts': 3,
            'error_retention_hours': 24,
            'alert_threshold': {
                ErrorSeverity.LOW: 10,
                ErrorSeverity.MEDIUM: 5,
                ErrorSeverity.HIGH: 1,
                ErrorSeverity.CRITICAL: 1
            },
            'auto_recovery_enabled': True,
            'detailed_logging': True
        }
    
    def retry_on_error(self, retry_config: Optional[RetryConfig] = None):
        """Decorator for automatic retry with exponential backoff"""
        if retry_config is None:
            retry_config = RetryConfig()
        
        def decorator(func: Callable):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                return await self._execute_with_retry(func, retry_config, *args, **kwargs)
            
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                return asyncio.run(self._execute_with_retry(func, retry_config, *args, **kwargs))
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        
        return decorator
    
    async def _execute_with_retry(self, func: Callable, retry_config: RetryConfig, 
                                *args, **kwargs) -> Any:
        """Execute function with retry logic"""
        last_exception = None
        delay = retry_config.initial_delay
        
        for attempt in range(retry_config.max_attempts):
            try:
                # Check circuit breaker
                if self._is_circuit_breaker_open(func.__name__):
                    raise TradingError(
                        f"Circuit breaker open for {func.__name__}",
                        category=ErrorCategory.SYSTEM,
                        severity=ErrorSeverity.HIGH,
                        recoverable=False
                    )
                
                # Execute function
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                # Reset circuit breaker on success
                self._reset_circuit_breaker(func.__name__)
                
                return result
                
            except retry_config.exceptions as e:
                last_exception = e
                
                # Update circuit breaker
                self._update_circuit_breaker(func.__name__)
                
                # Check if we should retry
                if attempt == retry_config.max_attempts - 1:
                    break
                
                if retry_config.should_retry and not retry_config.should_retry(e):
                    break
                
                # Log retry attempt
                logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {e}")
                
                # Wait before retry
                await asyncio.sleep(delay)
                delay = min(delay * retry_config.backoff_factor, retry_config.max_delay)
        
        # All retries failed
        if last_exception:
            await self._handle_error(last_exception, ErrorContext(
                function_name=func.__name__,
                args=args,
                kwargs=kwargs
            ))
            raise last_exception
        else:
            # This shouldn't happen, but just in case
            error = TradingError(f"Unknown error in {func.__name__}")
            await self._handle_error(error, ErrorContext(
                function_name=func.__name__,
                args=args,
                kwargs=kwargs
            ))
            raise error
    
    async def handle_error(self, error: Exception, context: Optional[ErrorContext] = None,
                         severity: Optional[ErrorSeverity] = None) -> bool:
        """Main error handling entry point"""
        return await self._handle_error(error, context, severity)
    
    async def _handle_error(self, error: Exception, context: Optional[ErrorContext] = None,
                          severity: Optional[ErrorSeverity] = None) -> bool:
        """Internal error handling logic"""
        try:
            # Update statistics
            self.recovery_stats['total_errors'] += 1
            
            # Classify error
            error_info = self._classify_error(error, context, severity)
            
            # Log error
            await self._log_error(error_info)
            
            # Add to history
            self.error_history.append(error_info)
            self.error_counts[error_info['category']] += 1
            
            # Attempt recovery if enabled
            if self.config['auto_recovery_enabled'] and error_info['recoverable']:
                recovery_success = await self._attempt_recovery(error_info)
                if recovery_success:
                    self.recovery_stats['recovered_errors'] += 1
                    return True
                else:
                    self.recovery_stats['failed_recoveries'] += 1
            
            # Send alerts if necessary
            await self._send_alerts(error_info)
            
            return False
            
        except Exception as e:
            logger.critical(f"Error in error handler: {e}")
            return False
    
    def _classify_error(self, error: Exception, context: Optional[ErrorContext] = None,
                       severity: Optional[ErrorSeverity] = None) -> Dict[str, Any]:
        """Classify and analyze error"""
        
        # Determine category
        if isinstance(error, TradingError):
            category = error.category
            severity = severity or error.severity
            recoverable = error.recoverable
        else:
            category = self._determine_category_from_error(error)
            severity = severity or self._determine_severity_from_error(error)
            recoverable = True
        
        return {
            'error': error,
            'category': category,
            'severity': severity,
            'recoverable': recoverable,
            'context': context,
            'timestamp': datetime.now(),
            'error_type': type(error).__name__,
            'message': str(error),
            'traceback': traceback.format_exc(),
            'function_name': context.function_name if context else 'unknown'
        }
    
    def _determine_category_from_error(self, error: Exception) -> ErrorCategory:
        """Determine error category from exception type and message"""
        error_message = str(error).lower()
        error_type = type(error).__name__.lower()
        
        if any(keyword in error_message for keyword in ['network', 'connection', 'timeout', 'unreachable']):
            return ErrorCategory.NETWORK
        elif any(keyword in error_message for keyword in ['api', 'http', 'request', 'response']):
            return ErrorCategory.API
        elif any(keyword in error_message for keyword in ['database', 'sql', 'table', 'query']):
            return ErrorCategory.DATABASE
        elif any(keyword in error_message for keyword in ['order', 'trade', 'position', 'margin']):
            return ErrorCategory.TRADING
        elif any(keyword in error_message for keyword in ['auth', 'token', 'unauthorized', 'forbidden']):
            return ErrorCategory.AUTHENTICATION
        elif any(keyword in error_message for keyword in ['validation', 'invalid', 'format']):
            return ErrorCategory.VALIDATION
        else:
            return ErrorCategory.SYSTEM
    
    def _determine_severity_from_error(self, error: Exception) -> ErrorSeverity:
        """Determine error severity from exception type and context"""
        error_message = str(error).lower()
        
        if any(keyword in error_message for keyword in ['critical', 'fatal', 'crash']):
            return ErrorSeverity.CRITICAL
        elif any(keyword in error_message for keyword in ['order', 'trade', 'position']):
            return ErrorSeverity.HIGH
        elif any(keyword in error_message for keyword in ['timeout', 'network', 'api']):
            return ErrorSeverity.MEDIUM
        else:
            return ErrorSeverity.LOW
    
    async def _attempt_recovery(self, error_info: Dict[str, Any]) -> bool:
        """Attempt to recover from error using appropriate strategies"""
        category = error_info['category']
        function_name = error_info['function_name']
        
        # Check recovery attempt limits
        if self.recovery_attempts[function_name] >= self.config['max_recovery_attempts']:
            logger.warning(f"Max recovery attempts reached for {function_name}")
            return False
        
        self.recovery_attempts[function_name] += 1
        
        # Get recovery strategies for this category
        strategies = self.recovery_strategies.get(category, [])
        
        for strategy in strategies:
            try:
                logger.info(f"Attempting recovery strategy: {strategy.__name__}")
                
                if asyncio.iscoroutinefunction(strategy):
                    success = await strategy(error_info)
                else:
                    success = strategy(error_info)
                
                if success:
                    logger.info(f"Recovery successful using {strategy.__name__}")
                    self.recovery_attempts[function_name] = 0  # Reset on success
                    return True
                    
            except Exception as e:
                logger.error(f"Recovery strategy {strategy.__name__} failed: {e}")
                continue
        
        return False
    
    async def _log_error(self, error_info: Dict[str, Any]):
        """Log error with appropriate level and detail"""
        severity = error_info['severity']
        category = error_info['category']
        message = error_info['message']
        function_name = error_info['function_name']
        
        log_message = f"[{category.value.upper()}] {function_name}: {message}"
        
        if severity == ErrorSeverity.CRITICAL:
            logger.critical(log_message)
        elif severity == ErrorSeverity.HIGH:
            logger.error(log_message)
        elif severity == ErrorSeverity.MEDIUM:
            logger.warning(log_message)
        else:
            logger.info(log_message)
        
        # Detailed logging if enabled
        if self.config['detailed_logging']:
            logger.debug(f"Error details: {error_info}")
    
    async def _send_alerts(self, error_info: Dict[str, Any]):
        """Send alerts based on error severity and frequency"""
        severity = error_info['severity']
        category = error_info['category']
        
        # Check if alert threshold is met
        recent_errors = self._count_recent_errors(category)
        threshold = self.config['alert_threshold'][severity]
        
        if recent_errors >= threshold:
            alert_data = {
                'type': 'error_alert',
                'severity': severity.name,
                'category': category.value,
                'message': error_info['message'],
                'function': error_info['function_name'],
                'timestamp': error_info['timestamp'].isoformat(),
                'recent_count': recent_errors
            }
            
            # Send to all registered alert handlers
            for handler in self.alert_handlers:
                try:
                    if asyncio.iscoroutinefunction(handler):
                        await handler(alert_data)
                    else:
                        handler(alert_data)
                except Exception as e:
                    logger.error(f"Alert handler failed: {e}")
    
    def _count_recent_errors(self, category: ErrorCategory, hours: int = 1) -> int:
        """Count recent errors of specific category"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return sum(1 for error_info in self.error_history
                  if error_info['timestamp'] > cutoff_time and 
                     error_info['category'] == category)
    
    # Circuit breaker methods
    def _is_circuit_breaker_open(self, function_name: str) -> bool:
        """Check if circuit breaker is open for function"""
        if function_name not in self.circuit_breakers:
            return False
        
        breaker = self.circuit_breakers[function_name]
        
        if not breaker['is_open']:
            return False
        
        # Check if timeout has elapsed
        if datetime.now() > breaker['reset_time']:
            self._reset_circuit_breaker(function_name)
            return False
        
        return True
    
    def _update_circuit_breaker(self, function_name: str):
        """Update circuit breaker state"""
        if function_name not in self.circuit_breakers:
            self.circuit_breakers[function_name] = {
                'error_count': 0,
                'is_open': False,
                'reset_time': None
            }
        
        breaker = self.circuit_breakers[function_name]
        breaker['error_count'] += 1
        
        if breaker['error_count'] >= self.config['circuit_breaker_threshold']:
            breaker['is_open'] = True
            breaker['reset_time'] = datetime.now() + timedelta(
                seconds=self.config['circuit_breaker_timeout']
            )
            self.recovery_stats['circuit_breaker_trips'] += 1
            logger.warning(f"Circuit breaker opened for {function_name}")
    
    def _reset_circuit_breaker(self, function_name: str):
        """Reset circuit breaker on success"""
        if function_name in self.circuit_breakers:
            self.circuit_breakers[function_name] = {
                'error_count': 0,
                'is_open': False,
                'reset_time': None
            }
    
    # Recovery strategy implementations
    async def _retry_with_backoff(self, error_info: Dict[str, Any]) -> bool:
        """Generic retry strategy with exponential backoff"""
        await asyncio.sleep(1)  # Simple delay for demonstration
        return False  # Let the main retry mechanism handle this
    
    async def _check_network_connectivity(self, error_info: Dict[str, Any]) -> bool:
        """Check and attempt to restore network connectivity"""
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get('https://httpbin.org/status/200', timeout=5)
                return response.status_code == 200
        except:
            return False
    
    async def _refresh_auth_token(self, error_info: Dict[str, Any]) -> bool:
        """Attempt to refresh authentication token"""
        try:
            # This would integrate with your token manager
            logger.info("Attempting to refresh authentication token")
            # Implementation would depend on your auth system
            return False  # Placeholder
        except:
            return False
    
    async def _check_database_connection(self, error_info: Dict[str, Any]) -> bool:
        """Check and attempt to restore database connection"""
        try:
            # This would test your database connection
            logger.info("Checking database connection")
            return False  # Placeholder
        except:
            return False
    
    async def _log_critical_error(self, error_info: Dict[str, Any]) -> bool:
        """Log critical trading errors for manual review"""
        logger.critical(f"CRITICAL TRADING ERROR: {error_info['message']}")
        return True  # Always succeeds (logging)
    
    async def _notify_user(self, error_info: Dict[str, Any]) -> bool:
        """Notify user of critical errors"""
        # This would integrate with your notification system
        logger.info(f"User notification sent for: {error_info['message']}")
        return True
    
    async def _re_authenticate(self, error_info: Dict[str, Any]) -> bool:
        """Force re-authentication"""
        logger.info("Attempting re-authentication")
        return False  # Placeholder
    
    # Public interface methods
    def add_alert_handler(self, handler: Callable):
        """Add custom alert handler"""
        self.alert_handlers.append(handler)
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get comprehensive error statistics"""
        return {
            'recovery_stats': self.recovery_stats,
            'error_counts_by_category': dict(self.error_counts),
            'circuit_breaker_status': {
                name: breaker for name, breaker in self.circuit_breakers.items()
                if breaker['is_open']
            },
            'recent_errors': len([
                e for e in self.error_history 
                if e['timestamp'] > datetime.now() - timedelta(hours=1)
            ]),
            'total_errors_today': len([
                e for e in self.error_history 
                if e['timestamp'].date() == datetime.now().date()
            ])
        }
    
    def reset_error_counts(self):
        """Reset error counters (useful for testing)"""
        self.error_counts.clear()
        self.recovery_attempts.clear()
        self.circuit_breakers.clear()
        self.recovery_stats = {
            'total_errors': 0,
            'recovered_errors': 0,
            'failed_recoveries': 0,
            'circuit_breaker_trips': 0
        }


# Global error recovery manager
error_recovery = ErrorRecoveryManager()
