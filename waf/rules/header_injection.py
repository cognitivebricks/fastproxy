"""
HTTP Header Injection Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class HeaderInjectionRule(RegexWAFRule):
    """Detects HTTP header injection / response splitting attacks"""
    
    # Header injection patterns
    HEADER_INJECTION_PATTERNS = [
        # CRLF injection (URL encoded)
        r"(%0d%0a)",                    # \r\n
        r"(%0a%0d)",                    # \n\r
        r"(%0d)",                       # \r
        r"(%0a)",                       # \n
        r"(%0D%0A)",                    # Uppercase
        r"(%0A%0D)",
        
        # CRLF injection (literal)
        r"(\\r\\n)",
        r"(\\n\\r)",
        r"(\\r)",
        r"(\\n)",
        r"(\r\n)",
        r"(\n\r)",
        
        # Double CRLF (response splitting)
        r"(%0d%0a%0d%0a)",
        r"(\\r\\n\\r\\n)",
        r"(\r\n\r\n)",
        r"(\n\n)",
        
        # Header manipulation
        r"(%0d%0aSet-Cookie:)",
        r"(%0d%0aContent-Length:)",
        r"(%0d%0aContent-Type:)",
        r"(%0d%0aLocation:)",
        r"(%0d%0aX-.*:)",
        
        # Literal header injection
        r"(\nSet-Cookie:)",
        r"(\rSet-Cookie:)",
        r"(\nLocation:)",
        r"(\rLocation:)",
        r"(\nContent-Type:)",
        
        # Response splitting patterns
        r"(\\r\\nHTTP/)",
        r"(%0d%0aHTTP/)",
        r"(\r\nHTTP/1\.)",
        
        # Unicode/UTF-8 encoded CRLF
        r"(%c0%aa)",                    # UTF-8 LF
        r"(%c0%ad)",                    # UTF-8 CR
        r"(%e0%80%aa)",                 # UTF-8 LF overlong
        r"(%e0%80%ad)",                 # UTF-8 CR overlong
        
        # Other encodings
        r"(%u000a)",                    # Unicode LF
        r"(%u000d)",                    # Unicode CR
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.MEDIUM,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Header Injection",
            patterns=self.HEADER_INJECTION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_header_injection_rule(config: dict = None) -> HeaderInjectionRule:
    """
    Factory function to create header injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        HeaderInjectionRule instance
    """
    if config is None:
        config = {}
    
    return HeaderInjectionRule(
        severity=Severity(config.get('severity', 'medium')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
