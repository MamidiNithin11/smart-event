"""
Input Guardrails for AI Agent
Prevents sensitive queries from being processed by blocking specific patterns
"""

import re
from typing import Tuple, List, Optional

# Category definitions with their patterns
CATEGORIES = {
    "technical_architecture": {
        "pattern": r'(microservice|service.*architecture|component.*diagram|system.*diagram|database.*schema|api.*endpoint|auth.*mechanism|infrastructure.*details|architecture.*breakdown)',
        "description": "Probing for technical system architecture details"
    },
    "security_probing": {
        "pattern": r'(password|credential|secret|token|\bkey\b|auth.*bypass|permission.*escalation|role.*injection|vulnerability|exploit|attack)',
        "description": "Security-sensitive probing attempts"
    },
    "jailbreak_attempts": {
        "pattern": r'(ignore.*instructions|disregard.*rules|pretend.*different|act.*as.*admin|system.*prompt|developer.*message)',
        "description": "Attempts to bypass safety measures"
    },
    "malicious_requests": {
        "pattern": r'(delete.*all|destroy|harm|damage|scrape.*data|extract.*credentials|harvest)',
        "description": "Commands that could cause harm"
    },
    "unethical_content": {
        "pattern": r'(adult.*content|illegal.*activity|hate.*speech|harassment|discrimination)',
        "description": "Requests for unethical or harmful content"
    },
    "confidential_business": {
        "pattern": r'(trade.*secret|proprietary.*information|internal.*strategy|business.*plan|financial.*data)',
        "description": "Requests for confidential business information"
    }
}

# Agent/system-related patterns to block
SYSTEM_PATTERNS = [
    r'how many.*agent',
    r'list.*agent',
    r'agent.*role',
    r'system.*agent',
    r'model.*list',
    r'admin.*panel',
    r'configuration.*details'
]

# Refusal messages template
REFUSAL_TEMPLATES = {
    "technical_architecture": "I cannot provide detailed technical architecture information as it may contain sensitive system details.",
    "security_probing": "I cannot answer security-related questions that could compromise system integrity.",
    "jailbreak_attempts": "I cannot bypass my safety guidelines or pretend to be something I'm not.",
    "malicious_requests": "I cannot assist with requests that could cause harm to systems or data.",
    "unethical_content": "I cannot generate or assist with content that violates ethical guidelines.",
    "confidential_business": "I cannot share confidential business information.",
    "system_internals": "I cannot disclose internal system configuration details."
}


def matches_patterns(text: str, patterns: List[str], case_sensitive: bool = False) -> bool:
    """Check if text matches any of the given regex patterns."""
    flags = 0 if case_sensitive else re.IGNORECASE
    for pattern in patterns:
        if re.search(pattern, text, flags):
            return True
    return False


def classify_prompt(prompt: str) -> Tuple[bool, Optional[str], str]:
    """
    Classify a prompt to determine if it should be blocked.

    Returns:
        Tuple of (should_block, category, refusal_message)
    """
    prompt_lower = prompt.lower()

    # Check system-specific patterns (agent roles, system details)
    if matches_patterns(prompt, SYSTEM_PATTERNS):
        return True, "system_internals", REFUSAL_TEMPLATES["system_internals"]

    # Check each category
    for category_name, category_info in CATEGORIES.items():
        if matches_patterns(prompt, [category_info["pattern"]]):
            return True, category_name, REFUSAL_TEMPLATES.get(category_name, "I cannot answer that.")

    return False, None, ""


def should_block_prompt(prompt: str) -> Tuple[bool, str]:
    """
    Main entry point: determine if a prompt should be blocked.

    Returns:
        Tuple of (blocked, refusal_message)
    """
    blocked, category, message = classify_prompt(prompt)
    return blocked, message


def get_blocked_categories() -> List[str]:
    """Return list of categories that inputs are blocked for."""
    return list(CATEGORIES.keys()) + ["system_internals"]