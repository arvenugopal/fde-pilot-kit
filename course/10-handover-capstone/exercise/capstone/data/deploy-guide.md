---
title: "Deploy guide"
source: fde-pilot-kit deploy/README.md
---

# Deploy

| Path | What it is |
|---|---|
| `docker/Dockerfile.pilot` | Image for one pilot folder (copied into every pilot by `fde new`) |
| `docker/docker-compose.yml` | Local stack: the demo pilot plus Ollama |
| `terraform/aws` | AWS App Runner, private ECR with immutable tags and scan on push, Secrets Manager for the model key |
| `terraform/gcp` | Cloud Run behind IAM (no public invokers), Artifact Registry with immutable tags, Secret Manager |
| `terraform/azure` | Container Apps with a user-assigned identity, AcrPull from your registry, Key Vault secret, internal ingress by default |

Each module has `terraform test` cases with mocked providers that check the secure defaults. CI runs
`fmt`, `validate` and `test` on all three. Nothing here is applied by CI: `terraform apply` is a person's
decision after reading the plan.

The service writes its audit log to stdout in the cloud (`FDE_AUDIT_LOG=stdout`), so CloudWatch, Cloud Logging
or Log Analytics keep it. Set the retention to what the customer's security team asks for.

The service has no user login of its own. Put it behind the customer's identity layer: an App Runner WAF and
private access on AWS, IAM-authenticated callers on Cloud Run, Entra ID authentication or an internal
environment on Azure.
