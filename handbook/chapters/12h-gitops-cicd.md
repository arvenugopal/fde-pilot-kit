# GitOps and native CI/CD on four clouds

After this chapter you can design a delivery pipeline for an AI service. It has an eval gate, an image scan and a signature before anything is deployed. You can read and write the pipeline file of GitHub Actions and of each cloud's own service. You can explain GitOps with Argo CD, and connect a pipeline to a cloud without any stored key.

::: {.added title="Start here"}
**In plain words:** A pipeline is a robot that runs the same checks on every change, then ships the change. For AI apps one check is special: an evaluation that stops a worse model or prompt before users see it. GitOps means the robot never pushes into the cluster. It writes the wanted version into Git, and the cluster pulls it.

**Time:** about 50 minutes reading, 40 minutes lab.

**You need:** Python 3.10+ with pytest and pyyaml. No cloud account and no CI account.

**Lab:** `handbook/labs/12h-gitops-cicd/`
:::

## The idea

**CI** means continuous integration. Every change to the code is built and tested at once, many times a day. The goal is to find a mistake within minutes, while the author still remembers the change.

**CD** has two meanings. **Continuous delivery** means every change that passes CI is ready to ship, and a person presses the button. **Continuous deployment** means it ships by itself. Most enterprise customers want delivery with a human approval for production, at least at the start.

Why does an AI pilot need this more than a normal web app? Because an AI app can get worse without any code bug. A new prompt, a new model version or a changed retrieval setting can drop answer quality from 92% to 70%. Unit tests do not see this. So the pipeline needs an **eval gate**. This step runs a set of known questions and stops the release when the score falls below a line (see the evaluation chapter).

For a forward deployed engineer, a pipeline also builds trust. The customer's security team asks: "How do we know what runs in production?" A good pipeline answers with facts. The image was scanned, it was signed by our pipeline, and it passed the evals at 95%. And it was approved by a named person.

::: say
"My pipeline has the normal steps, lint, tests, build, scan and deploy. For AI it also has an eval gate before the build. If the golden set drops below the agreed score, nothing ships, even if every unit test is green."
:::

## The stages of an AI pipeline

Here is the full chain. The lab's checker knows each stage by name.

```text
[lint] -> [test] -> [eval] -> [build] -> [scan] -> [push] -> [sign]
   -> [deploy] -> [smoke] -> (on failure) [rollback]
```

| Stage | What it does | Why here |
|---|---|---|
| lint | Checks style and simple errors, for example with ruff | Cheapest, so first |
| test | Unit tests with pytest | Still cheap, no image needed |
| eval | Runs the golden questions and compares the score with a minimum | Before the build, so a bad model never becomes an image |
| build | Builds the container image | Needs tested code |
| scan | Looks for known vulnerabilities, for example with Trivy [S19] | **Before the push**, so a bad image never reaches the registry |
| push | Uploads the image to the registry | Only scanned images |
| sign | Signs the image digest | After the push, because the digest is known then |
| deploy | Rolls the new version out | Only signed, evaluated images |
| smoke | Calls `/healthz` or one real question on the new version | Proves it really runs |
| rollback | Goes back to the last good version | When deploy or smoke fails |

### The eval gate

The lab's gate is small on purpose. It asks every golden question and checks that the answer cites the right policy. The questions and policies are invented:

```{.python include="labs/12h-gitops-cicd/eval_gate.py" region="gate"}
```

The script exits with code 1 when the pass rate is below `--min-pass-rate`. Every CI system stops a job when a command exits with a code other than 0. That is all a gate needs.

In a real project the gate has 50 to 200 questions, and a model or a rule grades the answers. The principle stays the same: a number, a minimum agreed with the customer, and a hard stop.

### Scan, then push, then sign by digest

The containers chapter explained scanning. In a pipeline the order matters. Scan the local image first, and push only if the scan passes. Otherwise a vulnerable image is in the registry, and someone may pull it.

**Signing** proves that an image came from your pipeline and was not changed. **cosign**, from the Sigstore project, is the common tool. Its documentation shows keyless signing as `cosign sign $IMAGE` [S16]. Keyless means cosign uses the pipeline's own OIDC identity instead of a long-lived key. On a cloud, you can also sign with a key held in the cloud's key service. cosign accepts key addresses like `awskms:///alias/ExampleAlias` for AWS KMS, a `gcpkms://projects/...` path for Google Cloud KMS and `azurekms://` for Azure Key Vault [S18].

