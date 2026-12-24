# [region endpoint]
resource "aws_vpc_endpoint" "bedrock_runtime" {
  vpc_id              = var.vpc_id
  service_name        = "com.amazonaws.${var.region}.bedrock-runtime"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = var.private_subnet_ids
  security_group_ids  = [aws_security_group.model_endpoint.id]
  private_dns_enabled = true # the normal host name now gets private IPs
}

resource "aws_security_group" "model_endpoint" {
  name_prefix = "model-endpoint-"
  vpc_id      = var.vpc_id

  ingress {
    description     = "HTTPS from the nodes that run the assistant"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [var.node_security_group_id]
  }
}
# [end endpoint]
