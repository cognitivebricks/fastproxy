"""
Open Redirect Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class OpenRedirectRule(RegexWAFRule):
    """Detects open redirect vulnerabilities"""
    
    # Open redirect patterns
    OPEN_REDIRECT_PATTERNS = [
        # Common redirect parameters with external URLs
        r"(redirect=https?://)",
        r"(url=https?://)",
        r"(next=https?://)",
        r"(return=https?://)",
        r"(goto=https?://)",
        r"(destination=https?://)",
        r"(returnUrl=https?://)",
        r"(returnTo=https?://)",
        r"(redir=https?://)",
        r"(callback=https?://)",
        r"(continue=https?://)",
        r"(target=https?://)",
        r"(out=https?://)",
        
        # Protocol-relative URLs (//example.com)
        r"(redirect=//[a-z0-9])",
        r"(url=//[a-z0-9])",
        r"(next=//[a-z0-9])",
        r"(return=//[a-z0-9])",
        r"(goto=//[a-z0-9])",
        
        # URL encoding bypass
        r"(redirect=%2f%2f)",
        r"(url=%2f%2f)",
        r"(next=%2f%2f)",
        
        # Backslash bypass (\\example.com)
        r"(redirect=\\\\)",
        r"(url=\\\\)",
        r"(next=\\\\)",
        
        # JavaScript URLs
        r"(redirect=javascript:)",
        r"(url=javascript:)",
        r"(next=javascript:)",
        
        # Data URLs
        r"(redirect=data:)",
        r"(url=data:)",
        
        # Mixed encoding
        r"(redirect=.*%09%2f%2f)",
        r"(url=.*%09%2f%2f)",
        
        # @ symbol bypass (http://trusted@evil.com)
        r"(redirect=.*@.*\.(com|net|org))",
        r"(url=.*@.*\.(com|net|org))",
        
        # Common phishing domains
        r"(redirect=.*bit\.ly)",
        r"(url=.*tinyurl\.com)",
        r"(redirect=.*goo\.gl)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.MEDIUM,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Open Redirect",
            patterns=self.OPEN_REDIRECT_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_open_redirect_rule(config: dict = None) -> OpenRedirectRule:
    """
    Factory function to create open redirect rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        OpenRedirectRule instance
    """
    if config is None:
        config = {}
    
    return OpenRedirectRule(
        severity=Severity(config.get('severity', 'medium')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
