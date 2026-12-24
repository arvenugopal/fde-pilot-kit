# Kubernetes on EKS, GKE, AKS and OKE

After this chapter you can read and write the Kubernetes manifests for a small AI service. You can explain probes, resources, autoscaling and disruption budgets with numbers. You can lock a pod down with a security context and a network policy. And you can give it a cloud identity without keys on each of the four big clouds.

::: {.added title="Start here"}
**In plain words:** Kubernetes runs many copies of your container on a group of machines. It restarts broken copies, sends traffic only to healthy ones and adds copies when load grows. You describe what you want in YAML files, and Kubernetes keeps it that way.

**Time:** about 50 minutes reading, 45 minutes lab.

**You need:** Python 3.10+ with pytest and pyyaml. Docker, kind and kubectl are optional, for running the app in a local cluster.

**Lab:** `handbook/labs/12g-kubernetes/`
:::

## The idea

The containers chapter packed the policy assistant into an image. Now somebody must run it: two copies or more, on several machines, with restarts, updates and scaling. Doing this by hand does not work for long.

**Kubernetes** is a system that does it for you. You give it a **manifest**, a YAML file that says what should run. A set of controllers inside Kubernetes then compares what runs with what you asked for. When they differ, the controllers fix it. This loop is called **reconciliation**.

Most enterprise customers already have Kubernetes, or will choose it for their AI platform. Each cloud sells a managed version, where the cloud runs the control plane for you:

| Cloud | Managed Kubernetes |
|---|---|
| AWS | Amazon Elastic Kubernetes Service (EKS) |
| Google Cloud | Google Kubernetes Engine (GKE) |
| Azure | Azure Kubernetes Service (AKS) |
| Oracle Cloud | OCI Kubernetes Engine (OKE) |

For a forward deployed engineer, the hard part is rarely "how do I start a pod". It is the questions the platform team asks before they let your AI service in. Does it have probes? Limits? Does it run as root? How does it get to the model API without a key? This chapter answers each one.

::: say
"Before I deploy to the customer's cluster, I read their platform rules. Then my manifests pass their checks the first time: probes, limits, non-root, a disruption budget and a network policy. That saves a week of review rounds."
:::

## The core objects

You need about ten kinds of objects. Here they are, from small to large.

| Object | What it is | In the lab |
|---|---|---|
| Pod | One or more containers that run together on one machine | Created by the Deployment |
| Deployment | Keeps N copies of a pod running and updates them step by step | `deployment.yaml` |
| Service | One stable address in front of all copies | `service.yaml` |
| Ingress | Rules that bring outside HTTP traffic to a Service | `ingress.yaml` |
| ConfigMap | Settings as key and value | `configmap.yaml` |
| Secret | Small secret values | Not in Git, see below |
| ServiceAccount | The identity of the pod | `serviceaccount.yaml` |
| HorizontalPodAutoscaler | Adds or removes copies by load | `hpa.yaml` |
| PodDisruptionBudget | How many copies may be down during maintenance | `pdb.yaml` |
| NetworkPolicy | Which traffic may reach or leave the pods | `networkpolicy.yaml` |

A **namespace** groups these objects, like a folder. The lab puts everything into the namespace `policy-assistant`.

A **label** is a key and value on an object, like `app: policy-assistant`. A **selector** finds objects by label. The Service, the PodDisruptionBudget and the NetworkPolicy all find the pods this way. If one label is wrong, the link silently breaks. That is the most common beginner bug.

```text
[Ingress] -> [Service: selector app=policy-assistant]
                 -> [Pod 1] [Pod 2]   (made by the Deployment)
```

### About Ingress in 2026

An Ingress needs an **ingress controller** in the cluster to do anything. For years the most common one was ingress-nginx. Its maintenance ended in March 2026, with no more releases or security fixes after that [S19]. The Kubernetes blog suggests moving to the **Gateway API**, the newer way to bring traffic in [S19]. The lab keeps a plain Ingress with a placeholder class name, because it is short to read. In a customer cluster, use the controller or Gateway that their platform team supports.

## Probes: is it alive, is it ready?

Kubernetes checks each container with **probes**. A probe is a small test, often an HTTP call. There are three kinds [S1]:

| Probe | Question | When it fails |
|---|---|---|
| Liveness | Is the process broken? | The kubelet kills the container and restarts it |
| Readiness | Can it take traffic now? | The pod stops getting traffic from Services. It is not restarted |
| Startup | Has a slow app finished starting? | Liveness waits until it passes. If it never passes, the container is killed |

The **kubelet** is the Kubernetes agent on each machine. It runs the probes.

The policy assistant maps them to its two endpoints:

```{.yaml include="labs/12g-kubernetes/k8s/base/deployment.yaml"}
```

Look at the numbers. The startup probe tries every 2 seconds, up to 30 times. So the app has 60 seconds to start before Kubernetes gives up. Liveness checks every 10 seconds and allows 3 failures, so a hung process is restarted after about 30 seconds. Readiness checks every 5 seconds and removes the pod after 2 failures, about 10 seconds.

For AI services, the startup probe is the important one. A service that loads an embedding model may need 60 seconds to start. Without a startup probe, liveness would kill it at second 30, again and again. This loop is called **CrashLoopBackOff**.

::: mistake
Pointing liveness at an endpoint that calls the model or a database. When the model provider is slow, every copy fails liveness at once and restarts. Now nothing serves at all. Liveness checks only the process. Readiness may check the model.
:::

## Resources, autoscaling and disruption budgets

### Requests and limits

Each container says how much CPU and memory it needs.

**Requests** are what the scheduler reserves on a machine. **Limits** are the most the container may use. CPU is measured in millicores: `100m` is one tenth of a CPU core. Memory uses `Mi` (mebibytes) and `Gi` (gibibytes).

| | CPU | Memory | What happens at the limit |
|---|---|---|---|
| Request | `100m` | `128Mi` | Reserved for the pod |
| Limit | `500m` | `256Mi` | CPU is slowed down. Memory: the container is killed (OOMKilled) |

Set memory limits from measurements. Run a load test, watch the real peak, and add a margin. An AI service that loads a model has a large step at start and then a flat line.

### The HorizontalPodAutoscaler

The **HorizontalPodAutoscaler (HPA)** changes the number of copies. Its basic formula is [S2]:

```text
desired = ceil( current replicas x current value / target value )
```

The lab targets 70% CPU use. Say 2 copies run at 140% of their CPU request. Then `ceil(2 × 140 / 70) = 4` copies. The HPA does nothing when the ratio is within a tolerance of 0.1 around 1.0, by default [S2].

Two things must be true for this to work. First, the cluster needs a metrics API, usually the Metrics Server, which you install separately [S2]. Second, each container needs a CPU request. Without the request, CPU use in percent is not defined, and the autoscaler does nothing for that metric [S2].

For AI services, CPU is often the wrong signal. A service that waits for a remote model uses little CPU, even when it is overloaded. Then scale on requests in flight or queue length, through a custom metrics adapter [S2].

### PodDisruptionBudget

Kubernetes sometimes removes pods on purpose. A node is drained for an upgrade, or the cluster shrinks. These are **voluntary disruptions**. A hardware failure is an **involuntary** one [S3].

A **PodDisruptionBudget (PDB)** limits how many copies of an app may be down at the same time from voluntary disruptions [S3]. The lab says `minAvailable: 1`. With 2 copies, a drain can take one copy away, then must wait until a new copy is ready.

A PDB only helps if you run 2 copies or more. With 1 copy and `minAvailable: 1`, a drain can never finish. With 1 copy and no PDB, every upgrade means downtime. So the lab's checker asks for both: at least 2 replicas and a PDB.

::: example
A customer's cluster upgrade took down their chat assistant for 4 minutes (invented). It ran 1 copy without a PDB. The fix was 2 copies in different zones, a PDB with `minAvailable: 1` and a startup probe. The next upgrade had no downtime.
:::

## Locking the pod down

### The security context

The **security context** sets what a container may do on the machine. The lab sets these values:

| Setting | Value | Why |
|---|---|---|
| `runAsNonRoot` | `true` | Kubernetes refuses to start the container as root |
| `runAsUser` | `10001` | The same user as in the image |
| `allowPrivilegeEscalation` | `false` | A process cannot gain more rights than its parent |
| `readOnlyRootFilesystem` | `true` | An attacker cannot write tools into the container |
| `capabilities.drop` | `["ALL"]` | No special Linux rights |
| `seccompProfile` | `RuntimeDefault` | Blocks rarely needed system calls |

