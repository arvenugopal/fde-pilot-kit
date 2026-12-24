"""API keys used by the tests (test values, not secrets)."""

AMIR = "test-key-amir-employee1"
SAM = "test-key-sam-helpdesk01"
LEAD = "test-key-lin-lead-00001"
GUEST = "test-key-guest-0000001"
KEYS = {AMIR: {"user": "amir", "role": "employee"},
        SAM: {"user": "sam", "role": "helpdesk"},
        LEAD: {"user": "lin", "role": "lead"},
        GUEST: {"user": "visitor", "role": "guest"}}
