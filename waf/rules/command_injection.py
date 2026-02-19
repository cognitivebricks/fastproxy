"""
Command Injection / Remote Code Execution Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class CommandInjectionRule(RegexWAFRule):
    """Detects command injection and RCE attempts"""
    
    # Command injection patterns
    COMMAND_INJECTION_PATTERNS = [
        # Unix command separators
        r"(\||&|;|`)",                  # |, &, ;, `
        r"(\$\(.*\))",                  # $()
        r"(\$\{.*\})",                  # ${}
        r"(%0a|%0d|\n|\r)",            # Newline injection
        
        # Common Unix commands
        r"(\bbash\b|\bsh\b|\bzsh\b|\bksh\b)",
        r"(\bcat\b|\bls\b|\bpwd\b)",
        r"(\bwhoami\b|\buname\b|\bid\b)",
        r"(\bwget\b|\bcurl\b|\bfetch\b)",
        r"(\bnc\b|\bnetcat\b|\bncat\b)",
        r"(\bchmod\b|\bchown\b|\bchgrp\b)",
        r"(\brm\b|\bmv\b|\bcp\b|\bdd\b)",
        r"(\bkill\b|\bpkill\b|\bkillall\b)",
        r"(\bps\b|\btop\b|\bhtop\b)",
        r"(\bfind\b|\bgrep\b|\bawk\b|\bsed\b)",
        r"(\btar\b|\bgzip\b|\bbzip2\b)",
        r"(\bsudo\b|\bsu\b)",
        
        # Windows commands
        r"(cmd\.exe|cmd\b)",
        r"(powershell\.exe|powershell\b)",
        r"(\bnet\b\s+\w+)",
        r"(\btasklist\b|\btaskkill\b)",
        r"(\bwmic\b|\breg\b)",
        r"(\bping\b|\bipconfig\b)",
        
        # Code execution functions (PHP, Python, etc.)
        r"(eval\s*\()",
        r"(exec\s*\()",
        r"(system\s*\()",
        r"(shell_exec\s*\()",
        r"(passthru\s*\()",
        r"(proc_open\s*\()",
        r"(popen\s*\()",
        r"(pcntl_exec\s*\()",
        r"(__import__\s*\()",
        
        # Reverse shells
        r"(/bin/sh|\bsh\b.*-i)",
        r"(bash.*-i.*>&)",
        r"(nc.*-e.*/bin/sh)",
        r"(nc.*-e.*cmd\.exe)",
        r"(/dev/tcp/)",
        r"(socat.*exec:)",
        
        # Scripting interpreters
        r"(\bperl\b|\bpython\b|\bruby\b|\bnode\b)",
        r"(\bphp\b|\btclsh\b|\blua\b)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.CRITICAL,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Command Injection",
            patterns=self.COMMAND_INJECTION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_command_injection_rule(config: dict = None) -> CommandInjectionRule:
    """
    Factory function to create command injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        CommandInjectionRule instance
    """
    if config is None:
        config = {}
    
    return CommandInjectionRule(
        severity=Severity(config.get('severity', 'critical')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
