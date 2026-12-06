# Security

This repository is documentation and stubs. It stays safe to publish only if that remains true. The notes below are about what happens when you point an agent at a real home lab using these patterns.

## Threat model

### Agent compromise

An agent session is not a trust boundary. Prompt injection can arrive from a page the agent fetches, a log line, a filename on the NAS, or a chat message. Whatever the agent can call, the injection can call.

Plan for these outcomes:

- A read of anything the credential can read: container environment, download history, library paths, mail.
- A restart or stop of containers the credential can control.
- A copy of that data into the chat transcript, which the agent host then stores.

Assumptions this project is built around:

- Status tools are read-only. Restart is a different action, invoked by name, with a different credential if you can split them.
- There is no remote root shell in the default setup. If you add SSH later, use a dedicated user whose command list is short: `docker compose ps` and `docker compose restart` of one project. A general shell is a different, wider grant.
- The Docker socket is not mounted into the agent. A mounted docker.sock is root on the host that owns it.
- The agent's tailnet identity can open the NAS status port. It cannot route to the rest of the LAN unless you have a written reason.

### Token scope

Credentials are supplied at runtime, through environment variables on the machine that runs the agent. See the names in [mcp/README.md](mcp/README.md). The values are not committed.

- One token, one job. A status token cannot restart. A restart token cannot read arbitrary files.
- Tokens expire. Hours, not "until I remember to rotate."
- A DSM session, a Plex token, an indexer key, and an SSH key are different secrets. Do not reuse one of them for the others.
- If a tool you want does not exist yet, the fallback is to stop. It is not to paste an admin password into the chat.

### Never put passwords in chat

Transcripts are logs. They become world-readable as soon as you file a bug, share a session, or publish a trace.

Do not paste any of these into chat:

- DSM, Plex, indexer, or Usenet passwords
- SSH private keys or Tailscale auth keys
- one-time codes, recovery codes, or backup codes
- `docker inspect` or `docker compose config` output (both expand environment)
- Hyper Backup destination credentials

Refer to a secret by its variable name (`NAS_SSH_KEY_PATH`, `PLEX_TOKEN`). Set the value in a local secret store or a gitignored `.env`.

### Recovery-mail pattern

Appliances send password-reset and 2FA mail somewhere. A workable pattern is a dedicated mailbox the agent can read as a backup channel, used only when you are locked out and you have explicitly started a recovery task.

- The mailbox is for that channel. Filter it to the appliance's notification sender. It is not the agent's general inbox.
- The agent may report that a reset message arrived, plus the timestamp and the sender. It does not print the one-time code, the reset link, or the recovery code into the chat.
- The code stays in the mailbox. You open the message yourself. A local script on your machine may copy the code into a prompt that never enters the model transcript.
- When recovery is finished, revoke the mailbox token or rotate the app password. A standing "read all mail" grant does not stay on the agent.
- Do not forward the raw message into chat so the agent can finish the login.

### Strip secrets before publishing

Before you open a pull request, paste a log into a gist, or push a fork:

- Run a redaction pass over anything you captured. The planned helper is `scripts/redact-logs.sh`, described in [scripts/README.md](scripts/README.md). Until it exists, redact by hand.
- Do not force-add `.env`, `*.pem`, private keys, or anything under `secrets/`. Those paths are gitignored on purpose.
- Search the diff for your tailnet name, LAN prefix, NAS hostname, and email domain. Issues and docs in this project use placeholders (`nas.example`, a tailnet address written as a pattern, `user@example.com`). Yours should too.
- Treat `docker inspect` and `compose config` as secret-bearing. Do not paste them.

If a secret already landed in git history, rotate it first. Rewriting the commit does not pull the value back from machines that already fetched it.

## Reporting a problem

This is an early stub repository. Report documentation issues in the project tracker. Leave live credentials out of the report. Name the variable, not the value.
