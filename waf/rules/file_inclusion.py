"""
Local/Remote File Inclusion (LFI/RFI) Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class FileInclusionRule(RegexWAFRule):
    """Detects Local and Remote File Inclusion attacks"""
    
    # File inclusion patterns
    FILE_INCLUSION_PATTERNS = [
        # PHP wrappers
        r"(php://filter)",
        r"(php://input)",
        r"(php://output)",
        r"(php://fd)",
        r"(php://memory)",
        r"(php://temp)",
        r"(data://text/plain)",
        r"(expect://)",
        r"(zip://)",
        r"(phar://)",
        r"(rar://)",
        
        # Null byte injection
        r"(%00|\\0|%2500)",
        r"(\.php%00\.)",
        
        # Remote includes
        r"(http://.*\.(txt|php|inc|phtml))",
        r"(https://.*\.(txt|php|inc|phtml))",
        r"(ftp://.*\.(txt|php|inc))",
        
        # Common LFI targets
        r"(/proc/self/environ)",
        r"(/proc/self/cmdline)",
        r"(/var/log/apache)",
        r"(/var/log/nginx)",
        r"(/var/log/auth\.log)",
        r"(/var/log/syslog)",
        r"(/var/log/mail)",
        r"(/var/mail/)",
        
        # Include parameter patterns
        r"(\?.*=.*\.\./)",
        r"(\?.*file=.*php)",
        r"(\?.*page=.*\.\./)",
        r"(\?.*include=)",
        r"(\?.*require=)",
        
        # Base64 encoded wrappers
        r"(data:;base64,)",
        r"(data:text/html;base64,)",
        
        # Log poisoning
        r"(access\.log|error\.log)",
        r"(/var/www/logs)",
        
        # Session file inclusion
        r"(/tmp/sess_)",
        r"(/var/lib/php/sessions)",
        
        # Configuration files
        r"(\.\..*config\.php)",
        r"(\.\..*database\.php)",
        r"(\.\..*settings\.php)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="File Inclusion (LFI/RFI)",
            patterns=self.FILE_INCLUSION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_file_inclusion_rule(config: dict = None) -> FileInclusionRule:
    """
    Factory function to create file inclusion rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        FileInclusionRule instance
    """
    if config is None:
        config = {}
    
    return FileInclusionRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