Sign the **digest**, not the tag, because a tag can move. The cluster, or an admission check in front of it, then verifies the signature. For keyless signatures you check who signed it and which OIDC issuer vouched for them [S17]:

```bash
cosign verify $IMAGE@sha256:... \
  --certificate-identity=name@example.com \
  --certificate-oidc-issuer=https://accounts.example.com
```

::: mistake
"We sign the image" but nobody verifies the signature. A signature that no one checks protects nothing. Add the verify step to the deploy, or an admission policy in the cluster.
:::

## GitHub Actions

Many customers keep their code on GitHub, so start there. A workflow is a YAML file in `.github/workflows/`. Its main parts:

| Key | Meaning |
|---|---|
| `on` | When it runs, for example on a push to `main` |
| `jobs` | Units of work. Each job runs on a fresh machine |
| `needs` | Run this job only after that one passed |
| `steps` | Commands (`run`) or reusable actions (`uses`) |
| `permissions` | What the job's token may do. Give the least |

The lab keeps its example in `pipelines/github-actions.yml`, outside `.github/`, so it does not run in this repository. The first job runs the cheap checks:

```{.yaml include="labs/12h-gitops-cicd/pipelines/github-actions.yml" region="checks"}
```

The second job builds, scans, pushes and signs. Look at `permissions`. The line `id-token: write` lets the job ask GitHub for an OIDC token. That is how it logs in to AWS without a stored key, explained below.

```{.yaml include="labs/12h-gitops-cicd/pipelines/github-actions.yml" region="image"}
```

## Native pipelines on each cloud

Some customers want the pipeline inside their cloud. Reasons are data rules, one bill, or a security team that trusts only cloud services. Each cloud has its own service and its own file format.

| Cloud | CI service | File in the repo | Deploy service |
|---|---|---|---|
| AWS | CodeBuild, run by CodePipeline | `buildspec.yml` | CodePipeline stages, or kubectl from CodeBuild |
| Google Cloud | Cloud Build | `cloudbuild.yaml` | Cloud Deploy |
| Azure | Azure Pipelines | `azure-pipelines.yml` | Deployment jobs with environments |
| Oracle Cloud | OCI DevOps build pipeline | `build_spec.yaml` | OCI DevOps deployment pipeline |

### AWS: CodePipeline and CodeBuild

**CodePipeline** is AWS's continuous delivery service. It models the steps of a release as stages [S7]. A **CodeBuild** project runs the commands of a stage, as listed in `buildspec.yml`.

The buildspec has a fixed shape [S6]. `version` should be `0.2`. Then `env` holds variables, and `phases` holds the commands. The phases are `install`, `pre_build`, `build` and `post_build`, and they run in this order. Here is the image part of the lab's file:

```{.yaml include="labs/12h-gitops-cicd/pipelines/buildspec.yml" region="image"}
```

`>-` is YAML for "fold these lines into one". It keeps long commands readable.

Two points from the AWS documentation. First, AWS strongly discourages secrets in plain environment variables, because the console and the CLI can show them. Use the `parameter-store` or `secrets-manager` mapping instead [S6]. Second, CodePipeline has a **manual approval** action that stops the pipeline until someone approves. If nobody acts within seven days, the action fails and the run stops [S8].

The lab's buildspec deploys with `kubectl` in `post_build`, and rolls back with `kubectl rollout undo` when the rollout fails. That is a **push-style** deploy: the pipeline pushes into the cluster.

### Google Cloud: Cloud Build and Cloud Deploy

**Cloud Build** runs a list of `steps`. Each step is a container image with arguments [S9]. Steps run in order, and `waitFor` can change that [S9]. You can set the service account for the build with `serviceAccount` [S9].

**Substitutions** are variables. Your own ones must start with an underscore, like `_REGION`, so they never clash with built-in ones such as `PROJECT_ID` [S21]. `SHORT_SHA`, the first seven characters of the commit, is filled in for builds started by a trigger [S21]. For a literal `$` in a bash command, write `$$` [S21]. That trips up almost everyone the first time.

