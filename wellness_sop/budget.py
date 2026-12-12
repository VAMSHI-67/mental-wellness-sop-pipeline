"""Conservative byte-bound context estimator; never silently truncate evidence."""
from .domain import canonical
from .schema import ValidationError

SYSTEM_RESERVE = 2048


def budget_payload(payload, settings):
    # UTF-8 bytes plus protocol reserve is conservative for common byte-BPE models.
    # Provider tokenizers vary; this is explicitly an estimate, not a guarantee.
    prompt_estimate=len(canonical(payload).encode('utf-8'))+SYSTEM_RESERVE
    available=settings.context_tokens-settings.context_cushion-prompt_estimate
    output=min(settings.output_tokens,available)
    if output < settings.min_output_tokens:
        raise ValidationError('Context budget exhausted: reduce top_k/source size or configure a verified larger model window')
    return {'estimator':'utf8_bytes_plus_2048_protocol_reserve','prompt_estimate':prompt_estimate,
            'context_limit':settings.context_tokens,'cushion':settings.context_cushion,
            'max_completion_tokens':output,'minimum_output_tokens':settings.min_output_tokens}
