"""
LDAP Injection Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class LDAPInjectionRule(RegexWAFRule):
    """Detects LDAP injection attacks"""
    
    # LDAP injection patterns
    LDAP_INJECTION_PATTERNS = [
        # LDAP special characters
        r"(\*\))",                      # *) - wildcard bypass
        r"(\(\*)",                      # (*
        r"(\)\()",                      # )(
        r"(\||\(.*\|.*\))",            # OR operator
        r"(&\(.*&.*\))",               # AND operator
        r"(\(\!\()",                   # NOT operator
        
        # LDAP filters
        r"(\(\w+=[*]\))",              # (attr=*)
        r"(\|.*\(\w+=.*\))",           # |(attr=value)
        r"(&.*\(\w+=.*\))",            # &(attr=value)
        
        # Common LDAP injection
        r"(\*\)\(\w+=\*)",             # *)(attr=*)
        r"(\*\)\(.*\|\(.*\))",         # *)(|(cn=*))
        r"(\)\(.*\|\(.*=)",            # )(|(cn=
        r"(\)\(\w+=\*\)\(\w+)",        # )(uid=*)(cn
        
        # Authentication bypass
        r"(\(\|\(\w+=\*\)\))",         # (|(uid=*))
        r"(\(&\(\w+=\*\)\))",          # (&(uid=*))
        r"(\w+=\*\)\(password=\*)",
        
        # LDAP attributes
        r"(objectClass=\*)",
        r"(cn=\*\))",
        r"(uid=\*\))",
        r"(sAMAccountName=\*)",
        
        # Blind LDAP injection
        r"(\)\(&\()",
        r"(\)\(\|)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="LDAP Injection",
            patterns=self.LDAP_INJECTION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_ldap_injection_rule(config: dict = None) -> LDAPInjectionRule:
    """
    Factory function to create LDAP injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        LDAPInjectionRule instance
    """
    if config is None:
        config = {}
    
    return LDAPInjectionRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
