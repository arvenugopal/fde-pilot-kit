---
title: "Course module 09-deploy"
source: fde-pilot-kit course/09-deploy/README.md
---

# 09. Deploy

## Reading

A pilot that only runs on my laptop is a demo. The customer needs it in their account, under their controls, with a
deployment their own engineers can repeat. I bring the infrastructure as code from day one and I never apply it
myself in a customer's production account: their engineer runs `terraform plan`, a person on their side reads it,
and they apply it.

What I check in every deployment, whichever cloud:

- **Images are immutable and scanned.** Tag with the git commit, never `latest`. The registry refuses to overwrite a
  tag and scans on push.
- **No public callers by default.** Cloud Run takes IAM-authenticated callers only and rejects `allUsers`. Container
  Apps start with internal ingress. App Runner sits behind WAF and the customer's identity layer. The service itself
  has no login screen; the platform does that job.
- **Secrets live in the secret store.** The model API key is a Secret Manager, Secrets Manager or Key Vault
  reference, read by a dedicated identity. Never a plain environment variable in a tfvars file that ends up in git.
- **Logs go to the platform.** The container writes its audit log to stdout, and the cloud keeps it with the
  retention the security team set.
- **Data residency is a variable you can point to.** For a Singapore bank the region is `asia-southeast1` or
  `ap-southeast-1`, and it is written in the variables file the reviewer reads.
- **Scale limits are explicit.** Max instances caps the bill and the blast radius; min instances decides cold
  starts and the floor of the monthly cost.

Plan-time tests make those checks repeatable. `terraform test` with mocked providers runs in seconds in CI, needs no
cloud account, and fails the pull request when someone removes the IAM restriction or opens ingress. Each module in
`deploy/terraform` ships with them; you'll write your own.

## Exercise

You are deploying the HR assistant to Google Cloud for a Singapore customer that uses a hosted model.

1. Write `exercise/terraform.tfvars` for `deploy/terraform/gcp`: Singapore region, an image tag that is a git
   commit hash, one Google group as the only invoker, at most 5 instances, and the model key as a Secret Manager
   reference (no key values anywhere in the file).
2. Write `exercise/limits.tftest.hcl`, a plan-only test with a mocked `google` provider that asserts the service's
   `max_instance_count` is 5 or less and that the container sets `FDE_AUDIT_LOG` to `stdout`.

The check reads your variables file, and if `terraform` is installed it runs your test against the GCP module.

## Challenge

Add a second `run` block to your test that tries `allUsers` as an invoker and expects the module's validation to
refuse it (`expect_failures`).
