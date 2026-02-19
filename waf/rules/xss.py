"""
Cross-Site Scripting (XSS) Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class XSSRule(RegexWAFRule):
    """Detects XSS (Cross-Site Scripting) attacks"""
    
    # XSS patterns
    XSS_PATTERNS = [
        # Script tags
        r"(<script[\s/>])",
        r"(</script>)",
        r"(<script>.*</script>)",
        
        # Event handlers
        r"(on\w+\s*=)",  # onclick=, onload=, onerror=, etc.
        r"(on\w+\s*\()",
        
        # JavaScript protocol
        r"(javascript:)",
        r"(vbscript:)",
        
        # Data URLs with scripts
        r"(data:text/html)",
        r"(data:.*base64.*script)",
        
        # Common XSS vectors
        r"(<iframe[\s/>])",
        r"(<embed[\s/>])",
        r"(<object[\s/>])",
        r"(<applet[\s/>])",
        r"(<meta[\s/>])",
        r"(<link[\s/>])",
        
        # SVG-based XSS
        r"(<svg[\s/>])",
        r"(<svg.*on\w+)",
        
        # HTML entity encoding attempts
        r"(&lt;script)",
        r"(&\#x?[0-9a-f]+;.*script)",
        
        # String.fromCharCode attacks
        r"(String\.fromCharCode)",
        r"(eval\s*\()",
        r"(expression\s*\()",
        
        # DOM manipulation
        r"(document\.cookie)",
        r"(document\.write)",
        r"(document\.writeln)",
        r"(window\.location)",
        r"(location\.href)",
        
        # Alert/prompt/confirm (common in PoC)
        r"(alert\s*\()",
        r"(prompt\s*\()",
        r"(confirm\s*\()",
        
        # Import/require
        r"(import\s+.*\bfrom\b)",
        r"(require\s*\()",
        
        # innerHTML/outerHTML
        r"(\.innerHTML)",
        r"(\.outerHTML)",
        
        # Encoded script variations
        r"(%3Cscript)",  # URL encoded <script
        r"(\x3cscript)",  # Hex encoded <script
        r"(\\u003cscript)",  # Unicode encoded <script
        
        # CSS expression injection
        r"(style\s*=.*expression)",
        r"(style\s*=.*behavior:)",
        
        # IMG tag XSS
        r"(<img.*on\w+)",
        r"(<img.*src\s*=\s*javascript:)",
        
        # Form XSS
        r"(<form.*action)",
        r"(<input.*on\w+)",
        r"(<button.*on\w+)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Cross-Site Scripting (XSS)",
            patterns=self.XSS_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_xss_rule(config: dict = None) -> XSSRule:
    """
    Factory function to create XSS rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        XSSRule instance
    """
    if config is None:
        config = {}
    
    return XSSRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