Kubernetes defines three **Pod Security Standards**. The strictest, called Restricted, requires `runAsNonRoot`, no privilege escalation, dropping all capabilities and a seccomp profile [S5]. A read-only root file system is not part of it [S5], but it is good practice. The lab's namespace has the label `pod-security.kubernetes.io/enforce: restricted`, so the cluster rejects pods that break these rules.

A read-only file system needs a place for temporary files. The lab mounts a small `emptyDir` volume at `/tmp`. Python itself does not write `.pyc` files, because the image sets `PYTHONDONTWRITEBYTECODE=1`.

### NetworkPolicy: deny first, then allow

By default, every pod can talk to every other pod in the cluster. A **NetworkPolicy** limits that. A good pattern has three parts:

```{.yaml include="labs/12g-kubernetes/k8s/base/networkpolicy.yaml"}
```

The first policy selects all pods (`podSelector: {}`) and allows nothing. The second lets the ingress controller's namespace reach port 8080. The third allows DNS. Without it, the app cannot look up any name, because a default deny on egress also blocks DNS [S4].

Two warnings. A NetworkPolicy does nothing unless the cluster's network plugin enforces it. The documentation says a policy without a controller that implements it has no effect [S4]. Ask the platform team, or test it. And a real AI app also needs egress to its model API, its vector database and its log service. Add one allow rule per target.

### Secrets

A Kubernetes **Secret** holds small secret values, such as an API key. Its values are base64 text in the manifest. Base64 is an encoding, not encryption: anyone can decode it. So never commit a Secret manifest to Git.

The better pattern keeps the secret in the cloud's secret store and copies it into the cluster. **External Secrets Operator** does this. It reads from AWS Secrets Manager, Google Secret Manager, Azure Key Vault, Oracle Vault and others, and writes a normal Kubernetes Secret [S14]. You describe the connection in a `SecretStore` or `ClusterSecretStore`, and each secret in an `ExternalSecret` [S14]. The best pattern needs no stored secret at all: the pod gets a cloud identity.

## Cloud identity for pods, without keys

The policy assistant may need to call a model API, read a bucket or write logs in the cloud. The old way was a cloud access key in a Secret. Keys leak, and they rarely get rotated. Every cloud now offers a way to link a Kubernetes ServiceAccount to a cloud identity. The pod then gets short-lived credentials automatically.

| Cloud | Feature | How the link is made |
|---|---|---|
| AWS | EKS Pod Identity [S7] | An association maps a namespace and ServiceAccount to an IAM role. No annotation is needed. The role trusts `pods.eks.amazonaws.com` |
| AWS (older) | IAM roles for service accounts, IRSA [S8] | An OIDC provider per cluster, and the annotation `eks.amazonaws.com/role-arn` on the ServiceAccount [S9] |
| Google Cloud | Workload Identity Federation for GKE [S10] | Grant an IAM role to the principal of the ServiceAccount. No key files [S10] |
| Azure | Microsoft Entra Workload ID [S12] | Annotation `azure.workload.identity/client-id` on the ServiceAccount, label `azure.workload.identity/use: "true"` on the pod, and a federated identity credential |
| Oracle Cloud | OKE workload identity [S13] | An IAM policy names the cluster, namespace and ServiceAccount. Only on enhanced clusters |

A few details that trip people up.

**EKS.** AWS calls Pod Identity simpler than IRSA, because it does not use OIDC identity providers [S7]. You can also reuse the same role in many clusters without editing its trust policy [S7]. The CLI call is `aws eks create-pod-identity-association` with the cluster, namespace, ServiceAccount and role.

**GKE.** The principal has a long, exact format [S10]:

```text
principal://iam.googleapis.com/projects/PROJECT_NUMBER/locations/
  global/workloadIdentityPools/PROJECT_ID.svc.id.goog/subject/ns/
  NAMESPACE/sa/SERVICEACCOUNT
```

It is one line in real use. In Autopilot clusters the feature is always on [S11]. Some Google APIs do not accept the federated token yet. Then you link the ServiceAccount to an IAM service account with the annotation `iam.gke.io/gcp-service-account` [S11].

**AKS.** Only pods with the label are changed by the Workload ID webhook. Without the label, the pod gets no token and no Azure settings [S12]. A change to the annotations needs a pod restart [S12].

