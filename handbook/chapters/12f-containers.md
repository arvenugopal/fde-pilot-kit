# Containers for AI apps

After this chapter you can package a small AI service as a container image that is small, safe and repeatable. You can explain layers, multi-stage builds and why the app must not run as root. You can scan an image and push it to the registry of each of the four big clouds. You can also reason about the size and start time of images with models inside.

::: {.added title="Start here"}
**In plain words:** A container image is a box with your app and everything it needs to run. The same box runs on your laptop, in CI and in the cloud. This chapter shows how to pack the box well, so it is small, has no secrets inside and is not easy to attack.

**Time:** about 40 minutes reading, 45 minutes lab.

**You need:** Python 3.10+ with pytest, fastapi, httpx and uvicorn (see `handbook/requirements.txt`). Docker is optional.

**Lab:** `handbook/labs/12f-containers/`
:::

## The idea

Every AI pilot ends with the same question from the customer: "How do we run this?" The answer is almost always a container. Kubernetes, Amazon ECS, Google Cloud Run, Azure Container Apps and OCI Container Instances all run containers.

A **container image** is a read-only package. It holds the operating system files, the Python runtime, your libraries and your code. A **container** is a running copy of an image, with its own process and network.

Why does this matter to the customer? Three reasons:

| Problem without containers | With a container image |
|---|---|
| "It works on my laptop" | The same image runs everywhere |
| Nobody knows which library versions run in prod | The image is fixed. Its digest names it exactly |
| A security review of each server | The security team scans one image before it is used |

The running example in the DevOps chapters is a small FastAPI **policy assistant**. It answers HR questions such as "How much annual leave do I get?". In the lab it uses a fake, deterministic model, so it needs no GPU and no API key. The policies themselves are invented. The Kubernetes chapter and the GitOps and CI/CD chapter reuse the same app.

## Images and layers

An image is built from a **Dockerfile**, a text file with one instruction per line. Each instruction that changes files makes a **layer**. A layer is a set of file changes on top of the layer below it.

```text
[base: python:3.12-slim] -> [pip install] -> [copy main.py] -> image
```

Layers matter for two reasons.

**Speed.** Docker caches each layer. If a layer and everything below it did not change, Docker reuses it. So put the things that change least at the top: base image first, then libraries, then your code. A code change then rebuilds only the last small layer.

**Size and secrets.** A file deleted in a later layer is still inside the earlier layer. Anyone who pulls the image can read it. So a key you copied in and removed later is still in the image.

An image has a **tag**, like `policy-assistant:0.1.0`, and a **digest**, like `sha256:3f1c...`. A tag is a label that someone can move to another image. A digest is a hash of the content and never changes. Docker's guide says it plainly: by pinning an image to a digest, you always get the same image version [S1].

::: mistake
Using `:latest`. It is not "the newest version". It is just the default tag name, and it moves. Two servers that pull `:latest` an hour apart can run different code. Use a version tag in the Dockerfile, and a digest when you deploy.
:::

## A good Dockerfile for an AI service

Here is the lab's Dockerfile. Read it once, then we go through the rules.

```{.text include="labs/12f-containers/Dockerfile"}
```

### The rules, one by one

**1. A small, trusted base image.** Start from an official image and choose a slim variant [S1]. `python:3.12-slim` has far fewer packages than the full image. Fewer packages mean fewer security findings and a smaller download.

**2. Pinned versions.** Pin the base image tag, and in production also the digest. Pin every library in `requirements.txt` with `==`. Then a rebuild next month gives the same result.

**3. Multi-stage builds.** The first stage installs packages. The second stage copies only the installed result. Build tools and caches stay behind in the first stage, so they never ship [S1]. For AI apps this often saves hundreds of megabytes, because packages like compilers are only needed to build.

**4. A non-root user.** By default a container runs as `root`. If an attacker breaks into the app, they are root inside the container. Docker recommends running services without root privileges where you can [S1]. The lab creates user `10001` and switches to it with `USER`. Kubernetes can then enforce `runAsNonRoot` (see the Kubernetes chapter).

**5. No secrets in the image.** Never put an API key in `ENV`, `ARG` or a copied file. Values set with `ENV` stay in the image and can be seen with `docker inspect` [S2]. If the build itself needs a secret, for example to download a private package, use a secret mount. It makes the secret available to one `RUN` step without writing it into the image [S2]:

