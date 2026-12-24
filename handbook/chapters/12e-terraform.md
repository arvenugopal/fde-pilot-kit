# Terraform from zero

After this chapter you can write a small Terraform project with variables, outputs and a module. You can explain state, and why it must be locked and kept secret. You can read a plan before anyone applies it, and you can test your code without a cloud account.

::: {.added title="Start here"}
**In plain words:** Terraform turns a text file into cloud resources. You write what you want, Terraform shows a plan, and a person approves it. Then the same file builds the same setup in every environment.

**Time:** about 40 minutes reading, 40 minutes lab.

**You need:** Python 3.10+ with pytest. Terraform 1.7 or later is optional, for the HCL part of the lab.

**Lab:** `handbook/labs/12e-terraform/`
:::

## The idea

**Infrastructure as code (IaC)** means you describe servers, networks and permissions in text files. A tool reads the files and creates the resources for you. You keep the files in Git, like any other code.

Why not click in the cloud console? Clicks leave no record. Nobody can review them, and nobody can repeat them exactly. After six months, nobody knows why a firewall rule exists.

With IaC, every change is a pull request. A colleague reads it before it goes live. The history shows who changed what and why. And you can build a second copy of the setup in one command, for a test or for a new country.

**Terraform** is the most common IaC tool across clouds. You write files in **HCL** (HashiCorp Configuration Language), a simple format of blocks and values. Terraform has plugins for AWS, Google Cloud, Azure, Oracle Cloud and hundreds of other services.

For a forward deployed engineer, this matters in three ways:

| Situation | What IaC gives you |
|---|---|
| The customer's security team must approve every change | A plan file they can read before anything happens |
| The pilot must move from dev to production | The same code with other values, not a new set of clicks |
| You leave after twelve weeks | The customer keeps working code, not a list of console steps |

::: say
"I don't click in the customer's console. I write the setup in Terraform, open a pull request, and attach the plan. Their team approves it like any other code change. When I leave, they have the code and the history."
:::

## The building blocks

A Terraform project is a folder of `.tf` files. Terraform reads all of them together, so the file names are only for people. By convention you split them like this:

| File | What goes in it |
|---|---|
| `versions.tf` | The Terraform version and the providers you need |
| `variables.tf` | Inputs that change per environment |
| `main.tf` | The resources, data sources and module calls |
| `outputs.tf` | Values you want to print or pass on |

Here are the words you need.

**Provider.** A plugin that talks to one service. `hashicorp/aws` talks to AWS. `oracle/oci` talks to Oracle Cloud. You pin a version range, so an update cannot surprise you.

**Resource.** One thing that Terraform creates and manages, like a bucket or a role. It has a type and a local name: `aws_s3_bucket.docs`.

**Data source.** Something Terraform only reads, like an existing network or the current account id. It starts with `data.`.

**Variable.** An input. It has a type, an optional default and optional **validation** rules. Validation stops a bad value before Terraform does any work.

**Output.** A value Terraform prints after a run, or passes to another module.

**Local.** A named value computed inside the code, like `prefix = "app-dev"`. It saves you from repeating the same expression.

**Module.** A folder of Terraform code that you call from another folder. It works like a function: inputs go in as variables, results come out as outputs.

A variable with validation looks like this:

```hcl
variable "environment" {
  description = "Which environment this copy is for."
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}
```

Somebody types `production` instead of `prod`. Terraform stops at once with the error message. Without the check, you would get resources named `app-production-api` next to `app-prod-api`, and nobody would notice for weeks.

### A module for names and tags

The lab's module has no resources at all. It only builds names and tags. That sounds small, but it solves a real problem. In many customer accounts, every team names things differently. Cost reports then cannot say which team spent the money.

```{.hcl include="labs/12e-terraform/terraform/modules/naming/main.tf"}
```

The `merge()` function joins maps, and later maps win. So the standard tags come last. A team can add a `data_class` tag, but it cannot overwrite `owner`. The test file checks exactly this.

::: mistake
Tags with free text. One team writes `Environment=Prod`, another writes `env=production`. A cost report cannot group them. Fix the keys and the allowed values in one module, and validate them.
:::

