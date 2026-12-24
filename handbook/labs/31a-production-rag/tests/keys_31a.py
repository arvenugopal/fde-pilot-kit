"""API keys used by the tests (test values, not secrets)."""

STAFF_KEY = "test-key-staff-000001"
HR_KEY = "test-key-hr-00000002"
ADMIN_KEY = "test-key-admin-000003"
KEYS = {
    STAFF_KEY: {"user": "amir", "groups": ["staff"]},
    HR_KEY: {"user": "mei", "groups": ["hr"]},
    ADMIN_KEY: {"user": "ops-bot", "groups": ["admins", "it"]},
}
