"""
Malicious File Upload Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class FileUploadRule(RegexWAFRule):
    """Detects malicious file upload attempts"""
    
    # File upload patterns
    FILE_UPLOAD_PATTERNS = [
        # Dangerous PHP extensions
        r"(\.php[0-9]?$)",
        r"(\.phtml$)",
        r"(\.php3$)",
        r"(\.php4$)",
        r"(\.php5$)",
        r"(\.php7$)",
        r"(\.phps$)",
        r"(\.pht$)",
        r"(\.phar$)",
        
        # Java/J2EE extensions
        r"(\.jsp$)",
        r"(\.jspx$)",
        r"(\.jsw$)",
        r"(\.jsv$)",
        r"(\.jspf$)",
        r"(\.war$)",
        r"(\.ear$)",
        r"(\.jar$)",
        
        # ASP/ASPX extensions
        r"(\.asp$)",
        r"(\.aspx$)",
        r"(\.cer$)",
        r"(\.asa$)",
        r"(\.asax$)",
        
        # Script extensions
        r"(\.sh$)",
        r"(\.bash$)",
        r"(\.cgi$)",
        r"(\.pl$)",
        r"(\.py$)",
        r"(\.rb$)",
        
        # Executable extensions
        r"(\.exe$)",
        r"(\.dll$)",
        r"(\.msi$)",
        r"(\.bat$)",
        r"(\.cmd$)",
        r"(\.com$)",
        r"(\.scr$)",
        r"(\.vbs$)",
        
        # Double extensions (bypass attempts)
        r"(\.jpg\.php)",
        r"(\.png\.php)",
        r"(\.gif\.php)",
        r"(\.pdf\.php)",
        r"(\.txt\.php)",
        r"(\.doc\.php)",
        r"(\.(jpg|png|gif|pdf)\.jsp)",
        r"(\.(jpg|png|gif|pdf)\.asp)",
        
        # Null byte bypass
        r"(\.php%00\.)",
        r"(\.jsp%00\.)",
        r"(\.asp%00\.)",
        
        # MIME type manipulation in content
        r"(Content-Type:.*application/x-php)",
        r"(Content-Type:.*application/x-httpd-php)",
        r"(Content-Type:.*text/x-php)",
        
        # Web shells in content
        r"(<?php.*system\()",
        r"(<?php.*exec\()",
        r"(<?php.*shell_exec\()",
        r"(<?php.*passthru\()",
        r"(<\?php.*eval\()",
        
        # .htaccess upload
        r"(\.htaccess$)",
        r"(\.htpasswd$)",
        
        # Server configs
        r"(web\.config$)",
        r"(\.config$)",
        
        # SVG with scripts (XSS via SVG)
        r"(\.svg.*<script)",
        r"(\.svg.*onload=)",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.MEDIUM,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Malicious File Upload",
            patterns=self.FILE_UPLOAD_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_file_upload_rule(config: dict = None) -> FileUploadRule:
    """
    Factory function to create file upload rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        FileUploadRule instance
    """
    if config is None:
        config = {}
    
    return FileUploadRule(
        severity=Severity(config.get('severity', 'medium')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