**OKE.** The policy uses `request.principal.type = 'workload'` plus the namespace, ServiceAccount and cluster OCID [S13]. Workload identity works only through the OCI SDKs, and only on enhanced clusters [S13].

The lab has one overlay folder per cloud. An **overlay** is a small kustomize file that changes the base manifests for one target. Each overlay sets the cloud's image address. The AKS overlay adds the annotation and the label. The OKE overlay mounts the ServiceAccount token, which the base turns off.

## GPU node pools

Most AI services in a pilot call a model API and need no GPU. When the customer runs their own model, you add a **GPU node pool**: a group of machines with GPUs, separate from the normal ones.

Three rules:

- **Request GPUs in `limits`.** The resource name comes from the vendor's device plugin, such as `nvidia.com/gpu`. If you set both request and limit, they must be equal [S6]. So a GPU cannot be shared through this setting.
- **A device plugin must run on the GPU nodes**, with the vendor's drivers, or Kubernetes does not see the GPUs at all [S6]. Managed services often install this for you. Check the docs of yours.
- **Keep other pods off.** Put a **taint** on GPU nodes, and a matching **toleration** only on GPU workloads. Otherwise a small web pod may take a node that costs many times more.

## The four managed services

Each cloud has a mode where it also runs the nodes for you. This removes most node upgrades and patching.

| | EKS | GKE | AKS | OKE |
|---|---|---|---|---|
| Hands-off mode | EKS Auto Mode [S15] | Autopilot [S16] | AKS Automatic [S17] | Enhanced cluster with virtual nodes [S18] |
| Nodes | AWS manages them, with Karpenter scaling and Bottlerocket-based images [S15] | Google manages them [S16] | Azure manages node pools with node autoprovisioning [S17] | Virtual node pools exist only on enhanced clusters [S18] |
| Pod identity | Pod Identity or IRSA. Auto Mode needs no Pod Identity Agent install [S15] | Workload Identity Federation, always on in Autopilot [S11] | Workload ID with OIDC issuer, preconfigured in Automatic [S17] | Workload identity, enhanced clusters only [S13] |
| Notes | Auto Mode also sets up load balancers for Services and Ingress [S15] | General pods are billed per pod. Pods that pick special hardware are billed per node [S16] | Automatic enforces baseline Pod Security Standards [S17] | Enhanced clusters have a financially backed SLA. Basic ones have only an objective [S18] |

Prices change often and differ by region, so check each pricing page before you quote a number.

::: say
"On any of the four clouds, I give the pod a cloud identity, not a key. On EKS that is Pod Identity, on GKE Workload Identity Federation. On AKS it is Entra Workload ID, and on OKE workload identity on an enhanced cluster. The manifests stay the same. Only a small overlay per cloud changes."
:::

## Lab: Check the policy assistant manifests

You write a small checker in Python. It reads the manifests, like a platform team's admission check would, and reports what is missing. The real manifests must give zero findings. A bad sample must give all eight.

**1. Look at the files.**

```bash
ls handbook/labs/12g-kubernetes handbook/labs/12g-kubernetes/k8s/base
```

```text
handbook/labs/12g-kubernetes:
expected_output.txt
k8s
samples
solution.py
starter.py
test_12g_kubernetes.py

handbook/labs/12g-kubernetes/k8s/base:
configmap.yaml
deployment.yaml
hpa.yaml
ingress.yaml
kustomization.yaml
namespace.yaml
networkpolicy.yaml
pdb.yaml
service.yaml
serviceaccount.yaml
```

`k8s/overlays/` has one folder per cloud: `eks`, `gke`, `aks` and `oke`. Read the comments at the top of each. They show the identity setup for that cloud.

**2. Run the tests on your starter.**

```bash
python3 -m pytest handbook/labs/12g-kubernetes 2>&1 | tail -1
```

```text
13 failed, 8 passed in 0.37s
```

The 8 passing tests check the files themselves, such as "the overlays point at the base". The 13 failures end with a hint like `NotImplementedError: probes: flag missing liveness/readiness probes (K001)`.

**3. Write the four TODO functions in `starter.py`.** `check_probes`, `check_resources`, `check_security` and `check_replicas_and_pdb`. The tests load the real files with `yaml.safe_load_all`, which reads every document in a file separated by `---`. Here is the worked answer for the security rules:

```{.python include="labs/12g-kubernetes/solution.py" region="security"}
```

The container's own value wins over the pod's value. That is also how Kubernetes decides.

**4. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/12g-kubernetes 2>&1 | tail -1
```

```text
21 passed in 0.17s
```

**5. Run the checker on the base and on the bad sample.**

```bash
python3 handbook/labs/12g-kubernetes/solution.py
```

```{.text include="labs/12g-kubernetes/expected_output.txt"}
```

The bad sample is a typical first try: one copy, `:latest`, no probes, no limits, root. Each finding names the object, so a reviewer knows where to look.

**6. Optional, needs Docker, kind and kubectl: run it in a local cluster.** **kind** runs a Kubernetes cluster inside Docker containers on your laptop [S20].

```bash
kind create cluster --name policy
docker build -t policy-assistant:0.1.0 handbook/labs/12f-containers
kind load docker-image policy-assistant:0.1.0 --name policy
kubectl apply -k handbook/labs/12g-kubernetes/k8s/base
kubectl -n policy-assistant rollout status deploy/policy-assistant
kubectl -n policy-assistant get pods
```

Expected shape of the output (not run while this book was written, because Docker was not running):

```text
deployment "policy-assistant" successfully rolled out
NAME                                READY   STATUS    RESTARTS   AGE
policy-assistant-6d9c7b8f5d-4xk2p   1/1     Running   0          40s
policy-assistant-6d9c7b8f5d-9wq7m   1/1     Running   0          40s
```

The pod names end in random letters. We use a version tag and `imagePullPolicy: IfNotPresent`, so the cluster uses the loaded image and does not try to pull it. The kind guide warns that `:latest` would make Kubernetes try to pull it [S20].

**7. Optional: call it through the Service.**

```bash
kubectl -n policy-assistant port-forward svc/policy-assistant 8080:80
curl -s localhost:8080/readyz
```

Expected shape: `{"status":"ready","model":"fake-policy-model-v1"}`. Run `kubectl -n policy-assistant get hpa` too. Without the Metrics Server it shows `<unknown>` for CPU, as explained in the autoscaling section.

**8. Optional: see what an overlay changes, then clean up.**

```bash
kubectl kustomize handbook/labs/12g-kubernetes/k8s/overlays/aks \
  | grep -n "azure.workload.identity"
