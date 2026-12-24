# Runs with `terraform test`. No AWS account and no credentials needed:
# the mock provider invents IDs and ARNs during the plan.
mock_provider "aws" {
  override_during = plan

  # Fixed values for the IDs and ARNs that the asserts compare. Without them
  # the mock invents values that are unknown at plan time.
  mock_resource "aws_vpc_endpoint" {
    defaults = {
      id = "vpce-0123456789abcdef0"
    }
  }
  mock_resource "aws_iam_role" {
    defaults = {
      arn = "arn:aws:iam::111122223333:role/sgbank-assist-app"
    }
  }
  mock_resource "aws_kms_key" {
    defaults = {
      arn = "arn:aws:kms:ap-southeast-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab"
    }
  }
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "111122223333"
    }
  }
}

variables {
  name = "sgbank-assist"
}

run "secure_defaults" {
  command = plan

  assert {
    condition     = aws_vpc_endpoint.bedrock_runtime.service_name == "com.amazonaws.ap-southeast-1.bedrock-runtime"
    error_message = "the endpoint must be for bedrock-runtime in Singapore"
  }
  assert {
    condition     = aws_vpc_endpoint.bedrock_runtime.vpc_endpoint_type == "Interface"
    error_message = "bedrock-runtime needs an interface endpoint"
  }
  assert {
    condition     = aws_vpc_endpoint.bedrock_runtime.private_dns_enabled
    error_message = "private DNS must be on, or the SDK calls the public name"
  }
  assert {
    condition = (
      aws_vpc_security_group_ingress_rule.https_from_vpc.from_port == 443 &&
      aws_vpc_security_group_ingress_rule.https_from_vpc.to_port == 443 &&
      aws_vpc_security_group_ingress_rule.https_from_vpc.ip_protocol == "tcp" &&
      aws_vpc_security_group_ingress_rule.https_from_vpc.cidr_ipv4 == "10.20.0.0/16"
    )
    error_message = "the endpoint may accept only HTTPS from the VPC range"
  }
  assert {
    condition     = alltrue([for s in aws_subnet.private : !s.map_public_ip_on_launch])
    error_message = "subnets must be private"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.invoke_one_model.policy).Statement[0].Action == "bedrock:InvokeModel"
    error_message = "the app may only invoke models"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.invoke_one_model.policy).Statement[0].Resource == "arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-sonnet-5"
    error_message = "the app may only invoke one model ARN"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.invoke_one_model.policy).Statement[0].Condition.StringEquals["aws:SourceVpce"] == aws_vpc_endpoint.bedrock_runtime.id
    error_message = "calls must come through our VPC endpoint"
  }
  assert {
    condition     = jsondecode(aws_vpc_endpoint.bedrock_runtime.policy).Statement[0].Principal.AWS == aws_iam_role.app.arn
    error_message = "the endpoint policy must name only the app role"
  }
  assert {
    condition     = aws_kms_key.this.enable_key_rotation
    error_message = "KMS key rotation must be on"
  }
  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.docs.block_public_acls,
      aws_s3_bucket_public_access_block.docs.block_public_policy,
      aws_s3_bucket_public_access_block.docs.ignore_public_acls,
      aws_s3_bucket_public_access_block.docs.restrict_public_buckets,
    ])
    error_message = "all four public access blocks must be on"
  }
  assert {
    condition = alltrue([
      for r in aws_s3_bucket_server_side_encryption_configuration.docs.rule :
      r.apply_server_side_encryption_by_default[0].sse_algorithm == "aws:kms" &&
      r.apply_server_side_encryption_by_default[0].kms_master_key_id == aws_kms_key.this.arn
    ])
    error_message = "documents must be encrypted with our KMS key"
  }
  assert {
    condition     = aws_cloudwatch_log_group.invocations.retention_in_days == 365
    error_message = "invocation logs must be kept for 365 days by default"
  }
  assert {
    condition     = aws_cloudwatch_log_group.invocations.kms_key_id == aws_kms_key.this.arn
    error_message = "invocation logs must be encrypted with our KMS key"
  }
  assert {
    condition     = aws_bedrock_model_invocation_logging_configuration.this.logging_config.text_data_delivery_enabled
    error_message = "text invocation logging must be on"
  }
  assert {
    condition     = aws_bedrock_model_invocation_logging_configuration.this.logging_config.cloudwatch_config.log_group_name == "/aws/bedrock/sgbank-assist/invocations"
    error_message = "invocation logs must go to our log group"
  }
}

run "rejects_short_retention" {
  command = plan
  variables {
    log_retention_days = 30
  }
  expect_failures = [var.log_retention_days]
}

run "rejects_inference_profile_id" {
  command = plan
  variables {
    model_id = "global.anthropic.claude-sonnet-5"
  }
  expect_failures = [var.model_id]
}

run "rejects_zones_from_another_region" {
  command = plan
  variables {
    region = "ap-southeast-5"
  }
  expect_failures = [var.azs]
}