```bash
docker build --secret id=pip,src=$HOME/.pip-token -t app:1.0 .
```

At run time, the platform gives the secret to the container from its secret store. The image never sees it.

**6. A `.dockerignore` file.** The build sends the folder to Docker as the **build context**. Without `.dockerignore`, that includes `.git`, `.env` files and test data. The lab's file is strict: it ignores everything, then allows only the two files the image needs.

```{.text include="labs/12f-containers/.dockerignore"}
```

**7. `COPY`, not `ADD`, for local files.** `ADD` can also download URLs and unpack archives. Docker's guide says to use `COPY` for files from the build context [S1]. A download from a URL during the build can change without warning.

**8. Clean up package lists.** If you install system packages with `apt-get`, do `update` and `install` in one `RUN`, then remove `/var/lib/apt/lists/*`. The guide says this keeps the apt cache out of the layer and makes the image smaller [S1].

**9. A `HEALTHCHECK`.** It tells Docker how to test that the app still works. The lab calls `/healthz` with Python's own `urllib`, so the image needs no `curl`. Kubernetes ignores this instruction and uses its own probes, but Docker, Docker Compose and some services use it.

### The app itself

The app has three endpoints:

| Endpoint | Purpose | Calls the model? |
|---|---|---|
| `GET /healthz` | "The process is alive." Used for liveness | No, never |
| `GET /readyz` | "The model is loaded, send me traffic." Used for readiness | No, it checks a flag |
| `POST /ask` | The real work | Yes |

Keep `/healthz` cheap. If it calls the model and the model provider is slow, the platform thinks your app is dead and restarts it. Then all copies restart at once, and a small slowdown becomes an outage.

The request is checked by a **pydantic** model: `question` must be 3 to 500 characters. FastAPI answers with status 422 when it is not. Large requests are stopped even earlier, by a small middleware that reads the `content-length` header:

```{.python include="labs/12f-containers/app/main.py" region="limit"}
```

Why limit the size? An AI endpoint is expensive per request. A 5 MB "question" can cost real money in tokens, or fill the memory of the container. Reject it before it reaches the model.

::: say
"My health check never calls the model. Liveness says the process is up, readiness says the model is loaded. If the model provider is slow, I want fewer requests, not a restart storm."
:::

## Scanning images

An image contains hundreds of packages, and new security bugs are found every week. An **image scanner** compares the packages in the image with a database of known vulnerabilities, called **CVEs** (Common Vulnerabilities and Exposures).

**Trivy** is a free, open-source scanner that runs on a laptop or in CI. You can choose which severities to report and set an exit code when it finds problems [S3]:

```bash
trivy image --severity HIGH,CRITICAL --ignore-unfixed \
  --exit-code 1 policy-assistant:0.1.0
```

`--ignore-unfixed` shows only problems that already have a fix [S3]. That keeps the list to things you can act on. `--exit-code 1` makes the CI step fail, so the image is never pushed. Trivy can also look for secrets and misconfigurations with `--scanners` [S3].

Each cloud registry can scan too:

| Cloud | Registry | Built-in scanning |
|---|---|---|
| AWS | Elastic Container Registry (ECR) | Basic scanning, or enhanced scanning with Amazon Inspector, on push or continuously [S4] |
| Google Cloud | Artifact Registry | Artifact Analysis scans new images when they are pushed, then keeps results current [S5] |
| Azure | Azure Container Registry (ACR) | Microsoft Defender for Cloud, with Defender Vulnerability Management [S6] |
| Oracle Cloud | OCI Container Registry (OCIR) | The Vulnerability Scanning service, when you add an image scanner to a repository [S7] |

Note the details. On Google Cloud, scanning starts when you enable the Artifact Analysis API [S5]. On OCI, scanning is off by default for a new repository [S7]. On Azure, newly pushed images are usually scanned within a few hours, not at once [S6]. So the registry scan is your second line. The first line is the CI scan before the push.

::: {.warn title="A scan finds known problems only"}
A clean scan does not mean a safe image. It means no *known* bug in the listed packages. Keep the image small, rebuild it often to get fixes, and run it as non-root with a read-only file system.
:::

