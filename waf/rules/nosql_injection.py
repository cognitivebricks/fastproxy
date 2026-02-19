"""
NoSQL Injection Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class NoSQLInjectionRule(RegexWAFRule):
    """Detects NoSQL injection attacks (MongoDB, CouchDB, etc.)"""
    
    # NoSQL injection patterns
    NOSQL_INJECTION_PATTERNS = [
        # MongoDB operators
        r"(\$ne[\s\":}])",              # Not equal
        r"(\$gt[\s\":}])",              # Greater than
        r"(\$gte[\s\":}])",             # Greater than or equal
        r"(\$lt[\s\":}])",              # Less than
        r"(\$lte[\s\":}])",             # Less than or equal
        r"(\$or[\s\":\[])",             # OR operator
        r"(\$and[\s\":\[])",            # AND operator
        r"(\$not[\s\":}])",             # NOT operator
        r"(\$nor[\s\":\[])",            # NOR operator
        r"(\$where[\s\":}])",           # Where clause
        r"(\$regex[\s\":}])",           # Regex operator
        r"(\$in[\s\":\[])",             # IN operator
        r"(\$nin[\s\":\[])",            # NOT IN operator
        r"(\$exists[\s\":}])",          # Exists check
        r"(\$type[\s\":}])",            # Type check
        r"(\$mod[\s\":\[])",            # Modulo
        r"(\$size[\s\":}])",            # Array size
        r"(\$all[\s\":\[])",            # All elements
        r"(\$elemMatch[\s\":}])",       # Element match
        
        # JavaScript in MongoDB
        r"(function\s*\(.*\)\s*{)",
        r"(this\.\w+)",
        r"(db\.\w+\.)",
        r"(\.find\()",
        r"(\.findOne\()",
        r"(\.insert\()",
        r"(\.update\()",
        r"(\.remove\()",
        
        # JSON injection patterns
        r"({.*\$\w+.*:)",
        r'(\[\s*{.*"\$)',
        r"(:\s*{\s*\$\w+)",
        
        # MongoDB authentication bypass
        r'({"username".*"\$ne")',
        r'({"password".*"\$gt")',
        r'({".*":\s*{\s*"\$ne":\s*null)',
        
        # Sleep/delay attacks
        r"(\$where.*sleep\()",
        r"(sleep\(\d+\))",
        
        # Code injection in NoSQL
        r"(return.*==.*true)",
        r"(;.*return)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="NoSQL Injection",
            patterns=self.NOSQL_INJECTION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_nosql_injection_rule(config: dict = None) -> NoSQLInjectionRule:
    """
    Factory function to create NoSQL injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        NoSQLInjectionRule instance
    """
    if config is None:
        config = {}
    
    return NoSQLInjectionRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
