# HR policy assistant, Singapore customer, hosted model. Reviewed by the customer's platform team before apply.
project_id              = "example-hr-pilot-sg"
name                    = "hr-policy-assistant"
region                  = "asia-southeast1"
image_tag               = "03e42d4"
min_instances           = 0
max_instances           = 3
invoker_members         = ["group:hr-assistant-users@example.com"]
model_api_key_secret_id = "projects/example-hr-pilot-sg/secrets/model-api-key"
model_api_key_env       = "OPENAI_API_KEY"
