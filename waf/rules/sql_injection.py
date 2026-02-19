"""
SQL Injection Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class SQLInjectionRule(RegexWAFRule):
    """Detects SQL injection attacks"""
    
    # SQL injection patterns
    SQL_PATTERNS = [
        # SQL keywords
        r"(\bunion\b.*\bselect\b)",
        r"(\bselect\b.*\bfrom\b)",
        r"(\binsert\b.*\binto\b)",
        r"(\bupdate\b.*\bset\b)",
        r"(\bdelete\b.*\bfrom\b)",
        r"(\bdrop\b.*\btable\b)",
        r"(\bcreate\b.*\btable\b)",
        r"(\balter\b.*\btable\b)",
        r"(\btruncate\b.*\btable\b)",
        
        # SQL comments
        r"(--|#|/\*|\*/)",
        
        # SQL logic operators with suspicious patterns
        r"(\b(or|and)\b\s*[\d\w]+\s*=\s*[\d\w]+)",  # OR 1=1, AND 1=1
        r"(\b(or|and)\b\s*['\"].*['\"])",  # OR 'x'='x'
        
        # SQL string manipulation
        r"(;.*\b(drop|delete|update|insert|create|alter)\b)",
        r"(\bexec\b.*\()",
        r"(\bexecute\b.*\()",
        
        # SQL special characters
        r"(';\s*--)",  # '; --
        r"('\s*or\s*')",  # ' or '
        r"('\s*and\s*')",  # ' and '
        
        # SQL functions commonly used in attacks
        r"(\bconcat\b.*\()",
        r"(\bchar\b.*\()",
        r"(\bcast\b.*\()",
        r"(\bconvert\b.*\()",
        
        # Time-based blind SQL injection
        r"(\bwaitfor\b.*\bdelay\b)",
        r"(\bsleep\b\s*\()",
        r"(\bbenchmark\b\s*\()",
        
        # Information schema queries
        r"(information_schema)",
        r"(sys\.tables)",
        r"(sysobjects)",
        
        # Hex encoding attempts
        r"(0x[0-9a-f]+)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.CRITICAL,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="SQL Injection",
            patterns=self.SQL_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_sql_injection_rule(config: dict = None) -> SQLInjectionRule:
    """
    Factory function to create SQL injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        SQLInjectionRule instance
    """
    if config is None:
        config = {}
    
    return SQLInjectionRule(
        severity=Severity(config.get('severity', 'critical')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
