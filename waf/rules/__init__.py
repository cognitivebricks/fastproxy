"""
WAF Rules Package
"""

from waf.rules.sql_injection import create_sql_injection_rule
from waf.rules.xss import create_xss_rule
from waf.rules.path_traversal import create_path_traversal_rule
from waf.rules.command_injection import create_command_injection_rule
from waf.rules.ssrf import create_ssrf_rule
from waf.rules.file_inclusion import create_file_inclusion_rule
from waf.rules.xxe import create_xxe_rule
from waf.rules.nosql_injection import create_nosql_injection_rule
from waf.rules.ldap_injection import create_ldap_injection_rule
from waf.rules.template_injection import create_template_injection_rule
from waf.rules.header_injection import create_header_injection_rule
from waf.rules.open_redirect import create_open_redirect_rule
from waf.rules.file_upload import create_file_upload_rule
from waf.rules.sensitive_data import create_sensitive_data_rule

__all__ = [
    'create_sql_injection_rule',
    'create_xss_rule',
    'create_path_traversal_rule',
    'create_command_injection_rule',
    'create_ssrf_rule',
    'create_file_inclusion_rule',
    'create_xxe_rule',
    'create_nosql_injection_rule',
    'create_ldap_injection_rule',
    'create_template_injection_rule',
    'create_header_injection_rule',
    'create_open_redirect_rule',
    'create_file_upload_rule',
    'create_sensitive_data_rule',
]