kind delete cluster --name policy
```

Expected shape: two lines, the client id annotation and the `use: "true"` label.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `CrashLoopBackOff` right after start | Liveness kills the app while it still loads | Add a startup probe with enough time |
| Pods are `Running` but the Service gives no answer | The Service selector does not match the pod labels | Compare `kubectl get pods --show-labels` with the selector |
| `ErrImagePull` on kind | The image was not loaded, or uses `:latest` | `kind load docker-image`, use a version tag |
| Pods rejected: `violates PodSecurity "restricted"` | A security setting is missing | Add the settings from the security context table |
| The HPA shows `<unknown>` | No Metrics Server, or no CPU request | Install the Metrics Server, set `requests.cpu` |
| A node drain hangs forever | One replica and `minAvailable: 1` | Run 2 or more replicas |
| The app cannot reach anything after the NetworkPolicy | Default deny also blocks DNS and egress | Allow DNS, then one rule per needed target |
| Azure calls fail with no credential found | The pod label `azure.workload.identity/use` is missing | Add the label in the pod template, restart the pods |

## In the interview

::: say
"Liveness asks: is the process broken? Readiness asks: can it take traffic now? For an AI service I add a startup probe, because loading a model can take a minute. And I never let liveness call the model."
:::

::: say
"Two replicas, a PodDisruptionBudget and spread across zones. Without that, every cluster upgrade is a small outage."
:::

::: {.practice title="The platform team says no"}
You deploy the policy assistant to a bank's AKS cluster. The platform team rejects it: "no limits, runs as root, uses a client secret in a Kubernetes Secret". You have one day. What do you change?
:::

::: answer
I add requests and limits from a short load test, for example 100m and 128Mi requested, 500m and 256Mi as limits. I set the security context: runAsNonRoot, user 10001, no privilege escalation, read-only root file system, drop all capabilities, RuntimeDefault seccomp. I make sure the image itself has a non-root `USER`. Then I remove the client secret. I create a managed identity with a federated credential for our ServiceAccount. I annotate the ServiceAccount with its client id and add the Workload ID label to the pod. Finally, I run their policy checks before I send it back.
:::

## Check yourself

1. What is the difference between a failed liveness probe and a failed readiness probe?

::: answer
Liveness failure: the container is restarted. Readiness failure: the pod gets no traffic from Services, but keeps running.
:::

2. Two copies run at 105% of the CPU target. How many copies does the HPA want?

::: answer
`ceil(2 × 105 / 100) = ceil(2.1) = 3`. But the ratio 1.05 is inside the default tolerance of 0.1, so the HPA does not scale.
:::

3. Why does a PodDisruptionBudget need at least two replicas?

::: answer
With one replica and `minAvailable: 1`, no pod may ever go, so a drain hangs. With one replica and no budget, every drain is downtime.
:::

4. Why does a default-deny NetworkPolicy often break an app at once?

::: answer
It also blocks DNS and all egress. You must allow DNS and each needed target explicitly.
:::

5. On which cloud does the link from ServiceAccount to cloud role need no annotation at all?

::: answer
EKS with Pod Identity, GKE with direct Workload Identity Federation, and OKE workload identity. AKS needs the client id annotation and a pod label.
:::

## Sources

S1. Configure Liveness, Readiness and Startup Probes, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes.md (read 24 Dec 2026)
S2. Horizontal Pod Autoscaling, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale.md (read 24 Dec 2026)
S3. Disruptions, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/workloads/pods/disruptions.md (read 24 Dec 2026)
S4. Network Policies, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/services-networking/network-policies.md (read 24 Dec 2026)
S5. Pod Security Standards, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/concepts/security/pod-security-standards.md (read 24 Dec 2026)
S6. Schedule GPUs, Kubernetes documentation (page source on GitHub). https://raw.githubusercontent.com/kubernetes/website/main/content/en/docs/tasks/manage-gpus/scheduling-gpus.md (read 24 Dec 2026)
S7. Learn how EKS Pod Identity grants pods access to AWS services, Amazon EKS User Guide. https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html (read 24 Dec 2026)
S8. IAM roles for service accounts, Amazon EKS User Guide. https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html (read 24 Dec 2026)
S9. Assign IAM roles to Kubernetes service accounts, Amazon EKS User Guide. https://docs.aws.amazon.com/eks/latest/userguide/associate-service-account-role.html (read 24 Dec 2026)
S10. About Workload Identity Federation for GKE, Google Cloud documentation. https://docs.cloud.google.com/kubernetes-engine/docs/concepts/workload-identity (read 24 Dec 2026)
S11. Authenticate to Google Cloud APIs from GKE workloads, Google Cloud documentation. https://docs.cloud.google.com/kubernetes-engine/docs/how-to/workload-identity (read 24 Dec 2026)
S12. Use Microsoft Entra Workload ID with AKS, Microsoft Learn. https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview (read 24 Dec 2026)
S13. Granting Workloads Access to OCI Resources, OCI Kubernetes Engine documentation, Oracle. https://docs.oracle.com/iaas/Content/ContEng/Tasks/contenggrantingworkloadaccesstoresources.htm (read 24 Dec 2026)
S14. External Secrets Operator documentation. https://external-secrets.io/latest/ (read 24 Dec 2026)
S15. Automate cluster infrastructure with EKS Auto Mode, Amazon EKS User Guide. https://docs.aws.amazon.com/eks/latest/userguide/automode.html (read 24 Dec 2026)
S16. Autopilot overview, GKE documentation, Google Cloud. https://docs.cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview (read 24 Dec 2026)
S17. What is Azure Kubernetes Service (AKS) Automatic?, Microsoft Learn. https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic (read 24 Dec 2026)
S18. Comparing Enhanced Clusters with Basic Clusters, OCI Kubernetes Engine documentation, Oracle. https://docs.oracle.com/en-us/iaas/Content/ContEng/Tasks/contengcomparingenhancedwithbasicclusters_topic.htm (read 24 Dec 2026)
S19. Ingress NGINX Retirement: What You Need to Know, Kubernetes blog, 11 Nov 2025. https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/ (read 24 Dec 2026)
S20. Quick Start, kind documentation. https://kind.sigs.k8s.io/docs/user/quick-start/ (read 24 Dec 2026)