```{.yaml include="labs/12h-gitops-cicd/pipelines/cloudbuild.yaml" region="image"}
```

**Cloud Deploy** takes over after the build. It is a managed service that delivers an app to a series of target environments, for example GKE clusters or Cloud Run [S10]. Its words: a **delivery pipeline** sets the order of targets. A **release** holds the rendered manifests, a **rollout** deploys a release to one target, and a **promotion** moves it to the next [S10]. A target can require approval [S10]. A rollback is a new rollout of the last good release [S10]. Cloud Deploy uses Skaffold to render and deploy, so the repository also needs a `skaffold.yaml` [S10].

### Azure: Azure Pipelines

An `azure-pipelines.yml` has `trigger`, `pool`, `variables` and then `stages`. A stage has `jobs`, and a job has `steps` [S11]. A **deployment job** is a special job that runs against an **environment** and records its history there [S11]. Approvals and checks are set on the environment, so a deployment job to `policy-assistant-prod` waits for the approver.

```{.yaml include="labs/12h-gitops-cicd/pipelines/azure-pipelines.yml" region="deploy"}
```

The `runOnce` strategy has an `on: failure` hook. The lab uses it to roll back. To reach Azure, the pipeline uses a **service connection**. Microsoft recommends the workload identity federation type, which needs no secret [S20].

### Oracle Cloud: OCI DevOps

**OCI DevOps** is Oracle's CI/CD service. A **build pipeline** builds, tests and delivers artifacts. A **deployment pipeline** deploys them to OKE, compute instances or Functions [S12].

The build steps live in `build_spec.yaml`. `version` must be `0.1` and `component` must be `build` [S13]. Steps have `type: Command` [S13]. Secrets come from OCI Vault through `vaultVariables`, which take the OCID of a secret, not its value [S13]. Oracle recommends `failImmediatelyOnError: true` [S13].

OCI splits the work differently from the others. The build spec builds and scans. It names the image in `outputArtifacts` with type `DOCKER_IMAGE` [S13]. A separate **Deliver Artifacts** stage pushes it to the registry. Then a deployment pipeline rolls it out. So the lab's OCI file has no push and no deploy step, and the checker accepts that.

```{.yaml include="labs/12h-gitops-cicd/pipelines/oci-build_spec.yaml" region="image"}
```

## GitOps with Argo CD or Flux

In a push-style deploy, the pipeline needs credentials for the cluster. Every pipeline with those credentials is a door into production.

**GitOps** turns this around. A Git repository holds the wanted state of the cluster: which image, how many copies, which settings. A controller *inside* the cluster watches the repository and applies every change. The pipeline only writes a commit. It never touches the cluster.

```text
[CI: build, scan, sign] -> [commit new digest to Git]
                                   |
              [Argo CD in the cluster pulls and applies]
```

What you get:

| Benefit | Why |
|---|---|
| No cluster credentials in CI | The controller pulls, CI only commits |
| Every deploy is a commit | You see who changed what, and you can review it |
| Rollback is `git revert` | The controller applies the old state again |
| Drift is fixed | A manual change in the cluster is set back |

**Argo CD** is a common GitOps controller. You describe each app in an **Application** manifest [S14]:

```{.yaml include="labs/12h-gitops-cicd/argocd/application.yaml"}
```

`source` says where the manifests are: the repo, the branch and the path. Here it is the EKS overlay from the Kubernetes chapter. `destination` says which cluster and namespace. `automated` with `prune` and `selfHeal` deletes removed objects and undoes manual changes. The finalizer makes Argo CD delete the app's resources when you delete the Application. Without it, they stay [S14].

**Flux** is the other common choice. It uses a `GitRepository` source and a `Kustomization` that says what to reconcile [S15]. The idea is the same.

The GitHub Actions example deploys the GitOps way. Its last job pins the overlay to the new digest with the lab's `set_image.py` and commits the change. The script edits one line and keeps the comments, so the Git diff is easy to review.

```{.yaml include="labs/12h-gitops-cicd/pipelines/github-actions.yml" region="deploy"}
```

::: say
"With GitOps the pipeline has no cluster credentials at all. It commits a new image digest, and Argo CD in the cluster pulls it. A rollback is a git revert that the customer can review like any change."
:::

