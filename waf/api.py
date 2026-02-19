"""
WAF Admin API endpoints
"""
import logging
from fastapi import APIRouter, Request, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Dict

from security.auth import require_admin

logger = logging.getLogger(__name__)

router = APIRouter()


class WAFStatsResponse(BaseModel):
    """WAF statistics response"""
    enabled: bool
    mode: str
    requests_checked: int
    attacks_blocked: int
    attacks_logged: int
    sql_injection_attempts: int
    xss_attempts: int
    block_rate: float


class WAFRuleInfo(BaseModel):
    """WAF rule information"""
    name: str
    enabled: bool
    severity: str
    action: str
    matches: int


class WAFRulesResponse(BaseModel):
    """WAF rules list response"""
    mode: str
    total_rules: int
    enabled_rules: int
    rules: List[WAFRuleInfo]


@router.get("/stats", response_model=WAFStatsResponse)
async def get_waf_stats(
    request: Request,
    username: str = Depends(require_admin)
):
    """
    Get WAF statistics
    
    Returns attack statistics, block rates, and WAF status.
    Requires admin authentication.
    """
    if not hasattr(request.app.state, 'waf_middleware'):
        raise HTTPException(status_code=503, detail="WAF not initialized")
    
    waf = request.app.state.waf_middleware
    stats = waf.stats
    
    return WAFStatsResponse(
        enabled=waf.mode != "off",
        mode=waf.mode,
        requests_checked=stats.requests_checked,
        attacks_blocked=stats.attacks_blocked,
        attacks_logged=stats.attacks_logged,
        sql_injection_attempts=stats.sql_injection_attempts,
        xss_attempts=stats.xss_attempts,
        block_rate=stats.block_rate
    )


@router.get("/rules", response_model=WAFRulesResponse)
async def get_waf_rules(
    request: Request,
    username: str = Depends(require_admin)
):
    """
    List all WAF rules and their status
    
    Returns information about all configured WAF rules.
    Requires admin authentication.
    """
    if not hasattr(request.app.state, 'waf_middleware'):
        raise HTTPException(status_code=503, detail="WAF not initialized")
    
    waf = request.app.state.waf_middleware
    
    rules_info = []
    for rule in waf.rules:
        rules_info.append(WAFRuleInfo(
            name=rule.name,
            enabled=rule.enabled,
            severity=rule.severity.value,
            action=rule.action.value,
            matches=rule.matches
        ))
    
    enabled_count = sum(1 for r in waf.rules if r.enabled)
    
    return WAFRulesResponse(
        mode=waf.mode,
        total_rules=len(waf.rules),
        enabled_rules=enabled_count,
        rules=rules_info
    )