## Registries on the four clouds

A **registry** stores images. You push to it from CI and the platform pulls from it. Each cloud uses its own address format:

| Cloud | Image address | Login from a laptop |
|---|---|---|
| AWS | `ACCOUNT.dkr.ecr.REGION.amazonaws.com/policy-assistant:0.1.0` [S8] | `aws ecr get-login-password` piped to `docker login` |
| Google Cloud | `LOCATION-docker.pkg.dev/PROJECT/REPO/policy-assistant:0.1.0` [S9] | `gcloud auth configure-docker LOCATION-docker.pkg.dev` [S9] |
| Azure | `myregistry.azurecr.io/policy-assistant:0.1.0` [S10] | `az acr login --name myregistry` [S10] |
| Oracle Cloud | `REGIONKEY.ocir.io/NAMESPACE/policy-assistant:0.1.0` | `docker login` with an auth token [S11] |

For OCI, the region key is short, for example `fra` for Frankfurt gives `fra.ocir.io` [S11]. Pushing and pulling needs an OCI auth token [S11].

In CI, never use a personal login. The pipeline gets a short-lived token from the cloud through its own identity (see the GitOps and CI/CD chapter).

Two registry settings to turn on everywhere:

- **Immutable tags.** Once `0.1.0` is pushed, nobody can push another image with the same tag. The fde-pilot-kit's own Terraform sets this for ECR.
- **Lifecycle rules.** Delete untagged and old images, or storage grows without limit.

## Size and cold start for model images

Our app is about the size of Python plus three libraries. Real AI services can be much larger. The size changes how fast a new copy starts. That start time is called **cold start**.

A rough calculation for a model inside the image:

| What is in the image | Rough size | Time to pull at 1 Gbit/s |
|---|---|---|
| Slim Python app, API model only | a few hundred MB | a few seconds |
| Plus a small embedding model | about 0.5 to 2 GB | about 4 to 16 seconds |
| Plus a 7B model in 16-bit numbers | 7 billion × 2 bytes ≈ 14 GB | about 2 minutes |

The last row is 14 GB × 8 bits per byte / 1 Gbit/s ≈ 112 seconds, before the model even loads into memory. These are calculations, not measurements. Real speed depends on the network, the registry and the disk.

What to do with this:

- **Keep model weights out of the code image** when they are large. Store them in object storage or a model registry, and load them at start, or mount them as a volume. Then a code change does not move 14 GB again.
- **Put the model in its own layer** if it must be in the image. A code change then reuses the cached model layer on nodes that already have it.
- **Keep warm copies.** Set a minimum number of running copies, so users rarely wait for a cold start.
- **Use readiness.** `/readyz` should say "ready" only after the model is loaded. Then no user is sent to a copy that is still loading.

::: example
A pilot for a customer support team used a local embedding model inside the image (invented). Each new copy took 90 seconds to become ready, so traffic spikes caused errors. The fix was a minimum of two warm copies and readiness tied to the model load. The errors stopped without a bigger machine.
:::

## Lab: Build and lint the policy assistant image

In this lab you write a small Dockerfile linter in Python. A **linter** reads a file and reports likely mistakes. You also run the app and its tests. Docker is optional: the steps that need it say so.

**1. Look at the lab files.**

```bash
ls handbook/labs/12f-containers handbook/labs/12f-containers/app
```

```text
handbook/labs/12f-containers:
Dockerfile
app
expected_output.txt
samples
solution.py
starter.py
test_12f_containers.py

handbook/labs/12f-containers/app:
main.py
requirements.txt
```

`samples/` holds three Dockerfiles with mistakes, for the linter. `.dockerignore` is there too, but `ls` hides files that start with a dot.

**2. Run the app on your machine.**

```bash
python3 -m uvicorn --app-dir handbook/labs/12f-containers/app \
  main:app --port 8080
```

```text
INFO:     Started server process [28549]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8080 (Press CTRL+C to quit)
```

The process number will be different for you. Leave it running and open a second terminal.

**3. Ask it a question.**

```bash
curl -s -X POST localhost:8080/ask \
  -H 'content-type: application/json' \
  -d '{"question":"How much annual leave do I get?"}' \
  | python3 -m json.tool
```

