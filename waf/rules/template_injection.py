"""
Server-Side Template Injection (SSTI) Detection Rule
"""
from waf.engine import RegexWAFRule
from waf.models import Severity, Action


class TemplateInjectionRule(RegexWAFRule):
    """Detects Server-Side Template Injection (SSTI) attacks"""
    
    # Template injection patterns
    TEMPLATE_INJECTION_PATTERNS = [
        # Jinja2 / Flask (Python)
        r"({{.*}})",
        r"({%.*%})",
        r"({{.*\.__class__)",
        r"({{.*\.__mro__)",
        r"({{.*\.__subclasses__)",
        r"({{.*\.__globals__)",
        r"({{.*\.__builtins__)",
        r"({{.*\.__import__)",
        r"({{.*\.popen)",
        r"({{.*\.read\(\)}})",
        r"({{.*config)",
        r"({{.*request\.)",
        
        # Twig (PHP)
        r"({{.*_self)",
        r"({{.*app\.)",
        r"({{.*_context)",
        
        # FreeMarker (Java)
        r"(<#.*>)",
        r"(<#assign)",
        r"(<#import)",
        r"(\${.*})",
        r"(<#if.*>)",
        
        # Velocity (Java)
        r"(#set\s*\()",
        r"(#foreach)",
        r"(\$\{.*\})",
        r"(#include)",
        
        # ERB (Ruby)
        r"(<%=.*%>)",
        r"(<%.*%>)",
        r"(<%.*system.*%>)",
        r"(<%.*`.*`.*%>)",
        
        # Smarty (PHP)
        r"({literal})",
        r"({php})",
        r"({if.*})",
        r"(\$smarty\.)",
        
        # Thymeleaf (Java)
        r"(th:.*=.*\$\{)",
        r"(__\${)",
        r"(T\(java\.lang\.Runtime\))",
        
        # Pug/Jade (Node.js)
        r"(#\{.*\})",
        r"(!=#\{.*\})",
        
        # Handlebars (JavaScript)
        r"({{.*this\.)",
        r"({{.*lookup)",
        
        # Common SSTI payloads
        r"({{7\*7}})",
        r"({{.*\[.*\]}})",
        r"({%.*import.*%})",
        r"({{.*\..*\(.*\)}})",
    ]
    
    def __init__(
        self,
        severity: Severity = Severity.HIGH,
        action: Action = Action.BLOCK,
        enabled: bool = True
    ):
        super().__init__(
            name="Template Injection (SSTI)",
            patterns=self.TEMPLATE_INJECTION_PATTERNS,
            severity=severity,
            action=action,
            enabled=enabled,
            case_sensitive=False
        )


def create_template_injection_rule(config: dict = None) -> TemplateInjectionRule:
    """
    Factory function to create template injection rule from config
    
    Args:
        config: Configuration dictionary
    
    Returns:
        TemplateInjectionRule instance
    """
    if config is None:
        config = {}
    
    return TemplateInjectionRule(
        severity=Severity(config.get('severity', 'high')),
        action=Action(config.get('action', 'block')),
        enabled=config.get('enabled', True)
    )
