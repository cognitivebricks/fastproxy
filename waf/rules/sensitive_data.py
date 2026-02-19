"""
Sensitive Data Exposure Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class SensitiveDataRule(RegexWAFRule):
    """Detects sensitive data patterns that shouldn't be in requests"""
    
    # Sensitive data patterns
    SENSITIVE_DATA_PATTERNS = [
        # Generic API key patterns
        r"(api[_-]?key['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,})",
        r"(apikey['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,})",
        r"(api[_-]?secret['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,})",
        
        # AWS credentials
        r"(AKIA[0-9A-Z]{16})",          # AWS Access Key ID
        r"(aws[_-]?access[_-]?key['\"]?\s*[:=]\s*['\"]?[A-Z0-9]{20})",
        r"(aws[_-]?secret[_-]?key['\"]?\s*[:=]\s*['\"]?[A-Za-z0-9/+=]{40})",
        
        # JWT tokens
        r"(eyJ[a-zA-Z0-9_-]{10,}\.eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,})",
        
        # Private keys
        r"(-----BEGIN.*PRIVATE KEY-----)",
        r"(-----BEGIN RSA PRIVATE KEY-----)",
        r"(-----BEGIN EC PRIVATE KEY-----)",
        r"(-----BEGIN OPENSSH PRIVATE KEY-----)",
        
        # OAuth tokens
        r"(access[_-]?token['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{20,})",
        r"(bearer\s+[a-zA-Z0-9_-]{20,})",
        
        # Database connection strings
        r"(mongodb://[^:]+:[^@]+@)",
        r"(mysql://[^:]+:[^@]+@)",
        r"(postgresql://[^:]+:[^@]+@)",
        r"(Server=.*Password=)",
        
        # GitHub tokens
        r"(gh[pousr]_[A-Za-z0-9_]{36,})",
        
        # Slack tokens
        r"(xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24,})",
        
        # Google API keys
        r"(AIza[0-9A-Za-z_-]{35})",
        
        # Stripe keys
        r"(sk_live_[0-9a-zA-Z]{24,})",
        r"(pk_live_[0-9a-zA-Z]{24,})",
        
        # Credit card patterns (PCI-DSS sensitive)
        r"(\b[0-9]{4}[\s-]?[0-9]{4}[\s-]?[0-9]{4}[\s-]?[0-9]{4}\b)",
        
        # Social Security Numbers
        r"(\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b)",
        
        # Password in clear text
        r"(password['\"]?\s*[:=]\s*['\"][^'\"]{8,}['\"])",
        r"(passwd['\"]?\s*[:=]\s*['\"][^'\"]{8,}['\"])",
        
        # Common secret patterns
        r"(client[_-]?secret['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,})",
        r"(secret[_-]?key['\"]?\s*[:=]\s*['\"]?[a-zA-Z0-9]{20,})",
        
        # Twilio credentials
        r"(AC[a-z0-9]{32})",
        
        # SendGrid
        r"(SG\.[a-zA-Z0-9_-]{22}\.[a-zA-Z0-9_-]{43})",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.MEDIUM,
        action: Action = Action.LOG,  # Default to LOG (not BLOCK) to avoid false positives
        enabled: bool = True
    ):
        super().__init__(
            name="Sensitive Data Exposure",
            patterns=self.SENSITIVE_DATA_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=True  # Case-sensitive for API keys
        )


def create_sensitive_data_rule(config: dict = None) -> SensitiveDataRule:
    """
    Factory function to create sensitive data rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        SensitiveDataRule instance
    """
    if config is None:
        config = {}
    
    return SensitiveDataRule(
        severity=Severity(config.get('severity', 'medium')),
        action=Action(config.get('action', 'log')),  # Default to LOG
        enabled=config.get('enabled', True)
    )