```text
{
    "answer": "Full-time staff get 20 days of annual leave a year.",
    "sources": [
        "HR-01"
    ],
    "model": "fake-policy-model-v1"
}
```

**4. Send a request that is too large.**

```bash
python3 -c "print('{\"question\": \"' + 'a'*5000 + '\"}')" > /tmp/big.json
curl -s -X POST localhost:8080/ask \
  -H 'content-type: application/json' --data @/tmp/big.json
```

```text
{"detail":"request body too large"}
```

The status code is 413. The model never saw the request. Stop the server with Ctrl+C.

**5. Run the tests on your starter.**

```bash
python3 -m pytest handbook/labs/12f-containers 2>&1 | tail -1
```

```text
10 failed, 6 passed in 0.30s
```

The six app tests pass already. The ten linter tests fail with a hint, for example `NotImplementedError: base: flag FROM images with :latest or no tag (DF001)`.

**6. Write the three TODO functions in `starter.py`.** They are `check_base_images` (rule DF001), `check_user` (DF002) and `check_secrets` (DF004). The other rules are done, so you can copy their style. Here is the worked answer for the secrets rule, if you get stuck:

```{.python include="labs/12f-containers/solution.py" region="secrets"}
```

**7. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/12f-containers 2>&1 | tail -1
```

```text
16 passed in 0.26s
```

**8. Lint the real Dockerfile and the bad sample.**

```bash
python3 handbook/labs/12f-containers/solution.py
```

```text
Dockerfile: 0 finding(s)
bad.Dockerfile: 7 finding(s)
  DF006 line 0: no HEALTHCHECK instruction
  DF001 line 2: base image 'python:latest' is not pinned to a version
  DF002 line 2: no USER: the container runs as root
  DF004 line 3: ENV OPENAI_API_KEY looks like a secret, use a secret mount
  DF004 line 4: ARG HF_TOKEN looks like a secret, use a secret mount
  DF005 line 5: apt install without rm -rf /var/lib/apt/lists/*
  DF003 line 6: ADD downloads a URL; use COPY or a checked download
```

Line 0 means "the whole file". When you give your own file paths, the script exits with code 1 on findings, so a CI step can use it.

**9. Optional, needs Docker: build and run the image.**

```bash
docker build -t policy-assistant:0.1.0 handbook/labs/12f-containers
docker run -d --name pa -p 8080:8080 policy-assistant:0.1.0
docker ps --filter name=pa --format '{{.Status}}'
curl -s localhost:8080/healthz
```

Expected shape of the output (Docker was not running while this book was written, so the build was not run here):

```text
=> => naming to docker.io/library/policy-assistant:0.1.0
Up 40 seconds (healthy)
{"status":"ok","version":"0.1.0"}
```

The build log has many more lines. The last ones name the image. `(healthy)` appears after the first `HEALTHCHECK` passes. Check the user with `docker exec pa id`. It should say `uid=10001`.

**10. Optional, needs Docker and Trivy: scan the image.**

```bash
trivy image --severity HIGH,CRITICAL --ignore-unfixed \
  --exit-code 1 policy-assistant:0.1.0
echo "exit code: $?"
```

Expected shape: a table of findings per package, or none, and `exit code: 0` when nothing HIGH or CRITICAL with a fix was found. Clean up with `docker rm -f pa`.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'fastapi'` in the container | The second stage did not get the installed packages | Check `COPY --from=build /install /usr/local` and the `--prefix` in the first stage |
| The container stays `(unhealthy)` | The app listens on 127.0.0.1, or on another port | Start uvicorn with `--host 0.0.0.0 --port 8080` |
| `Permission denied` when the app writes a file | It runs as user 10001 and the folder belongs to root | Write only to `/tmp` or a mounted volume. Use `--chown` on `COPY` |
| Every build reinstalls all packages | Code is copied before `requirements.txt` | Copy and install requirements first, code last |
| The image is 1.5 GB | Full base image, build tools and caches shipped | Slim base, multi-stage build, `pip install --no-cache-dir` |
| A key shows up in `docker history` | It was set with `ENV` or `ARG` | Remove it, rotate the key, rebuild. Use a secret mount or the platform's secrets |
| `curl` returns 422 | The JSON field name or length is wrong | Send `{"question": "..."}` with 3 to 500 characters |

## In the interview

::: say
"I build AI services with a slim, pinned base and a multi-stage build. The image runs as a non-root user, has a health check, and holds no secrets. Keys come from the platform's secret store at run time."
:::

::: say
"I scan in CI before the push and fail on high or critical issues that have a fix. The registry scan is a second line, because on some clouds it runs hours later."
:::

::: say
"Large model weights don't go into the code image. I load them from object storage or a volume, and I tie readiness to the model load. So a code change ships in seconds, and nobody gets a half-loaded copy."
:::

::: {.practice title="The 9 GB image"}
A customer's data team hands you a Dockerfile. The image is 9 GB, takes four minutes to start on Kubernetes, and runs as root. They want it in production next week. What do you change first?
:::

::: answer
First I look at what is inside, with `docker history`. Usually there are three causes: a full base image, build tools and caches, and model weights baked into the code image. I switch to a slim, pinned base and a multi-stage build, and add `--no-cache-dir`. I move the weights to object storage and load them at start, with readiness tied to the load. Then I add a non-root `USER`, a `.dockerignore` and a health check, and scan the result. I measure size and start time before and after, so the customer sees the gain in numbers.
:::

## Check yourself

1. Why is a key that you delete in a later `RUN` step still in the image?

::: answer
Each step makes a layer. The earlier layer still contains the file, and anyone who pulls the image can read it.
:::

2. What is the difference between a tag and a digest?

::: answer
A tag is a label that can be moved to another image. A digest is a hash of the content and always means the same image.
:::

3. Why should `/healthz` never call the model?

::: answer
A slow model would make the platform think the app is dead. It would restart all copies, and a slowdown would become an outage.
:::

4. What does `--exit-code 1` do in a Trivy step?

::: answer
Trivy exits with code 1 when it finds issues at the chosen severity, so the CI step fails and the image is not pushed.
:::

5. A 7B model in 16-bit numbers is inside the image. About how large is it, and what does that do to start time?

::: answer
About 7 billion × 2 bytes ≈ 14 GB. At 1 Gbit/s the pull alone takes about two minutes, before the model loads.
:::

## Sources

S1. Building best practices, Docker documentation. https://docs.docker.com/build/building/best-practices/ (read 24 Dec 2026)
S2. Dockerfile reference, Docker documentation. https://docs.docker.com/reference/dockerfile/ (read 24 Dec 2026)
S3. trivy image, Trivy CLI reference (v0.55 documentation), Aqua Security. https://trivy.dev/docs/v0.55/references/configuration/cli/trivy_image/ (read 24 Dec 2026)
S4. Scan images for software vulnerabilities in Amazon ECR, AWS documentation. https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html (read 24 Dec 2026)
S5. Container scanning overview, Artifact Analysis, Google Cloud documentation. https://docs.cloud.google.com/artifact-analysis/docs/container-scanning-overview (read 24 Dec 2026)
S6. Vulnerability assessments for Azure with Microsoft Defender Vulnerability Management, Microsoft Learn. https://learn.microsoft.com/en-us/azure/defender-for-cloud/agentless-vulnerability-assessment-azure (read 24 Dec 2026)
S7. Scanning Images for Vulnerabilities, OCI Container Registry documentation, Oracle. https://docs.oracle.com/iaas/Content/Registry/Tasks/registryscanningimagesforvulnerabilities.htm (read 24 Dec 2026)
S8. Amazon ECR private registry, AWS documentation. https://docs.aws.amazon.com/AmazonECR/latest/userguide/Registries.html (read 24 Dec 2026)
S9. Push and pull images, Artifact Registry, Google Cloud documentation. https://docs.cloud.google.com/artifact-registry/docs/docker/pushing-and-pulling (read 24 Dec 2026)
S10. Push your first image to your Azure container registry using the Docker CLI, Microsoft Learn. https://learn.microsoft.com/en-us/azure/container-registry/container-registry-get-started-docker-cli (read 24 Dec 2026)
S11. Preparing for Container Registry, OCI documentation, Oracle. https://docs.oracle.com/en-us/iaas/Content/Registry/Concepts/registryprerequisites.htm (read 24 Dec 2026)