## State: Terraform's memory

Terraform must remember which real resource belongs to which block in your code. It keeps this in a **state** file, `terraform.tfstate`. The state maps `aws_s3_bucket.docs` to the bucket that really exists, with all its attributes.

Without state, Terraform would not know that a bucket already exists. It would try to create it again, or forget to delete it.

### Why state holds secrets

The state stores every attribute of every resource. That includes values you would never put in Git. HashiCorp's documentation is direct about it: if you add secret values to your configuration, Terraform stores them in its state and plan files [S5]. A database password created by Terraform is in the state as plain text.

Marking a variable as `sensitive` only hides it in the screen output. It does not remove it from the state [S5]. So treat the state file like a password file:

- Never commit `terraform.tfstate` to Git. Add it to `.gitignore`.
- Store it remotely, encrypted, in a bucket only the pipeline can read.
- Turn on access logs for that bucket.
- Better still, let the cloud create the secret, so Terraform never sees its value. Many services can generate and keep a password in their own secret store.

### Remote state and locking

A local state file works for one person on one laptop. A team needs a **remote backend**: a shared place for the state. It also needs **locking**, so two people cannot apply at the same moment and damage the state.

All four clouds have a backend that Terraform supports directly:

| Cloud | Backend | Where the state lives | Locking |
|---|---|---|---|
| AWS | `s3` | S3 bucket | A lock file next to the state, with `use_lockfile = true` [S1] |
| Google Cloud | `gcs` | Cloud Storage bucket | Built in [S2] |
| Azure | `azurerm` | Blob in a storage account | Built in, with blob storage features [S3] |
| Oracle Cloud | `oci` | Object Storage bucket | Built in, with a lock object in the same bucket [S4] |

On AWS, many older guides use a DynamoDB table for locking. The S3 backend documentation now says DynamoDB locking is deprecated and will be removed in a future minor version [S1]. New projects should use the lock file. Terraform then writes a lock object called `<key>.tflock` beside the state [S1].

Here is what each backend block looks like. The names are examples.

```hcl
terraform {
  backend "s3" {
    bucket       = "acme-tfstate-prod"
    key          = "policy-assistant/terraform.tfstate"
    region       = "ap-southeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

```hcl
terraform {
  backend "gcs" {
    bucket = "acme-tfstate-prod"
    prefix = "policy-assistant"
  }
}
```

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "acmetfstateprod"
    container_name       = "tfstate"
    key                  = "policy-assistant.tfstate"
    use_oidc             = true
  }
}
```

```hcl
terraform {
  backend "oci" {
    bucket    = "acme-tfstate-prod"
    namespace = "acmetenancy"
    key       = "policy-assistant/terraform.tfstate"
    region    = "ap-singapore-1"
  }
}
```

The GCS backend can also encrypt state with your own Cloud KMS key, set with `kms_encryption_key` [S2]. Be careful with your own keys. The documentation warns that state encrypted with a lost key cannot be recovered [S2].

Notice what is missing in all four blocks: passwords and access keys. Do not put credentials in a backend block. The S3 page explains that values given there end up in the `.terraform` folder and in plan files [S1]. Use the identity of the pipeline instead (see the GitOps and CI/CD chapter).

::: {.warn title="The bucket for the state comes first"}
The state bucket cannot be created by the code that stores its state in it. Create it once, by hand or with a tiny separate Terraform project that keeps local state. Turn on versioning, so you can go back to an older state after a mistake.
:::

## Plan, apply and reading a plan

Terraform works in two steps.

**`terraform plan`** compares three things: your code, the state, and the real cloud. Then it prints what it would change. It changes nothing.

**`terraform apply`** makes the changes. If you saved a plan with `-out`, apply does exactly that plan and nothing else.

```text
[write code] -> [plan -out tfplan] -> [review] -> [apply tfplan]
```

In a team, the plan is the contract. The pipeline saves it, a person reads it, and only that file is applied. If the code changes after the review, you plan again.

### The four actions to watch

Terraform can also print a plan as JSON, with `terraform show -json tfplan`. Each changed resource has a list of actions [S9]:

| Actions | Meaning | Risk |
|---|---|---|
| `["create"]` | A new resource | Low. It may cost money |
| `["update"]` | Changed in place | Medium. Read which attribute |
| `["delete"]` | Destroyed | High. Data may be lost |
| `["delete","create"]` | Replaced: destroyed first, then created | High. Data loss and downtime |
| `["create","delete"]` | Replaced: new one first, then the old one goes | Medium. Short overlap |
| `["read"]`, `["no-op"]` | A data source is read, or nothing changes | None |

A **replace** is the dangerous one. It looks like an update in a long plan, but the database is deleted and built again. It happens when you change an attribute that the cloud cannot change in place. Some engines and some storage settings are examples.

Reading a plan of 300 lines by eye is slow and people miss things. So the lab reads the JSON with Python and lists every delete and replace. The first function turns the actions list into one word:

```{.python include="labs/12e-terraform/solution.py" region="action"}
```

Then the risky ones become a short list for the reviewer:

```{.python include="labs/12e-terraform/solution.py" region="risky"}
```

The JSON keeps a `delete` in every list that destroys something. The format page says this is on purpose: a tool can find every deletion by scanning for `"delete"` [S9].

::: example
A plan for a customer's RAG platform shows "1 to change" in the summary (invented). The JSON shows that the change is a replace of the vector database, because someone changed its storage type. The plan review catches it. The team adds a migration step instead.
:::

## Environments: workspaces or folders

Most customers want at least dev and prod. There are two common ways to keep them apart.

**CLI workspaces.** One folder, several states. You switch with `terraform workspace select prod`. It is quick, but all workspaces share one backend and one set of credentials. HashiCorp says workspaces are not a suitable isolation mechanism when environments need different credentials or access controls [S8].

**One folder per environment.** Each environment has its own small root folder, its own backend key and often its own cloud account. Each folder calls the same modules with other values.

```text
infra/
  modules/
    naming/            shared code, no state
    app/
  envs/
    dev/main.tf        backend key: dev,  account: dev
    prod/main.tf       backend key: prod, account: prod
```

For customer work, use folders, and keep prod in its own account or project. A mistake in dev then cannot touch prod, because the dev pipeline has no rights there.

A lighter version, used in the lab, keeps one root folder and one `.tfvars` file per environment:

```bash
terraform plan -var-file=environments/prod.tfvars -out tfplan
```

This is fine for a pilot. Move to separate folders and backends before production.

::: mistake
"We use workspaces, so prod is safe." Every workspace uses the same backend and the same credentials. One wrong `workspace select` and the dev change goes to prod.
:::

## Testing and policy as code

### `terraform test` without a cloud account

Terraform has a built-in test command. Test files end in `.tftest.hcl` [S7]. Each `run` block runs a plan or an apply and then checks `assert` conditions. By default a run block uses `command = apply` [S7], so set `command = plan` when you want nothing created.

Since Terraform 1.7 you can also **mock** a provider [S6]. A mock provider answers like the real one, but calls no cloud. It invents values only for computed attributes, such as ids: strings become random 8-character text, numbers become 0 [S6]. With mocks and `command = plan`, your tests run on a laptop with no account and no cost.

You can also test that bad input fails. A run block with `expect_failures` passes only if the named check fails. The documentation recommends using `expect_failures` together with `command = plan` [S7].

```hcl
run "rejects_an_unknown_environment" {
  command = plan

  variables {
    environment = "production"
  }

  expect_failures = [
    var.environment,
  ]
}
```

### Linters and policy checks

Tests check what *you* expect. **Policy as code** checks rules that the security team sets for everyone. Three free tools are common:

| Tool | What it checks | Example rule |
|---|---|---|
| tflint | Likely errors and style, with plugins per cloud [S12] | An instance type that does not exist |
| Checkov | Security misconfigurations in Terraform, plans, Kubernetes and more [S10] | A bucket without encryption |
| Conftest | Your own rules in Rego, the language of Open Policy Agent [S13] | "Every resource must have an owner tag" |

