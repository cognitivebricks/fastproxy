"""
Authentication Tracking and Account Lockout
Tracks failed login attempts and implements account lockout for security.
"""
from datetime import datetime, timedelta
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class LoginTracker:
    """
    Track login attempts and implement account lockout.
    
    Features:
    - Track failed login attempts per username
    - Automatic lockout after threshold breached
    - Automatic unlock after cooldown period
    - Clean up old attempts automatically
    """
    
    def __init__(
        self,
        max_attempts: int = 10,
        window_minutes: int = 10,
        lockout_minutes: int = 30
    ):
        """
        Initialize login tracker.
        
        Args:
            max_attempts: Maximum failed attempts before lockout (default: 10)
            window_minutes: Time window to count attempts (default: 10 minutes)
            lockout_minutes: How long to lock account (default: 30 minutes)
        """
        self.max_attempts = max_attempts
        self.window_minutes = window_minutes
        self.lockout_minutes = lockout_minutes
        
        self.attempts: Dict[str, List[datetime]] = {}
        self.lockouts: Dict[str, datetime] = {}
    
    def is_locked(self, username: str) -> bool:
        """
        Check if account is currently locked.
        
        Args:
            username: Username to check
            
        Returns:
            True if account is locked, False otherwise
        """
        if username not in self.lockouts:
            return False
        
        # Check if lockout period has expired
        if datetime.now() >= self.lockouts[username]:
            # Lockout expired, remove it
            del self.lockouts[username]
            logger.info(f"Account lockout expired for user: {username}")
            return False
        
        return True
    
    def get_lockout_time_remaining(self, username: str) -> int:
        """
        Get seconds remaining in lockout period.
        
        Args:
            username: Username to check
            
        Returns:
            Seconds remaining, or 0 if not locked
        """
        if username not in self.lockouts:
            return 0
        
        remaining = (self.lockouts[username] - datetime.now()).total_seconds()
        return max(0, int(remaining))
    
    def record_failure(self, username: str):
        """
        Record a failed login attempt.
        
        Args:
            username: Username that failed login
        """
        now = datetime.now()
        
        # Initialize attempts list if needed
        if username not in self.attempts:
            self.attempts[username] = []
        
        # Add this attempt
        self.attempts[username].append(now)
        
        # Clean up old attempts outside the window
        cutoff = now - timedelta(minutes=self.window_minutes)
        self.attempts[username] = [
            t for t in self.attempts[username] if t > cutoff
        ]
        
        # Check if should lock account
        attempt_count = len(self.attempts[username])
        logger.warning(
            f"Failed login attempt for user {username}: "
            f"{attempt_count}/{self.max_attempts} in {self.window_minutes} minutes"
        )
        
        if attempt_count >= self.max_attempts:
            # Lock the account
            self.lockouts[username] = now + timedelta(minutes=self.lockout_minutes)
            logger.error(
                f"Account locked for user {username}: "
                f"{attempt_count} failed attempts. "
                f"Locked for {self.lockout_minutes} minutes."
            )
    
    def clear_attempts(self, username: str):
        """
        Clear failed attempts for a username (after successful login).
        
        Args:
            username: Username to clear
        """
        if username in self.attempts:
            attempt_count = len(self.attempts[username])
            del self.attempts[username]
            if attempt_count > 0:
                logger.info(
                    f"Cleared {attempt_count} failed attempts for user: {username}"
                )
    
    def get_attempt_count(self, username: str) -> int:
        """
        Get number of failed attempts in current window.
        
        Args:
            username: Username to check
            
        Returns:
            Number of failed attempts
        """
        if username not in self.attempts:
            return 0
        
        # Clean up old attempts
        now = datetime.now()
        cutoff = now - timedelta(minutes=self.window_minutes)
        self.attempts[username] = [
            t for t in self.attempts[username] if t > cutoff
        ]
        
        return len(self.attempts[username])
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get statistics about tracked logins.
        
        Returns:
            Dictionary with stats
        """
        return {
            "tracked_users": len(self.attempts),
            "locked_accounts": len(self.lockouts),
            "total_failed_attempts": sum(len(v) for v in self.attempts.values())
        }


# Global login tracker instance
login_tracker = LoginTracker(
    max_attempts=10,      # 10 failed attempts
    window_minutes=10,    # within 10 minutes
    lockout_minutes=30    # locks for 30 minutes
)