## OIDC instead of long-lived keys

The worst secret in a pipeline is a cloud access key with deploy rights. It lives for months, it is copied into CI settings, and it leaks.

**OpenID Connect (OIDC) federation** replaces it. For each job, the CI system issues a short token that says "I am this repository, this branch". The cloud checks the token against trust rules that you set, and returns credentials valid for that single job [S1]. Nothing long-lived is stored.

For GitHub Actions, the token's issuer is `https://token.actions.githubusercontent.com`. Its `sub` claim looks like `repo:OWNER/REPO:ref:refs/heads/main` [S1]. Your trust rule should match `sub` exactly, so a fork or another branch cannot deploy.

| Cloud | What you create | In the workflow |
|---|---|---|
| AWS | An IAM OIDC provider and a role whose trust policy checks `aud` = `sts.amazonaws.com` and the `sub` [S2] | `aws-actions/configure-aws-credentials` with `role-to-assume` [S2] |
| Google Cloud | A Workload Identity pool and provider | `google-github-actions/auth@v3` with `workload_identity_provider` [S3] |
| Azure | A federated identity credential on an app registration or managed identity [S4] | `azure/login@v2` with `client-id`, `tenant-id`, `subscription-id` [S4] |
| Oracle Cloud | An identity propagation trust in an identity domain, then a token exchange for a UPST [S5] | A step that calls the token exchange endpoint, then the OCI CLI |

Every one of them needs `id-token: write` in the job's permissions [S2] [S3] [S4]. It lets the job request the token. It does not give write access to anything else [S2].

Two notes. GitHub says repositories created after 15 July 2026, or that opt in, use a newer `sub` format with owner and repository ids [S2]. Copy the exact value from the GitHub documentation for your repository. And for OCI, the token exchange page names identity providers such as Okta and Microsoft Entra ID, but not GitHub [S5]. Test it with your issuer before you promise it to a customer.

The native pipelines need no OIDC setup of this kind. Each one runs with an identity of its own cloud. CodeBuild has a service role [S6]. Cloud Build runs as the service account you name [S9]. An Azure service connection uses workload identity federation [S20]. OCI build pipelines read Vault secrets through a policy [S13].

## Lab: Check five pipelines and an Argo CD app

You write a checker that reads all five pipeline formats and checks the order of the stages. It also looks for secrets written in plain text. The five real files must pass. A bad sample must fail every rule.

**1. Look at the files.**

```bash
ls handbook/labs/12h-gitops-cicd handbook/labs/12h-gitops-cicd/pipelines
```

```text
handbook/labs/12h-gitops-cicd:
argocd
eval_gate.py
evals
expected_output.txt
pipelines
samples
set_image.py
solution.py
starter.py
test_12h_gitops_cicd.py

handbook/labs/12h-gitops-cicd/pipelines:
azure-pipelines.yml
buildspec.yml
cloudbuild.yaml
github-actions.yml
oci-build_spec.yaml
```

**2. Run the eval gate, as a pipeline would.**

```bash
python3 handbook/labs/12h-gitops-cicd/eval_gate.py
echo "exit code: $?"
```

```text
eval gate: pass rate 100%, minimum 90% -> PASS
exit code: 0
```

**3. Make the gate fail on purpose.** Write a golden file with a wrong expected source.

```bash
printf -- "- question: How many days of annual leave?\n  source: HR-99\n" \
  > /tmp/worse.yaml
python3 handbook/labs/12h-gitops-cicd/eval_gate.py --golden /tmp/worse.yaml
echo "exit code: $?"
```

```text
FAIL 'How many days of annual leave?': want ['HR-99'], got ['HR-01']
eval gate: pass rate 0%, minimum 90% -> BLOCK
exit code: 1
```

Exit code 1 stops any CI system. That is the whole trick.

**4. Run the tests on your starter.**

```bash
python3 -m pytest handbook/labs/12h-gitops-cicd 2>&1 | tail -1
```

```text
25 failed, 4 passed in 0.59s
```

The 4 passing tests check the Argo CD file, the eval gate and `set_image.py`. The failures end with a hint, such as `NotImplementedError: classify: return the first STAGE_RULES match`.

**5. Write the three TODO functions in `starter.py`.** `classify` names the stage of a step from rules like these:

```{.python include="labs/12h-gitops-cicd/solution.py" region="rules"}
```

The first rule that matches wins. So `rollout undo` is found before the deploy rule sees `kubectl`. Then write `order_findings`. Here is the worked answer:

```{.python include="labs/12h-gitops-cicd/solution.py" region="order"}
```

Last, write `secret_findings`. The parsers are done for you. They turn each format into one list of steps, so your three functions never need to know which cloud it was.

**6. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/12h-gitops-cicd 2>&1 | tail -1
```

```text
29 passed in 0.39s
```

**7. Check all five pipelines and the bad sample.**

```bash
python3 handbook/labs/12h-gitops-cicd/solution.py
```

```{.text include="labs/12h-gitops-cicd/expected_output.txt"}
```

Each line under a file name shows the stages in order. OCI stops after the scan, because its push and deploy happen in later pipeline stages. Cloud Build stops at deploy, because Cloud Deploy runs the rollout. In the buildspec, rollback comes before smoke, because one command waits for the rollout and undoes it on failure.

**8. Read the bad sample's findings.** It builds, pushes, then scans. It deploys before the eval gate and without a signature. And it has an API key and a docker password in plain text. With a file path, the script exits with code 1:

```bash
python3 handbook/labs/12h-gitops-cicd/solution.py \
  handbook/labs/12h-gitops-cicd/samples/bad-buildspec.yml
echo "exit code: $?"
```

```text
bad-buildspec.yml: 5 finding(s)
  build > push > scan > deploy > eval
  P001 deploy 'kubectl apply -k' runs before any eval
  P002 push 'docker push policy-assistant:1' runs before any scan
  P003 deploy 'kubectl apply -k' runs before any sign
  P004 env: MODEL_API_KEY has a literal value
  P004 docker login -u: looks like a real secret
