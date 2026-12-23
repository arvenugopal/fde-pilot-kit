mock_provider "aws" {
  mock_data "aws_iam_policy_document" {
    defaults = {
      json = "{\"Version\":\"2012-10-17\",\"Statement\":[]}"
    }
  }
}

variables {
  name      = "hr-policy-assistant"
  image_tag = "abc1234"
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = aws_ecr_repository.this.image_tag_mutability == "IMMUTABLE"
    error_message = "image tags must be immutable"
  }
  assert {
    condition     = aws_ecr_repository.this.image_scanning_configuration[0].scan_on_push
    error_message = "images must be scanned on push"
  }
  assert {
    condition     = aws_apprunner_service.this.health_check_configuration[0].path == "/healthz"
    error_message = "health check must use /healthz"
  }
  assert {
    condition     = aws_apprunner_service.this.source_configuration[0].image_repository[0].image_configuration[0].runtime_environment_variables["FDE_AUDIT_LOG"] == "stdout"
    error_message = "audit log must go to the platform log service"
  }
  assert {
    condition     = length(aws_iam_role_policy.read_secret) == 0
    error_message = "no secret access unless a secret is configured"
  }
}

run "with_secret" {
  command = plan
  variables {
    model_api_key_secret_arn = "arn:aws:secretsmanager:ap-southeast-1:111122223333:secret:model-key-AbCdEf"
  }
  assert {
    condition     = length(aws_iam_role_policy.read_secret) == 1
    error_message = "instance role must be allowed to read the configured secret"
  }
}
