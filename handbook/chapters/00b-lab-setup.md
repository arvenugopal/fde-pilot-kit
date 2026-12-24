# Set up your laptop for the labs

After this chapter your laptop can run every lab in this edition. You install Python, git and the lab packages, then run your first test. If you want more, you also add a local model with Ollama, Terraform, a container tool and a small Kubernetes cluster.

::: {.added title="Start here"}
**In plain words:** We install a few free tools, one at a time, and check each one with a command. Then we build a tiny model client that works without any model installed.

**Time:** about 30 minutes reading, 30 to 60 minutes setup and lab.

**You need:** A Mac, a Windows 10 or 11 PC, or a Linux PC, with internet and admin rights.

**Lab:** `handbook/labs/00b-lab-setup/`
:::

## The idea

Most beginners do not fail on the hard ideas. They fail on setup. A wrong Python, a missing package or a command run in the wrong folder can stop you for an evening. This chapter removes that risk before you start.

An FDE does the same work on day one at a customer. You get a laptop, a network and some access. Before you write any AI code, you check your tools, your versions and your access. A short checklist saves days later. Customers also notice when your setup is clean and repeatable.

We keep the setup small. Only three tools are **required**: Python, git and pip.

- **Python** is the language of the labs.
- **git** downloads the code and tracks your changes.
- **pip** installs Python packages, like `numpy` and `pytest`.

Everything else is **optional**. You need it only for some chapters.

| Tool | Needed for | Required? |
|---|---|---|
| Python 3.12 or newer | Every lab | Yes |
| git | Getting the code | Yes |
| pip and a virtual environment | The lab packages | Yes |
| Ollama and a small model | Trying a real model instead of the fake one | No |
| Terraform | The Four clouds part | No |
| Docker or Podman | The DevOps part and the production tracks | No |
| kind and kubectl | The Kubernetes labs | No |

The labs say they need Python 3.10 or newer. We install 3.12 or newer, so you are safe for a few years.

::: key
Install one tool, then check it with its version command. Do not install five tools and test at the end. When something breaks, you then know which step broke it.
:::

## Choose your path: Mac, Windows or Linux

Pick the section for your computer. Then everyone continues at "Get the code".

| Your computer | What we use | Why |
|---|---|---|
| Mac (Intel or Apple silicon) | Homebrew | One command installs most tools |
| Windows 10 or 11 | WSL2 with Ubuntu | You get a real Linux inside Windows, so every command in this book works |
| Linux (Ubuntu or Debian) | apt | The tools are in the normal package lists |

**WSL2** means Windows Subsystem for Linux, version 2. It runs a real Linux system next to Windows. We use it because the labs and most cloud tools assume Linux or Mac commands.

## Mac: Homebrew

**Homebrew** is a package manager for macOS. A **package manager** downloads and installs programs for you, and updates them later.

1. Open the Terminal app. Paste the install command from the Homebrew home page [S1]:

```bash
/bin/bash -c "$(curl -fsSL \
  https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

The installer asks for your Mac password. It may also install Apple's command line tools. At the end it prints "Next steps". On Apple silicon these lines add Homebrew to your PATH. Copy and run them. The **PATH** is the list of folders where your terminal looks for programs.

2. Check that Homebrew works:

```bash
brew --version
```

You should see a line that starts with `Homebrew` and a version number.

3. Install Python 3.12 and git [S2] [S3]:

```bash
brew install python@3.12 git
```

4. Check both. Homebrew names this Python `python3.12`:

```bash
python3.12 --version
git --version
```

You should see `Python 3.12.` and a patch number, then `git version 2.` and more numbers. On the day we checked, Homebrew offered Python 3.12.16 and git 2.98.0 [S2] [S3]. Newer numbers are fine.

On a Mac, use `python3.12` when you create the virtual environment below. After you activate it, plain `python` and `python3` point to the right version.

## Windows: WSL2 with Ubuntu

You need Windows 10 version 2004 or newer (build 19041 or newer), or Windows 11 [S4].

1. Right-click PowerShell and choose "Run as administrator". Then run:

```bash
wsl --install
```

This installs WSL and Ubuntu, which is the default Linux for WSL [S4]. Restart the computer when it asks.

2. After the restart, open "Ubuntu" from the Start menu. The first time, it asks you for a new Linux user name and password. These are only for Linux. They do not need to match your Windows login.

3. From now on, type every command of this book in the Ubuntu window, not in PowerShell. Continue with the Linux section below.

::: mistake
Many Windows users run the lab commands in PowerShell. Then `LAB=solution python3 -m pytest ...` fails, because PowerShell sets variables in another way. Use the Ubuntu window for everything.
:::

## Linux: Ubuntu or Debian with apt

These steps work on Ubuntu, on Debian and inside WSL2. Ubuntu 24.04 ships Python 3.12 as its normal `python3` [S5].

1. Update the package lists and install the tools:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

`sudo` runs a command as the administrator. It asks for your Linux password. `python3-venv` adds the module that makes virtual environments [S5].

2. Check the versions:

```bash
python3 --version
git --version
```

On the Ubuntu 24.04 machine we used for this book, the output was:

```text
Python 3.13.18
git version 2.43.0
```

That machine had a newer Python added by hand. A fresh Ubuntu 24.04 shows `Python 3.12.3` [S5]. Both are fine for the labs.

## Get the code and make a virtual environment

Everyone continues here. On a Mac, write `python3.12` where we write `python3` in step 3.

1. Download the code with git. This makes a folder called `fde-pilot-kit` in the folder you are in:

```bash
git clone https://github.com/arvenugopal/fde-pilot-kit
```

```text
Cloning into 'fde-pilot-kit'...
```

2. Go into the folder. Every later command runs from here:

```bash
cd fde-pilot-kit
```

3. Make a **virtual environment**. This is a private folder of Python packages for one project. It keeps the lab packages away from the Python that your system uses [S6]:

```bash
python3 -m venv .venv
```

This prints nothing when it works.

4. Activate it. You do this once in each new terminal window [S6]:

```bash
source .venv/bin/activate
which python
```

```text
/tmp/learner/fde-pilot-kit/.venv/bin/python
```

Your path starts with your own folder, not `/tmp/learner`. The important part is the end: `.venv/bin/python`. Your prompt also shows `(.venv)` at the start.

5. See what pip will install. The `--dry-run` flag changes nothing:

```bash
pip install --dry-run -r handbook/requirements.txt
```

```text
Would install Jinja2-3.1.6 MarkupSafe-3.0.4 PyYAML-6.0.5 Pygments-2.21 ...
```

The list is long. It holds `numpy`, `pytest`, `pyyaml`, `fastapi`, `httpx`, `uvicorn`, `jinja2` and the packages they need. Your version numbers may be newer.

6. Install for real:

```bash
pip install -r handbook/requirements.txt
```

It downloads a few dozen MB. The last line starts with `Successfully installed`.

7. Run your first lab test, with the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/00b-lab-setup
```

```text
......... [100%]
9 passed in 0.02s
```

If you see `9 passed`, your laptop is ready for every required lab.

::: warn
Never run `pip install` with `sudo`, and do not add `--break-system-packages`. Both change the Python that your system needs. If pip says the environment is "externally managed", you forgot to activate the virtual environment [S7].
:::

## Optional: Ollama for a real local model

**Ollama** runs small open models on your own computer. No account or API key is needed. The labs use a fake model by default. With Ollama you can compare the fake model with a real one.

The model we use, `llama3.2:1b`, is a download of about 1.3 GB [S10]. So its weights fit easily in the memory of a normal laptop. Bigger models need more memory. The quantization chapter shows how to calculate it.

1. Install it. On Linux and inside WSL2, use the install script from the download page [S8]:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

On a Mac, the download page offers the same script and an app to download [S9]. On Windows outside WSL, the download page has an installer.

2. Download a small model. `llama3.2:1b` is about 1.3 GB [S10]:

```bash
ollama pull llama3.2:1b
```

3. Test the API with curl. Ollama listens on port 11434 of your own computer. `"stream": false` asks for one complete reply instead of many small pieces [S11]:

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "llama3.2:1b",
  "messages": [{"role": "user", "content": "Say hello in five words."}],
  "stream": false
}'
```

The reply is one JSON object. Its shape, from the Ollama API docs, is below [S11]. Your text, times and counts will differ:

```text
{
  "model": "llama3.2:1b",
  "created_at": "...",
  "message": {"role": "assistant", "content": "..."},
  "done": true,
  "done_reason": "stop",
  "total_duration": 174560334,
  "prompt_eval_count": 11,
  "eval_count": 18
}
```

The answer is in `message.content`. The durations are in nanoseconds [S11]. The lab below reads exactly this field.

## Optional: Terraform

**Terraform** describes cloud resources in text files and shows a plan of what it would create. The cloud labs use it, but they never create anything. The install page listed version 1.17.3 when we checked [S12].

On a Mac:

```bash
brew tap hashicorp/tap
brew install hashicorp/tap/terraform
```

On Ubuntu or WSL2, add HashiCorp's package list first. These lines follow the official page, split to fit the page width [S12]:

```bash
KEYRING=/usr/share/keyrings/hashicorp-archive-keyring.gpg
wget -O - https://apt.releases.hashicorp.com/gpg \
  | sudo gpg --dearmor -o "$KEYRING"