exit code: 1
```

**9. Optional, with your own accounts.** Copy `pipelines/github-actions.yml` to `.github/workflows/` in a fork. Create the AWS role with the OIDC trust from the table, and push. Or install Argo CD in the kind cluster from the Kubernetes chapter and apply `argocd/application.yaml` with your fork's URL. These steps were not run while writing this book, because they need accounts.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `Could not assume role with OIDC` in GitHub Actions | The trust policy's `sub` does not match the repo, branch or environment | Copy the exact `sub` format from the GitHub docs. Check `aud` too |
| `Credentials could not be loaded` on the login step | The job has no `id-token: write` permission | Add it to the job's `permissions` |
| Cloud Build fails with an invalid substitution | A bash `$VAR` was read as a substitution | Write `$$VAR`. Own substitutions must start with `_` |
| `SHORT_SHA` is empty in Cloud Build | The build was started by hand, not by a trigger | Pass it with `--substitutions`, or use a trigger |
| The registry has images with known critical issues | The push came before the scan | Scan the local image, push only when the scan exits 0 |
| Argo CD shows `OutOfSync` again and again | Someone or something changes the cluster by hand | Find who. With `selfHeal` Argo CD sets it back, so fix the source in Git |
| The eval gate passes but users see worse answers | The golden set is too small or too easy | Add real failing questions from production logs to the set |
| A key appears in a CI log | It was a plain variable or printed by a command | Rotate it now. Move it to the secret store, or remove it with OIDC |

## In the interview

::: say
"No long-lived cloud keys in CI. The job gets a short OIDC token, and the cloud role trusts only our repo and the main branch. If the CI system leaks, there is no key to steal."
:::

::: say
"On AWS I'd use CodePipeline with CodeBuild, on Google Cloud Build with Cloud Deploy, on Azure, Azure Pipelines with environments and approvals. On OCI it's DevOps build and deployment pipelines. The stages are the same everywhere. Only the file format changes."
:::

::: {.practice title="A bad prompt reached production"}
A customer's team changed the system prompt on Friday. On Monday, the assistant refuses half of the HR questions. Their pipeline has lint, tests, build and deploy. What do you add, and how do you fix Monday?
:::

::: answer
For Monday, I roll back. With GitOps that is a revert of the commit that changed the prompt, and Argo CD applies the old version. Then I add an eval gate before the build. It has 100 golden questions from real traffic, including the HR ones, and a minimum pass rate the business agrees to. Prompts and model settings live in the repo, so every change runs through the gate. I add a smoke test after deploy that asks two real questions. And production gets a manual approval, so a person sees the eval score before the release.
:::

## Check yourself

1. What is the difference between continuous delivery and continuous deployment?

::: answer
Delivery: every passing change is ready to ship, and a person releases it. Deployment: it ships by itself.
:::

2. Why must the scan come before the push?

::: answer
Otherwise a vulnerable image is already in the registry, where someone can pull and run it.
:::

3. Why sign the digest and not the tag?

::: answer
A tag can be moved to another image. The digest names exactly one image, so the signature always means that image.
:::

4. In GitOps, how do you roll back?

::: answer
Revert the commit in Git. The controller in the cluster applies the old state.
:::

5. What does `id-token: write` give a GitHub Actions job?

::: answer
The right to request an OIDC token for the cloud login. It gives no write access to other resources.
:::

6. Where does an OCI DevOps build push the image?

::: answer
Not in `build_spec.yaml`. A later Deliver Artifacts stage pushes the image named in `outputArtifacts`.
:::

## Sources

S1. OpenID Connect, GitHub Actions documentation. https://docs.github.com/en/actions/concepts/security/openid-connect (read 24 Dec 2026)
S2. Configuring OpenID Connect in Amazon Web Services, GitHub Actions documentation. https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws (read 24 Dec 2026)
S3. google-github-actions/auth, GitHub. https://github.com/google-github-actions/auth (read 24 Dec 2026)
S4. Use GitHub Actions to connect to Azure with OpenID Connect, Microsoft Learn. https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect (read 24 Dec 2026)
S5. Token Exchange Grant Type: Exchanging a JSON Web Token for a UPST, OCI IAM documentation, Oracle. https://docs.oracle.com/iaas/Content/Identity/api-getstarted/json_web_token_exchange.htm (read 24 Dec 2026)
S6. Build specification reference for CodeBuild, AWS documentation. https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html (read 24 Dec 2026)
S7. What is AWS CodePipeline?, AWS documentation. https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html (read 24 Dec 2026)
S8. Add a manual approval action to a stage, AWS CodePipeline documentation. https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html (read 24 Dec 2026)
S9. Build configuration file schema, Cloud Build documentation, Google Cloud. https://docs.cloud.google.com/build/docs/build-config-file-schema (read 24 Dec 2026)
S10. Cloud Deploy overview, Google Cloud documentation. https://docs.cloud.google.com/deploy/docs/overview (read 24 Dec 2026)
S11. YAML schema reference, Azure Pipelines, Microsoft Learn. https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/?view=azure-pipelines (read 24 Dec 2026)
S12. DevOps overview, OCI documentation, Oracle. https://docs.oracle.com/en-us/iaas/Content/devops/using/devops_overview.htm (read 24 Dec 2026)
S13. Build Specification, OCI DevOps documentation, Oracle. https://docs.oracle.com/iaas/Content/devops/using/build_specs.htm (read 24 Dec 2026)
S14. Declarative Setup, Argo CD documentation. https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/ (read 24 Dec 2026)
S15. Core Concepts, Flux documentation. https://fluxcd.io/flux/concepts/ (read 24 Dec 2026)
S16. Signing Containers, Sigstore documentation. https://docs.sigstore.dev/cosign/signing/signing_with_containers/ (read 24 Dec 2026)
S17. Verifying Signatures, Sigstore documentation. https://docs.sigstore.dev/cosign/verifying/verify/ (read 24 Dec 2026)
S18. Signing with Self-Managed Keys (key management overview), Sigstore documentation. https://docs.sigstore.dev/cosign/key_management/overview/ (read 24 Dec 2026)
S19. trivy image, Trivy CLI reference (v0.55 documentation), Aqua Security. https://trivy.dev/docs/v0.55/references/configuration/cli/trivy_image/ (read 24 Dec 2026)
S20. Connect to Azure with an Azure Resource Manager service connection, Azure Pipelines, Microsoft Learn. https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops (read 24 Dec 2026)
S21. Substitute variable values, Cloud Build documentation, Google Cloud. https://docs.cloud.google.com/build/docs/configuring-builds/substitute-variable-values (read 24 Dec 2026)