TFLint needs its plugins installed once with `tflint --init` [S12]. Checkov scans a folder with `-d` and limits the scan with `--framework`. Its framework list includes `terraform`, `terraform_plan`, `kubernetes`, `dockerfile` and `github_actions` [S11]. Conftest reads policies from a folder called `policy` by default [S13].

A good pipeline runs them in this order, cheapest first:

```text
[fmt -check] -> [validate] -> [tflint] -> [test] -> [plan] -> [checkov]
   -> [risky-change report] -> [human approval] -> [apply]
```

## Lab: Build and test a naming module with no cloud account

You build nothing in a cloud. The Python part runs everywhere. The Terraform part needs only the Terraform binary.

**1. Look at the files.**

```bash
ls handbook/labs/12e-terraform handbook/labs/12e-terraform/terraform
```

```text
handbook/labs/12e-terraform:
expected_output.txt
sample_plan.json
solution.py
starter.py
terraform
test_12e_terraform.py

handbook/labs/12e-terraform/terraform:
environments
main.tf
modules
outputs.tf
tests
variables.tf
versions.tf
```

The `terraform/` folder uses only two providers, `hashicorp/random` and `hashicorp/local`. Neither needs an account.

**2. Run the tests on your starter. They fail on purpose.**

```bash
python3 -m pytest handbook/labs/12e-terraform 2>&1 | tail -1
```

```text
11 failed, 4 passed in 0.06s
```

Each failure ends with a hint, such as `NotImplementedError: action_of: map the actions list to one word`. The four tests that pass check the Terraform files. They do not need your code.

**3. Write the three functions in `starter.py`.** Start with `action_of`, then `parse_plan_json`, then `risky_changes`. The comments in each function say what to do. Run the tests after each one.

**4. Check your work against the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/12e-terraform 2>&1 | tail -1
```

```text
15 passed in 0.02s
```

**5. Read the sample plan.** The file is a small invented plan in the format of `terraform show -json`.

```bash
python3 handbook/labs/12e-terraform/solution.py
```

```text
Plan: 1 to add, 1 to change, 1 to destroy, 2 to replace.
      (1 data read, 1 unchanged)
Risky changes: 3
  REPLACE  aws_db_instance.vectors (replace_because_cannot_update)
  DELETE   aws_iam_role_policy.old_admin
  REPLACE  module.app.aws_apprunner_service.this
```

Terraform's own summary counts a replace as one add and one destroy. Our script counts replaces on their own line, so they stand out. When you pass a file path, the script exits with code 1 if it finds a risky change. A pipeline can use that to ask for a second reviewer.

**6. Optional, needs Terraform 1.7+: check and test the HCL.**

```bash
cd handbook/labs/12e-terraform/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
terraform test
```

Expected shape of the output (not run while writing this book, because Terraform was not installed):

```text
Terraform has been successfully initialized!
Success! The configuration is valid.
tests/plan.tftest.hcl... in progress
  run "names_follow_the_pattern"... pass
  run "standard_tags_are_set"... pass
  run "prod_is_high_criticality"... pass
  run "rejects_an_unknown_environment"... pass
  run "rejects_a_bad_app_name"... pass
tests/plan.tftest.hcl... tearing down
tests/plan.tftest.hcl... pass

Success! 5 passed, 0 failed.
```

`fmt -check` prints nothing when the files are formatted. The two `rejects_` runs pass because the bad value fails, as `expect_failures` asks.

**7. Optional: a real plan of your own.** These providers create only a random id and a local file, so this is safe.

```bash
terraform plan -var-file=environments/dev.tfvars -out tfplan
terraform show -json tfplan > plan.json
cd ../../../..
python3 handbook/labs/12e-terraform/solution.py \
  handbook/labs/12e-terraform/terraform/plan.json
