"""
WAF Rule Engine - Base classes for WAF rules
"""
import re
import logging
from abc import ABC, abstractmethod
from fastapi import Request
from typing import List, Optional
from urllib.parse import unquote

from waf.models import WAFRuleResult, Severity, Action

logger = logging.getLogger(__name__)


class WAFRule(ABC):
    """Abstract base class for WAF rules"""
    
    def __init__(
        self,
        name: str,
        severity: Severity,
        action: Action,
        enabled: bool = True
    ):
        """
        Initialize WAF rule
        
        Args:
            name: Rule name
            severity: Attack severity level
            action: Action to take (allow, log, block)
            enabled: Whether rule is enabled
        """
        self.name = name
        self.severity = severity
        self.action = action
        self.enabled = enabled
        self.matches = 0  # Count of matches
    
    @abstractmethod
    async def check(self, request: Request) -> Optional[WAFRuleResult]:
        """
        Check request against rule
        
        Args:
            request: FastAPI request
        
        Returns:
            WAFRuleResult if violation detected, None otherwise
        """
        pass
    
    def _should_block(self) -> bool:
        """Determine if rule should block requests"""
        return self.action == Action.BLOCK
    
    def _decode_string(self, value: str, levels: int = 2) -> str:
        """
        URL decode string multiple times to catch encoded attacks
        
        Args:
            value: String to decode
            levels: Number of decoding levels
        
        Returns:
            Decoded string
        """
        decoded = value
        for _ in range(levels):
            try:
                new_decoded = unquote(decoded)
                if new_decoded == decoded:
                    break
                decoded = new_decoded
            except Exception:
                break
        return decoded


class RegexWAFRule(WAFRule):
    """WAF rule based on regex patterns"""
    
    def __init__(
        self,
        name: str,
        patterns: List[str],
        severity: Severity,
        action: Action,
        enabled: bool = True,
        case_sensitive: bool = False
    ):
        """
        Initialize regex-based WAF rule
        
        Args:
            name: Rule name
            patterns: List of regex patterns to match
            severity: Attack severity
            action: Action to take
            enabled: Whether rule is enabled
            case_sensitive: Whether pattern matching is case-sensitive
        
        Raises:
            ValueError: If any regex pattern is invalid
        """
        super().__init__(name, severity, action, enabled)
        flags = 0 if case_sensitive else re.IGNORECASE
        
        # Compile patterns with error handling
        self.patterns = []
        invalid_patterns = []
        
        for pattern in patterns:
            try:
                compiled = re.compile(pattern, flags)
                self.patterns.append(compiled)
            except re.error as e:
                logger.error(f"Invalid regex pattern in {name}: '{pattern}'. Error: {e}")
                invalid_patterns.append((pattern, str(e)))
        
        # Warn if some patterns failed but don't fail initialization
        if invalid_patterns:
            logger.warning(
                f"{name}: {len(invalid_patterns)} invalid patterns out of {len(patterns)} total. "
                f"Rule will continue with {len(self.patterns)} valid patterns."
            )
        
        if len(self.patterns) == 0:
            logger.error(f"{name}: No valid regex patterns! Rule will be ineffective.")
        else:
            logger.debug(f"{name}: Compiled {len(self.patterns)} regex patterns")
    
    async def check(self, request: Request) -> Optional[WAFRuleResult]:
        """Check request against regex patterns"""
        if not self.enabled:
            return None
        
        try:
            # Check URL path and query string
            url_to_check = str(request.url)
            decoded_url = self._decode_string(url_to_check)
            
            for pattern in self.patterns:
                try:
                    if pattern.search(decoded_url):
                        self.matches += 1
                        return WAFRuleResult(
                            blocked=self._should_block(),
                            rule_name=self.name,
                            severity=self.severity,
                            message=f"{self.name} detected in URL",
                            matched_pattern=pattern.pattern,
                            location="url"
                        )
                except re.error as e:
                    logger.error(f"Regex error in pattern {pattern.pattern}: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error checking URL in {self.name}: {e}")
            # Continue checking other locations
        
        # Check headers
        try:
            for header_name, header_value in request.headers.items():
                decoded_value = self._decode_string(str(header_value))
                for pattern in self.patterns:
                    try:
                        if pattern.search(decoded_value):
                            self.matches += 1
                            return WAFRuleResult(
                                blocked=self._should_block(),
                                rule_name=self.name,
                                severity=self.severity,
                                message=f"{self.name} detected in header: {header_name}",
                                matched_pattern=pattern.pattern,
                                location=f"header:{header_name}"
                            )
                    except re.error as e:
                        logger.error(f"Regex error in pattern {pattern.pattern}: {e}")
                        continue
        
        except Exception as e:
            logger.error(f"Error checking headers in {self.name}: {e}")
            # Continue to body check
        
        # Check request body (for POST/PUT requests)
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                if body:
                    body_str = body.decode('utf-8', errors='ignore')
                    decoded_body = self._decode_string(body_str)
                    
                    for pattern in self.patterns:
                        if pattern.search(decoded_body):
                            self.matches += 1
                            return WAFRuleResult(
                                blocked=self._should_block(),
                                rule_name=self.name,
                                severity=self.severity,
                                message=f"{self.name} detected in request body",
                                matched_pattern=pattern.pattern,
                                location="body"
                            )
            except Exception as e:
                logger.debug(f"Error reading body for WAF check: {e}")
        
        return None
