# Local Langfuse + OpenAI Agents POC

This repository runs a small support-triage agent and sends its traces to a
self-hosted Langfuse instance. The only UI you normally use is:

<http://localhost:3000>

PostgreSQL, ClickHouse, Redis, MinIO, and the Langfuse worker run privately as
Podman containers. You do **not** install those products on Windows.

## What the demo shows

- A multi-turn CLI built with the OpenAI Agents SDK
- Model-directed knowledge-base and ticket-priority tool calls
- One observed trace per support turn, grouped into one Langfuse session
- Prompts, responses, tools, errors, latency, tokens, and model/cost metadata
  when the SDK and model provide it
- Clean parent-span input/output without serializing internal Python agent or
  session objects
- Persistent local Langfuse data across normal container restarts

## What you must do

### 1. Check Podman resources

Keep Podman Desktop open and make sure its machine is running. The current
4-CPU/8.3-GB machine may run this low-volume POC, but memory will be tight.
Close other heavy workloads while testing. If services are repeatedly killed,
increase the Podman VM to 12 GB or more.

Ensure a Compose provider is installed:

```powershell
podman compose version
```

Podman's `compose` command is a wrapper around a Compose provider. If the
command reports that none is installed, install Compose from Podman Desktop's
CLI tools/settings screen.

### 2. Start Langfuse

From this repository:

```powershell
.\scripts\langfuse.ps1 Validate
.\scripts\langfuse.ps1 Start
.\scripts\langfuse.ps1 Status
```

The first run downloads several images and can take a few minutes. The helper
creates `.langfuse.env` containing random local infrastructure secrets. Both it
and the application `.env` file are ignored by Git.

Open <http://localhost:3000>. Create the first local account, organization, and
project. In the project's API-key settings, create/copy its public and secret
keys. These are credentials for your local instance, not paid cloud keys.

### 3. Configure the agent

Create your private application configuration:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and fill in:

```dotenv
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-5.6-sol
LANGFUSE_PUBLIC_KEY=your-local-public-key
LANGFUSE_SECRET_KEY=your-local-secret-key
LANGFUSE_BASE_URL=http://localhost:3000
```

Never paste secrets into chat or commit `.env`.

### 4. Install and run the Python app

Python 3.11 or newer is required:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest
python -m app
```

Suggested prompts:

```text
I cannot find our billing invoice. What should I do?
This blocks my whole team. What priority is it?
My API key may have leaked and all users are affected. Look up the guidance and classify it.
Please test the knowledge-base error using simulate-error.
```

After each prompt, open Langfuse and inspect its trace. Two prompts in the same
CLI process should share the session ID printed at startup.

## Managing Langfuse

```powershell
.\scripts\langfuse.ps1 Status
.\scripts\langfuse.ps1 Logs
.\scripts\langfuse.ps1 Restart
.\scripts\langfuse.ps1 Stop
```

`Stop` preserves database volumes. Do not run `podman compose down --volumes`
unless you intentionally want to permanently erase the local Langfuse data.

## Is self-hosted Langfuse truly free?

Langfuse describes its open-source, self-hosted core as free with unlimited
included usage. There is no vendor trace-generation quota for core OSS tracing.
The real limits and costs are:

- OpenAI model API charges
- Your computer's CPU, RAM, disk, and electricity
- Storage growth from retained traces and media
- Your own backups, upgrades, security, and operations
- Enterprise-only governance, access-control, and commercial support features

“Unlimited” means no Langfuse software ingestion allowance, not infinite local
capacity. Docker/Podman Compose is appropriate for this POC, not a highly
available production deployment.

## Troubleshooting

### `podman compose` has no provider

Install Compose from Podman Desktop, restart the terminal, and run:

```powershell
podman compose version
```

### A service is unhealthy or repeatedly restarts

Inspect logs:

```powershell
.\scripts\langfuse.ps1 Status
.\scripts\langfuse.ps1 Logs
```

The most likely local cause is insufficient VM memory. Increase Podman memory,
then use `Restart`. ClickHouse is generally the heaviest supporting service.

### Port already in use

The stack binds localhost ports 3000, 3030, 5432, 6379, 8123, 9000, 9090, and
9091. Stop the conflicting local program/container, then start again.

### Langfuse authentication fails

Confirm Langfuse is healthy, the keys are from the local project, and:

```dotenv
LANGFUSE_BASE_URL=http://localhost:3000
```

### No traces appear

Set `LANGFUSE_DEBUG=true` in `.env`, restart the CLI, run one prompt, and inspect
the terminal. The CLI explicitly flushes Langfuse after every turn and during
shutdown.

## References

- [Langfuse Docker Compose deployment](https://langfuse.com/self-hosting/deployment/docker-compose)
- [Langfuse self-hosted pricing](https://langfuse.com/pricing-self-host)
- [Langfuse OpenAI Agents integration](https://langfuse.com/integrations/frameworks/openai-agents)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
- [Podman Compose](https://docs.podman.io/en/latest/markdown/podman-compose.1.html)
