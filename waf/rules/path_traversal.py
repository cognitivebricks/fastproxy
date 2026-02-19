"""
Path Traversal / Directory Traversal Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class PathTraversalRule(RegexWAFRule):
    """Detects path traversal / directory traversal attacks"""
    
    # Path traversal patterns
    PATH_TRAVERSAL_PATTERNS = [
        # Basic traversal
        r"(\.\./)",                     # ../
        r"(\.\.\\)",                    # ..\
        
        # URL encoded variations
        r"(%2e%2e/)",                   # URL encoded ../
        r"(%2e%2e\\)",                  # URL encoded ..\
        r"(\.\.%2f)",                   # Mixed encoding
        r"(%252e%252e)",                # Double URL encoding
        r"(%c0%ae%c0%ae/)",            # UTF-8 encoding
        r"(%uff0e%uff0e/)",            # Unicode encoding
        
        # Unix system files
        r"(/etc/passwd)",
        r"(/etc/shadow)",
        r"(/etc/hosts)",
        r"(/etc/group)",
        r"(/proc/self/environ)",
        r"(/root/)",
        r"(/home/\w+/\.ssh)",
        
        # Windows system paths
        r"(c:\\windows)",
        r"(c:\\winnt)",
        r"(c:\\inetpub)",
        r"(\\windows\\system32)",
        r"(boot\.ini)",
        r"(win\.ini)",
        r"(system\.ini)",
        
        # Bypass attempts
        r"(\.\.;/)",                    # Unicode bypass
        r"(\.\./\.\./\.\./)",          # Multiple levels
        r"(\.\.\\\.\.\\\.\.\\)",       # Windows multiple levels
        r"(\.\.///)",                   # Extra slashes
        r"(\.\.\\\\\\)",               # Extra backslashes
        
        # Null byte injection (for older systems)
        r"(\.\.%00)",
        r"(%00/\.\./)",
        
        # Web config files
        r"(\.env)",
        r"(web\.config)",
        r"(\.htaccess)",
        r"(\.htpasswd)",
        r"(wp-config\.php)",
        r"(config\.php)",
        r"(database\.yml)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.CRITICAL,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Path Traversal",
            patterns=self.PATH_TRAVERSAL_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_path_traversal_rule(config: dict = None) -> PathTraversalRule:
    """
    Factory function to create path traversal rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        PathTraversalRule instance
    """
    if config is None:
        config = {}
    
    return PathTraversalRule(
        severity=Severity(config.get('severity', 'critical')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