```

Expected shape: `Plan: 2 to add, 0 to change, 0 to destroy, 0 to replace.` and `Risky changes: 0`. Delete `tfplan` and `plan.json` afterwards. They are build output, not code.

**8. Break it on purpose.** In `environments/dev.tfvars`, set `environment = "Dev"` and run the plan again. Validation stops it with `environment must be dev, staging or prod.`

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `Error acquiring the state lock` | Another run holds the lock, or a run crashed | Wait. If you are sure no run is active, use `terraform force-unlock` with the lock id |
| A plan wants to create resources that exist | Wrong backend key, wrong workspace, or local state | Check the backend block and `terraform workspace show` |
| A password shows up in `terraform.tfstate` | Secrets in variables end up in state | Let the cloud generate the secret. Keep state remote, encrypted, with tight access |
| `Unsupported argument` after an upgrade | The provider version changed | Pin providers with `~>` and commit `.terraform.lock.hcl` |
| A small change replaces a database | The attribute cannot change in place | Read every `delete` and `replace` in the plan. Use the lab script in the pipeline |
| `terraform test` tries to create real resources | A run block without `command = plan` | Add `command = plan`, or mock the provider |
| CI fails on `fmt -check` | Spaces or alignment differ | Run `terraform fmt -recursive` before you commit |

## In the interview

::: say
"State is Terraform's memory, and it often contains secrets. So I keep it in a remote backend with locking and encryption, and only the pipeline can read it. On AWS that is S3 with the native lock file now, because DynamoDB locking is deprecated."
:::

::: say
"I never apply what nobody has read. The pipeline saves the plan, a script lists every delete and replace, and a person approves that exact plan file."
:::

::: say
"For environments I use separate folders and separate accounts, not workspaces. Workspaces share one backend and one set of credentials, so they don't isolate prod."
:::

::: {.practice title="A plan surprise"}
The customer's engineer says: "I only changed one tag, and the plan wants to replace our Postgres database." What do you do?
:::

::: answer
I stop the apply first. Then I read the JSON plan for that resource and look at `action_reason` and the changed attributes. A tag alone should never force a replace, so another attribute changed too. Maybe a provider upgrade changed a default, or someone edited the database in the console. I fix the code so the plan shows only an update. While we look for the cause, I can add `lifecycle { prevent_destroy = true }` to the database. If a replace is really needed, I plan a backup and a migration window with the customer.
:::

## Check yourself

1. What is the difference between a resource and a data source?

::: answer
Terraform creates and manages a resource. It only reads a data source, for example an existing network.
:::

2. Why must the state file never go into Git?

::: answer
It holds every attribute of every resource, often including passwords and keys, in plain text.
:::

3. What does `["delete","create"]` mean in a JSON plan?

::: answer
A replace: the old resource is destroyed first, then a new one is created. Data and uptime are at risk.
:::

4. Why are CLI workspaces a weak way to separate prod from dev?

::: answer
All workspaces of a folder share one backend and the same credentials, so they give no real isolation.
:::

5. How can `terraform test` run without a cloud account?

::: answer
Use `mock_provider` blocks and `command = plan` in each run block. The mock invents computed values and calls no API.
:::

## Sources

S1. Backend type: s3, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/backend/s3 (read 24 Dec 2026)
S2. Backend type: gcs, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/backend/gcs (read 24 Dec 2026)
S3. Backend type: azurerm, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/backend/azurerm (read 24 Dec 2026)
S4. Backend type: oci, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/backend/oci (read 24 Dec 2026)
S5. Sensitive data in state, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/state/sensitive-data (read 24 Dec 2026)
S6. Tests: mocks, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/tests/mocking (read 24 Dec 2026)
S7. Tests, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/language/tests (read 24 Dec 2026)
S8. Workspaces, Terraform CLI documentation, HashiCorp. https://developer.hashicorp.com/terraform/cli/workspaces (read 24 Dec 2026)
S9. JSON output format, Terraform documentation, HashiCorp. https://developer.hashicorp.com/terraform/internals/json-format (read 24 Dec 2026)
S10. Checkov home page, Checkov project. https://www.checkov.io/ (read 24 Dec 2026)
S11. CLI command reference, Checkov documentation. https://www.checkov.io/2.Basics/CLI%20Command%20Reference.html (read 24 Dec 2026)
S12. TFLint, terraform-linters on GitHub. https://github.com/terraform-linters/tflint (read 24 Dec 2026)
S13. Conftest documentation. https://www.conftest.dev/ (read 24 Dec 2026)