echo "deb [arch=$(dpkg --print-architecture) signed-by=$KEYRING] \
https://apt.releases.hashicorp.com $(lsb_release -cs) main" \
  | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install -y terraform
```

Check it:

```bash
terraform version
```

The first line shows `Terraform v1.` and the rest of the number.

## Optional: Docker or Podman

A **container** packs a program with everything it needs, so it runs the same on every machine. **Docker** and **Podman** both build and run containers. You need one of them for the DevOps labs and for kind below.

| Option | Where | How |
|---|---|---|
| Docker Desktop | Mac, Windows (uses WSL 2), Linux | Download the app from Docker [S13] |
| Docker Engine | Ubuntu or WSL2 | The convenience script below [S14] |
| Podman | Mac or Linux | Homebrew or apt [S15] |

Docker Engine on Ubuntu with the convenience script [S14]:

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo docker run hello-world
```

The last command downloads a tiny test image. It prints a message that starts with `Hello from Docker!`.

Podman on a Mac with Homebrew [S15]. On a Mac, Podman runs inside a small Linux machine, so you create and start it once:

```bash
brew install podman
podman machine init
podman machine start
```

Podman on Ubuntu [S15]:

```bash
sudo apt-get update
sudo apt-get -y install podman
```

::: warn
Docker Desktop is free for personal use, education and small businesses. Docker defines a small business as fewer than 250 employees and less than 10 million US dollars of yearly revenue. Larger organisations and government bodies need a paid subscription [S19]. At a customer, ask which container tool they allow before you install one.
:::

## Optional: kind and kubectl

**Kubernetes** runs containers on many machines and restarts them when they fail. **kind** (Kubernetes in Docker) runs a small Kubernetes cluster inside containers on your laptop. **kubectl** is the command that talks to any Kubernetes cluster. kind needs Docker or Podman running.

On a Mac [S16] [S18]:

```bash
brew install kind kubectl
```

On Linux or WSL2 with an x86-64 processor, download both programs. kind was at version 0.33.0 when we checked [S16]. For an ARM processor, the pages give `arm64` links instead [S16] [S17]:

```bash
curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind
KVER=$(curl -L -s https://dl.k8s.io/release/stable.txt)
curl -LO "https://dl.k8s.io/release/$KVER/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
```

Check both, then make and delete a test cluster [S16] [S17]:

```bash
kind version
kubectl version --client
kind create cluster
kubectl get nodes
kind delete cluster
```

`kubectl get nodes` should list one node called `kind-control-plane` with the status `Ready`. Delete the cluster when you finish, because it uses memory.

## Coming back the next day

Setup is done once. Each new day takes only two commands. Open a terminal, go to the folder and activate the virtual environment:

```bash
cd fde-pilot-kit
source .venv/bin/activate
```

You know it worked when your prompt starts with `(.venv)`. When you finish, type `deactivate` to leave it. Nothing is lost. The packages stay in the `.venv` folder for next time.

Sometimes a virtual environment breaks. Maybe you installed the wrong package, or you upgraded Python. Do not try to repair it. Delete it and build it again. It takes a minute:

```bash
deactivate
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r handbook/requirements.txt
```

This works because the file `handbook/requirements.txt` lists everything the labs need. That file is the real setup. The `.venv` folder is only a copy that you can throw away. Customers like this idea, because their own build servers can rebuild the same environment from the same file.

Keep an eye on disk space if you use Ollama. Each model is a separate download, and a few models fill several GB quickly. `ollama list` shows what you have, and `ollama rm` followed by a model name removes one.

### On a company laptop

A laptop from an employer or a customer is often locked down. Three things commonly differ:

- **No admin rights.** You may not be allowed to install Homebrew, WSL or Docker yourself. Ask the IT team early, and ask which tools are already approved.
- **A proxy server.** Company networks often send all web traffic through a proxy. Then `git clone` and `pip install` fail until you set the proxy address. The IT team gives you that address.
- **An internal package mirror.** Some companies block the public package index and run their own copy. pip then needs the mirror's address.

