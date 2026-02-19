"""
XML External Entity (XXE) Injection Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class XXERule(RegexWAFRule):
    """Detects XXE (XML External Entity) injection attacks"""
    
    # XXE patterns
    XXE_PATTERNS = [
        # DOCTYPE declarations
        r"(<!DOCTYPE\s+\w+\s+\[)",
        r"(<!DOCTYPE.*SYSTEM)",
        r"(<!DOCTYPE.*PUBLIC)",
        
        # ENTITY declarations
        r"(<!ENTITY\s+\w+)",
        r"(<!ENTITY.*SYSTEM)",
        r"(<!ENTITY.*PUBLIC)",
        
        # External entity references
        r"(SYSTEM\s+[\"']file:)",
        r"(SYSTEM\s+[\"']http:)",
        r"(SYSTEM\s+[\"']https:)",
        r"(SYSTEM\s+[\"']ftp:)",
        r"(SYSTEM\s+[\"']php:)",
        r"(SYSTEM\s+[\"']expect:)",
        
        # Entity expansion (billion laughs)
        r"(&\w+;.*&\w+;.*&\w+;)",
        r"(<!ENTITY\s+\w+\s+\"&\w+;)",
        
        # XML inclusion
        r"(<!\[CDATA\[)",
        r"(xmlns:xi=[\"']http://www\.w3\.org/2001/XInclude)",
        r"(<xi:include)",
        
        # Parameter entities
        r"(%\w+;)",
        r"(<!ENTITY\s+%\s+\w+)",
        
        # Suspicious XML patterns
        r"(file:///etc/passwd)",
        r"(file:///c:/)",
        r"(file:///windows/)",
        
        # XXE with encoding
        r"(&#x[0-9a-f]+;.*ENTITY)",
        r"(&#[0-9]+;.*ENTITY)",
        
        # Remote DTD
        r"(<!DOCTYPE.*\[.*<!ENTITY.*SYSTEM)",
        r"(<!ATTLIST.*ENTITY)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="XXE (XML External Entity)",
            patterns=self.XXE_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_xxe_rule(config: dict = None) -> XXERule:
    """
    Factory function to create XXE rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        XXERule instance
    """
    if config is None:
        config = {}
    
    return XXERule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
