"""
Password Policy Enforcement
Validates password strength and enforces security requirements.
"""
import re
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


class PasswordPolicy:
    """
    Password strength validation and policy enforcement.
    
    Default Requirements:
    - Minimum 12 characters
    - At least 1 uppercase letter
    - At least 1 lowercase letter
    - At least 1 number
    - At least 1 special character
    - No common patterns (password123, admin123, etc.)
    """
    
    # Configuration
    MIN_LENGTH = 12
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGIT = True
    REQUIRE_SPECIAL = True
    
    # Common weak passwords to reject
    COMMON_PASSWORDS = {
        'password', 'password123', 'admin', 'admin123', 'administrator',
        '123456', '12345678', '123456789', 'qwerty', 'letmein',
        'welcome', 'monkey', 'dragon', 'master', 'sunshine',
        'princess', 'abc123', 'iloveyou', 'trustno1', '111111',
        'password1', 'changeme', 'default', 'temp123', 'root'
    }
    
    # Special characters considered valid
    SPECIAL_CHARS = r'!@#$%^&*(),.?":{}|<>_\-+=~`[\]\;/\\'
    
    @classmethod
    def validate(cls, password: str, username: str = None) -> Tuple[bool, str]:
        """
        Validate password against policy requirements.
        
        Args:
            password: Password to validate
            username: Optional username to check for similarity
            
        Returns:
            Tuple of (is_valid, error_message)
            - (True, "") if valid
            - (False, "error message") if invalid
        """
        # Check minimum length
        if len(password) < cls.MIN_LENGTH:
            return False, f"Password must be at least {cls.MIN_LENGTH} characters long"
        
        # Check for uppercase letter
        if cls.REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter (A-Z)"
        
        # Check for lowercase letter
        if cls.REQUIRE_LOWERCASE and not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter (a-z)"
        
        # Check for digit
        if cls.REQUIRE_DIGIT and not re.search(r'\d', password):
            return False, "Password must contain at least one number (0-9)"
        
        # Check for special character
        if cls.REQUIRE_SPECIAL and not re.search(f'[{re.escape(cls.SPECIAL_CHARS)}]', password):
            return False, f"Password must contain at least one special character ({cls.SPECIAL_CHARS[:20]}...)"
        
        # Check for common passwords
        password_lower = password.lower()
        if password_lower in cls.COMMON_PASSWORDS:
            return False, "This password is too common and easily guessed. Please choose a stronger password."
        
        # Check for username in password (if username provided)
        if username and len(username) >= 3:
            username_lower = username.lower()
            if username_lower in password_lower:
                return False, "Password must not contain your username"
        
        # Check for simple patterns
        if cls._has_simple_pattern(password):
            return False, "Password contains simple patterns (abc, 123, etc.). Please use a more complex password."
        
        # Check for repeating characters
        if cls._has_repeating_chars(password):
            return False, "Password contains too many repeating characters. Please use more variety."
        
        # All checks passed
        logger.info(f"Password validation successful for user: {username or 'unknown'}")
        return True, ""
    
    @classmethod
    def _has_simple_pattern(cls, password: str) -> bool:
        """Check for simple sequential patterns."""
        password_lower = password.lower()
        
        # Sequential letters (abc, xyz)
        for i in range(len(password_lower) - 2):
            if ord(password_lower[i+1]) == ord(password_lower[i]) + 1 and \
               ord(password_lower[i+2]) == ord(password_lower[i]) + 2:
                return True
        
        # Sequential numbers (123, 789)
        if re.search(r'(012|123|234|345|456|567|678|789)', password):
            return True
        
        # Reverse sequential (cba, 321)
        for i in range(len(password_lower) - 2):
            if ord(password_lower[i+1]) == ord(password_lower[i]) - 1 and \
               ord(password_lower[i+2]) == ord(password_lower[i]) - 2:
                return True
        
        return False
    
    @classmethod
    def _has_repeating_chars(cls, password: str) -> bool:
        """Check for excessive repeating characters."""
        # Check for 3+ same characters in a row (aaa, 111)
        if re.search(r'(.)\1{2,}', password):
            return True
        
        return False
    
    @classmethod
    def get_requirements(cls) -> dict:
        """
        Get current password requirements.
        
        Returns:
            Dictionary with all requirements
        """
        return {
            "min_length": cls.MIN_LENGTH,
            "require_uppercase": cls.REQUIRE_UPPERCASE,
            "require_lowercase": cls.REQUIRE_LOWERCASE,
            "require_digit": cls.REQUIRE_DIGIT,
            "require_special": cls.REQUIRE_SPECIAL,
            "special_chars": cls.SPECIAL_CHARS,
            "description": (
                f"Password must be at least {cls.MIN_LENGTH} characters and contain "
                f"uppercase, lowercase, number, and special character"
            )
        }
    
    @classmethod
    def get_strength(cls, password: str) -> str:
        """
        Calculate password strength.
        
        Args:
            password: Password to evaluate
            
        Returns:
            Strength level: "weak", "fair", "good", "strong", "very_strong"
        """
        score = 0
        
        # Length scoring
        if len(password) >= 12:
            score += 1
        if len(password) >= 16:
            score += 1
        if len(password) >= 20:
            score += 1
        
        # Complexity scoring
        if re.search(r'[a-z]', password):
            score += 1
        if re.search(r'[A-Z]', password):
            score += 1
        if re.search(r'\d', password):
            score += 1
        if re.search(f'[{re.escape(cls.SPECIAL_CHARS)}]', password):
            score += 1
        
        # Diversity scoring
        unique_chars = len(set(password))
        if unique_chars >= len(password) * 0.7:
            score += 1
        
        # No common patterns
        if not cls._has_simple_pattern(password) and not cls._has_repeating_chars(password):
            score += 1
        
        # Classify strength
        if score <= 3:
            return "weak"
        elif score <= 5:
            return "fair"
        elif score <= 7:
            return "good"
        elif score <= 8:
            return "strong"
        else:
            return "very_strong"


# Convenience function for quick validation
def validate_password(password: str, username: str = None) -> Tuple[bool, str]:
    """
    Quick password validation.
    
    Args:
        password: Password to validate
        username: Optional username
        
    Returns:
        (is_valid, error_message)
    """
    return PasswordPolicy.validate(password, username)
