from reporadar.models import RadarResult, RepoEvent


def classify_risk(event: RepoEvent) -> RadarResult:
    score = 0
    reasons: list[str] = []

    if event.public_api_touched:
        score += 3
        reasons.append("public API changed")
    if event.security_sensitive:
        score += 4
        reasons.append("security-sensitive area touched")
    if event.ci_or_release_touched:
        score += 3
        reasons.append("CI or release flow changed")
    if event.schema_touched:
        score += 3
        reasons.append("schema or persistence changed")
    if event.files_changed >= 25:
        score += 1
        reasons.append("large change set")

    if score >= 6:
        risk = "critical"
        approval_needed = True
        recommended_action = "Pause and request human approval before any action."
    elif score >= 4:
        risk = "high"
        approval_needed = True
        recommended_action = "Prepare a review package and wait for approval."
    elif score >= 2:
        risk = "medium"
        approval_needed = False
        recommended_action = "Continue observation and keep changes under review."
    else:
        risk = "low"
        approval_needed = False
        recommended_action = "Log the event and continue monitoring."

    architecture_impact = _architecture_impact(event, reasons)

    return RadarResult(
        identifier=event.identifier,
        repository=event.repository,
        event_type=event.event_type,
        change_summary=event.summary,
        risk=risk,
        architecture_impact=architecture_impact,
        recommended_action=recommended_action,
        approval_needed=approval_needed,
    )


def _architecture_impact(event: RepoEvent, reasons: list[str]) -> str:
    if not reasons:
        return "No material architecture impact detected."
    if event.security_sensitive:
        return "Potential impact to trust boundaries, authentication paths, or safety controls."
    if event.public_api_touched:
        return "Downstream consumers may need updates because the public surface changed."
    if event.ci_or_release_touched:
        return "Release and delivery architecture may be affected."
    if event.schema_touched:
        return "Persistent data flow may change, including migrations and backward compatibility."
    return "This change likely affects internal module boundaries or implementation details."
