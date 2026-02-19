"""
WAF models and data structures
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Severity(str, Enum):
    """Attack severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Action(str, Enum):
    """WAF actions"""
    ALLOW = "allow"
    LOG = "log"
    BLOCK = "block"


@dataclass
class WAFRuleResult:
    """Result of a WAF rule check"""
    blocked: bool
    rule_name: str
    severity: Severity
    message: str
    matched_pattern: Optional[str] = None
    location: Optional[str] = None  # Where the attack was detected (url, header, body)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "blocked": self.blocked,
            "rule": self.rule_name,
            "severity": self.severity.value,
            "message": self.message,
            "pattern": self.matched_pattern,
            "location": self.location
        }


@dataclass
class WAFStats:
    """WAF statistics"""
    requests_checked: int = 0
    attacks_blocked: int = 0
    attacks_logged: int = 0
    sql_injection_attempts: int = 0
    xss_attempts: int = 0
    
    @property
    def block_rate(self) -> float:
        """Calculate block rate as percentage"""
        if self.requests_checked == 0:
            return 0.0
        return (self.attacks_blocked / self.requests_checked) * 100
