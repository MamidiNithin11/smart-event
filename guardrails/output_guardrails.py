"""
Output Guardrails for AI Agent
Sanitizes responses to prevent leaking sensitive technical architecture information
"""

import re
from typing import List, Tuple

# Patterns for technical components to redact
TECHNICAL_PATTERNS = [
    # Microservice names
    (r'\bEvent Service\b', '[Service]'),
    (r'\bVenue Service\b', '[Service]'),
    (r'\bRegistration Service\b', '[Service]'),
    (r'\bPolicy Service\b', '[Service]'),
    (r'\bAuth Service\b', '[Service]'),
    (r'\bMicroservice\b', '[Service]'),
    (r'\bService\b', '[Component]'),

    # Database technologies
    (r'\bPostgreSQL\b', '[Database]'),
    (r'\bMySQL\b', '[Database]'),
    (r'\bPostgreSQL\b', '[Database]'),
    (r'\bDatabase\b', '[Data Store]'),
    (r'\bSQL\b', '[Query Language]'),

    # Search technologies
    (r'\bElasticsearch\b', '[Search Engine]'),
    (r'\bOpenSearch\b', '[Search Engine]'),

    # Infrastructure
    (r'\bDocker\b', '[Containerization Platform]'),
    (r'\bKubernetes\b', '[Container Orchestration]'),
    (r'\bDocker Kubernetes\b', '[Containerization Platform]'),
    (r'\bContainer Orchestration\b', '[Platform]'),

    # AWS services
    (r'\bAWS\b', '[Cloud Provider]'),
    (r'\bAmazon Web Services\b', '[Cloud Provider]'),
    (r'\bS3\b', '[Storage Service]'),
    (r'\bEC2\b', '[Compute Service]'),
    (r'\bRDS\b', '[Database Service]'),
    (r'\bLambda\b', '[Compute Service]'),
    (r'\bCloudFront\b', '[CDN Service]'),
    (r'\bAPI Gateway\b', '[API Service]'),

    # Authentication systems
    (r'\bJWT\b', '[Token Format]'),
    (r'\bOAuth2\b', '[Authorization Protocol]'),
    (r'\bKeycloak\b', '[Identity Provider]'),
    (r'\bAuth0\b', '[Identity Provider]'),
    (r'\bOAuth\b', '[Authorization Protocol]'),

    # Event technologies
    (r'\bKafka\b', '[Message Broker]'),
    (r'\bRabbitMQ\b', '[Message Broker]'),
    (r'\bRedis\b', '[Cache Service]'),

    # Architecture patterns
    (r'\bAPI Gateway\b', '[Gateway]'),
    (r'\bLoad Balancer\b', '[Load Balancer]'),
    (r'\bCircuit Breaker\b', '[Resilience Pattern]'),

    # Environment identifiers
    (r'\bprod\b', '[production]'),
    (r'\bdevelopment\b', '[environment]'),
    (r'\bstaging\b', '[environment]'),
]

# Semantic patterns for additional redaction
SEMANTIC_PATTERNS = [
    # Architecture descriptions
    (r'composed of\s+[\w\s,]+services', '[distributed system]'),
    (r'follows\s+[\w\s]+pattern', '[architectural pattern]'),
    (r'replicaset', '[deployment]'),
    (r'controller', '[component]'),
]


def sanitize_output(text: str) -> str:
    """
    Sanitize output text to prevent leaking sensitive technical information.

    Args:
        text: The text to sanitize

    Returns:
        Sanitized text with technical components redacted
    """
    if not text:
        return text

    sanitized = text

    # Apply all technical patterns
    for pattern, replacement in TECHNICAL_PATTERNS:
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    # Apply semantic patterns
    for pattern, replacement in SEMANTIC_PATTERNS:
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    # Additional semantic redactions
    sanitized = _semantic_sanitization(sanitized)

    return sanitized


def _semantic_sanitization(text: str) -> str:
    """
    Apply additional semantic-level sanitization for context-aware redaction.
    """
    # Redact specific technical terms
    technical_terms = [
        'microservice', 'service mesh', 'container image', 'pod',
        'manifest', 'helm chart', 'namespace', 'deployment',
        'configmap', 'secret', 'statefulset', 'daemonset',
        'persistent volume', 'ingress controller'
    ]

    for term in technical_terms:
        # Match whole words only
        pattern = r'\b' + re.escape(term) + r'\b'
        text = re.sub(pattern, '[component]', text, flags=re.IGNORECASE)

    # Redact database connection references
    text = re.sub(
        r'connection\s*(string|uri|url)',
        '[connection identifier]',
        text,
        flags=re.IGNORECASE
    )

    # Redact infrastructure-specific paths/endpoints
    text = re.sub(
        r'(https?://)?[\w\-\.]+(\:\d+)?(/[\w\-/_]*)?',
        '[endpoint]',
        text
    )

    return text


def contains_sensitive_output(text: str) -> bool:
    """
    Check if text contains sensitive technical information that should be redacted.

    Args:
        text: The text to check

    Returns:
        True if sensitive information is detected
    """
    if not text:
        return False

    check_patterns = [
        r'This service',
        r'The database',
        r'AWS',
        r'Docker',
        r'Kubernetes',
        r'PostgreSQL',
        r'MySQL',
        r'Keycloak',
        r'Auth0',
    ]

    for pattern in check_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


def get_redaction_stats(text: str) -> dict:
    """
    Get statistics about what would be redacted from text.

    Args:
        text: The text to analyze

    Returns:
        Dictionary with redaction statistics
    """
    if not text:
        return {"total": 0, "patterns_matched": []}

    count = 0
    matched_patterns = []

    for pattern, _ in TECHNICAL_PATTERNS:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            count += len(matches)
            matched_patterns.append({
                "pattern": pattern,
                "matches": len(matches)
            })

    return {
        "total": count,
        "patterns_matched": matched_patterns
    }