Write down every step that worked, with the exact commands. The next engineer on the project will thank you. On an FDE project, that note often becomes part of the handover pack.

## Lab: a tiny model client

This lab builds the small client that later labs copy. It has three parts:

- **`FakeModel`**, a pretend model. It always gives the same answer for the same input, so tests can check it.
- **`build_ollama_request`** and **`parse_ollama_response`**, which build and read the JSON that Ollama uses.
- **`ask`**, which uses the fake model, unless you set `OLLAMA_MODEL`.

A **deterministic** program gives the same output for the same input, every time. Tests need this. A real model can word the same answer in a new way each time, so a test cannot compare its text exactly.

1. Run the worked answer. It uses the fake model:

```bash
python3 handbook/labs/00b-lab-setup/solution.py
```

```text
Model: FakeModel
Q: How many days of annual leave do staff get?
A: Staff get 14 days of paid annual leave.
Q: When does the office open?
A: The office opens at 8.30 in the morning.
Q: Who won the football match?
A: I don't know
```

The context is three invented sentences of an HR policy. The fake model found the right sentence for the first two questions. For the third, no sentence shared a word with the question, so it said "I don't know". This is the behaviour that we want from real models too.

2. Run the tests on your starter file:

```bash
python3 -m pytest handbook/labs/00b-lab-setup
```

```text
E   NotImplementedError: TODO answer: pick the sentence with most shared words
...
8 failed, 1 passed in 0.05s
```

One test already passes. It checks that `ask` uses a model that you pass in. That code is not a TODO.

3. Open `handbook/labs/00b-lab-setup/starter.py` and write `FakeModel.answer`. It scores each sentence by the words it shares with the question. The helper `words` removes small words like "the" and "how", so they do not count. Here is the worked answer:

```{.python include="labs/00b-lab-setup/solution.py" region="fake"}
```

Look at the comparison `score > best_score`. It is strict, so on a tie the first sentence wins. Without that rule, the answer could change when someone reorders the context.

4. Write `build_ollama_request` and `parse_ollama_response`. The request asks for one reply, not a stream, and sets the temperature to 0. **Temperature** controls how random the model's word choice is. At 0 it picks the most likely words, which makes answers more repeatable:

```{.python include="labs/00b-lab-setup/solution.py" region="ollama"}
```

The parser fails loudly when Ollama sends an error, instead of returning nothing. A silent empty answer is much harder to debug.

