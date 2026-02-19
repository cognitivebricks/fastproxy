"""
Server-Side Request Forgery (SSRF) Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class SSRFRule(RegexWAFRule):
    """Detects SSRF (Server-Side Request Forgery) attempts"""
    
    # SSRF patterns
    SSRF_PATTERNS = [
        # Localhost variations
        r"(127\.0\.0\.1|localhost)",
        r"(0\.0\.0\.0)",
        r"(::1)",                       # IPv6 localhost
        r"(0x7f\.0x0\.0x0\.0x1)",      # Hex encoded localhost
        r"(2130706433)",                # Decimal localhost
        r"(017700000001)",              # Octal localhost
        
        # Private IP ranges (RFC 1918)
        r"(10\.\d{1,3}\.\d{1,3}\.\d{1,3})",           # 10.0.0.0/8
        r"(172\.(1[6-9]|2[0-9]|3[0-1])\.\d{1,3}\.\d{1,3})",  # 172.16.0.0/12
        r"(192\.168\.\d{1,3}\.\d{1,3})",              # 192.168.0.0/16
        
        # Link-local addresses
        r"(169\.254\.\d{1,3}\.\d{1,3})",  # 169.254.0.0/16
        
        # Cloud metadata endpoints
        r"(169\.254\.169\.254)",          # AWS/Azure/GCP metadata
        r"(metadata\.google\.internal)",
        r"(169\.254\.169\.253)",          # Oracle Cloud
        r"(fd00:ec2::)",                  # AWS IPv6 metadata
        
        # Localhost domain variations
        r"(\blocalhost\b|\b127\b)",
        r"(\.local\b|\.localhost\b)",
        r"(\.internal\b|\.corp\b)",
        r"(\.lan\b|\.home\b)",
        
        # Dangerous URL schemes
        r"(file://)",
        r"(dict://)",
        r"(gopher://)",
        r"(ftp://.*@)",                   # FTP with credentials
        r"(tftp://)",
        r"(ldap://)",
        r"(ldaps://)",
        
        # URL encoding bypass
        r"(0x0?7f\.|0177\.)",            # Hex/octal localhost
        r"(%32%35%35)",                   # URL encoded "255"
        r"(0+\.0+\.0+\.0+)",             # Leading zeros
        
        # IPv6 bypass attempts
        r"(\[::\]|0:0:0:0:0:0:0:1)",
        r"(0000:0000:0000:0000:0000:0000:0000:0001)",
        
        # Domain variations
        r"(localtest\.me)",
        r"(spoofed\.burpcollaborator\.net)",
        r"(\w+\.burpcollaborator\.net)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="SSRF (Server-Side Request Forgery)",
            patterns=self.SSRF_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_ssrf_rule(config: dict = None) -> SSRFRule:
    """
    Factory function to create SSRF rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        SSRFRule instance
    """
    if config is None:
        config = {}
    
    return SSRFRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