5. Run your tests again until all nine pass. Then check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/00b-lab-setup
```

```text
......... [100%]
9 passed in 0.02s
```

6. Optional, if Ollama runs: ask the same questions to a real model. This step is not part of the tests:

```bash
OLLAMA_MODEL=llama3.2:1b python3 handbook/labs/00b-lab-setup/solution.py
```

Compare the three answers with the fake model's answers. Did the real model say "I don't know" for the football question? Small models often guess instead. That is your first evaluation, and the Evaluation chapter builds on it.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `error: externally-managed-environment` | You ran pip outside the virtual environment, on a system Python that the OS manages [S7] | Run `source .venv/bin/activate`, then pip again |
| `No module named pytest` | The virtual environment is active, but the packages are not installed in it | Run `pip install -r handbook/requirements.txt` |
| `ERROR: file or directory not found: handbook/labs/00b-lab-setup` | You are not in the `fde-pilot-kit` folder | Run `cd fde-pilot-kit` first |
| `urllib.error.URLError: <urlopen error [Errno 111] Connection refused>` | `OLLAMA_MODEL` is set, but Ollama is not running | Start the Ollama app or run `ollama serve`, or unset the variable with `unset OLLAMA_MODEL` |
| `ValueError: Ollama error: model ... not found` | The model name is wrong, or you did not pull it | Run `ollama pull llama3.2:1b` and use the exact name |
| `wsl --install` says virtualization is off | Virtualization is turned off in the PC's firmware settings | Turn on virtualization in the BIOS or UEFI menu, then try again |
| `python3.12: command not found` on a Mac | Homebrew is not on your PATH yet | Run the "Next steps" lines that the Homebrew installer printed, then open a new terminal |
| `permission denied` from Docker on Linux | Your user may not use Docker without `sudo` | Use `sudo docker ...`, or follow Docker's post-install steps |

The `Connection refused` line is real. We saw it when we set `OLLAMA_MODEL` on a machine without Ollama.

## In the interview

Setup questions sound simple. They test whether you can work in a customer's locked-down environment.

::: say
"On day one I check versions and access before I write code. I keep a short setup script, so the customer's team can rebuild my environment without me."
:::

::: say
"I always build a fake model first. It makes the tests deterministic and lets me work before the customer's model access is approved."
:::

::: say
"I use a virtual environment for each project. It keeps my packages away from the system Python, and the requirements file pins what the project needs."
:::

::: {.practice title="The laptop has no internet"}
You arrive at a bank. Your laptop may not reach the internet, only an internal package mirror. How do you set up the labs, and what do you ask for?
:::

::: answer
I ask for three things: the address of the internal Python package mirror, the approved Python version, and the approved git server. I point pip at the mirror with its index URL setting, and I install from the same requirements file. Models are the harder part. A bank may not allow downloads from Ollama's site, so I keep the fake model for development. In parallel I ask which approved model endpoint we may use, and who owns the approval. I write all of this in the setup notes, so the next person has an easier first day.
:::

## Check yourself

1. Which three tools are required for every lab?

::: answer
Python (3.10 or newer, we install 3.12 or newer), git and pip.
:::

2. Why do we use a virtual environment?

::: answer
It keeps the lab packages in a private folder for this project. The system Python stays untouched, and we can delete and rebuild the environment at any time.
:::

3. On Windows, where do you type the lab commands?

::: answer
In the Ubuntu window of WSL2, not in PowerShell. PowerShell does not understand forms like `LAB=solution python3 ...`.
:::

4. Why does `FakeModel` keep the first sentence on a tie?

::: answer
So that its answer is deterministic. The same question and context always give the same answer, so a test can check the exact text.
:::

5. What does `"stream": false` change in an Ollama request?

::: answer
Ollama returns one complete JSON reply instead of many small pieces. The answer text is then in `message.content`.
:::

6. You want to use Docker Desktop at a bank with 3,000 staff. What do you check first?

::: answer
The licence. Docker Desktop needs a paid subscription for larger organisations, so I ask the bank which container tool they allow and pay for. Podman or Docker Engine on Linux may be the approved choice.
:::

## Sources

S1. Homebrew, the missing package manager for macOS, home page. https://brew.sh/ (read 24 Dec 2026)
S2. python@3.12 formula, Homebrew Formulae. https://formulae.brew.sh/formula/python@3.12 (read 24 Dec 2026)
S3. git formula, Homebrew Formulae. https://formulae.brew.sh/formula/git (read 24 Dec 2026)
S4. How to install Linux on Windows with WSL, Microsoft Learn. https://learn.microsoft.com/en-us/windows/wsl/install (read 24 Dec 2026)
S5. Package python3 in Ubuntu noble (24.04), Ubuntu Packages. https://packages.ubuntu.com/noble/python3 (read 24 Dec 2026)
S6. venv: creation of virtual environments, Python documentation. https://docs.python.org/3/library/venv.html (read 24 Dec 2026)
S7. Externally managed environments, Python Packaging User Guide. https://packaging.python.org/en/latest/specifications/externally-managed-environments/ (read 24 Dec 2026)
S8. Download Ollama on Linux, Ollama. https://ollama.com/download/linux (read 24 Dec 2026)
S9. Download Ollama on macOS, Ollama. https://ollama.com/download/mac (read 24 Dec 2026)
S10. llama3.2 model page, Ollama library. https://ollama.com/library/llama3.2 (read 24 Dec 2026)
S11. Generate a chat message, Ollama API documentation. https://docs.ollama.com/api/chat (read 24 Dec 2026)
S12. Install Terraform, HashiCorp Developer. https://developer.hashicorp.com/terraform/install (read 24 Dec 2026)
S13. Docker Desktop, Docker Docs. https://docs.docker.com/desktop/ (read 24 Dec 2026)
S14. Install Docker Engine on Ubuntu, Docker Docs. https://docs.docker.com/engine/install/ubuntu/ (read 24 Dec 2026)
S15. Podman installation instructions, Podman. https://podman.io/docs/installation (read 24 Dec 2026)
S16. kind quick start, Kubernetes SIGs. https://kind.sigs.k8s.io/docs/user/quick-start/ (read 24 Dec 2026)
S17. Install and set up kubectl on Linux, Kubernetes documentation. https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/ (read 24 Dec 2026)
S18. Install and set up kubectl on macOS, Kubernetes documentation. https://kubernetes.io/docs/tasks/tools/install-kubectl-macos/ (read 24 Dec 2026)
S19. Docker Desktop license agreement, Docker Docs. https://docs.docker.com/subscription/desktop-license/ (read 24 Dec 2026)
