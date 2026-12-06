# Lessons learned

Gotchas from one Synology media lab, written so the next setup does not repeat them. Each note is a symptom, the cause, and the rule that followed.

Hostnames, addresses, tailnet node names, email addresses, and account names are left out on purpose. Ports and hardware sizes below are the ones that actually mattered. Yours go in environment variables, not in a fork of this file.

## Port 22 accepted the key and then refused a shell

**Symptom.** SSH from an agent authenticated, then every command failed or the session dropped. `docker` and `synopkg` never ran. This kept happening until the port split was written down.

**Cause.** On DSM, port 22 was SFTP-only. The real shell listened on port 2222, and only a dedicated user was allowed to use it. The admin account was not that user.

**Fix.** Set `NAS_SSH_PORT` to the shell port (here, 2222) and `NAS_SSH_USER` to that dedicated user. Confirm with a manual `ssh -p` from a trusted machine before an agent uses it. Do not open a root shell on 22 to make the SFTP listener "work."

## The DS920+ runs with more RAM than Synology lists

**Symptom.** Plex plus the arr stack is tight, or gets OOM-killed, on a box people treat as an 8 GB appliance.

**Cause.** Synology's published maximum for the DS920+ is 8 GB. This unit has 4 GB soldered and a 16 GB stick, 20 GB total, and it runs the lab that way.

**Fix.** Treat 20 GB as an unsupported upgrade that is common on this model, not as a supported spec. It is one machine's result, not a promise about every board revision. Keep container memory limits anyway. Do not expect Synology to support a fault that only shows up with the extra stick.

## A residential-IP browser froze because tabs leaked

**Symptom.** A containerized remote Chromium desktop, used as a browser that egresses from home, froze after unattended runs.

**Cause.** Automation opened tabs and did not close them. The container memory limit was 5 GB, which was not enough once the tabs piled up.

**Fix.** Every automation closes the tabs it opens. Run a tab reaper that keeps only a handful of tabs. Raising that container's memory limit from 5 GB to 6 GiB stopped the freezes. Do both. A higher limit hides the leak if the reaper is skipped.

## Some sites only behave from the home address

**Symptom.** Retail and sign-in sites block the session, or flag it, when the browser runs on a cloud VM.

**Cause.** Those sites treat data-center addresses as hostile. The cloud VM's egress is one of those addresses.

**Fix.** Route that browsing through the browser container on the home network, so the egress address is the residential one. Act like a person using the site: start from the homepage, keep a normal pace, and do not rapid-retry a failure. If a puzzle or challenge appears, stop and hand the session to a person. Status checks and stack restarts do not need this browser. See [architecture.md](architecture.md).

## The Docker socket proxy died and the tools went quiet

**Symptom.** Homelab MCP tools failed with empty results or connection errors. The transcript did not say which process had died.

**Cause.** The MCP server reached Docker through a socket proxy. When either the proxy or the MCP server process died, the tools failed without a clear health line.

**Fix.** Health-check both the MCP server and the socket proxy, not only the media stack. When one is down, restart it and record why it crashed (exit code, OOM, bad config) before calling the lab healthy. A green `compose ps` on the media project does not mean the agent path is up. The check in this repo does not restart the proxy. It only reads the media project.

## The arr apps needed to be one Compose project

**Symptom.** A restart or a health check hit a random subset of containers, or missed one of Radarr, Sonarr, Prowlarr, and SABnzbd.

**Cause.** The apps were not one Compose project, so there was no single name to target.

**Fix.** Run them as one Compose project with Plex. Health checks and any later restart name that project and one service inside it. See [media-stack.md](media-stack.md).

## Plex showed no trailers

**Symptom.** Movies have no trailers, or a trailer never appears on the movie screen. The Plex container is up.

**Cause.** "Find extras" was off for the Movies library. Trailers are an extras setting, not a separate container.

**Fix.** Turn on "Find extras" for the Movies library. Trailers then show up per movie. Do not restart the stack to fix this.

## Nest in Home Assistant dropped weekly, and kiosks showed a black live view

**Symptom.** The Nest doorbell integration in Home Assistant needs a fresh login every week. A wall kiosk that should show the door shows a black live view.

**Cause.** Google's Device Access Console charges a one-time $5 fee to create the project. While the OAuth app stays in Testing, refresh tokens expire after about 7 days. Older kiosk browsers cannot play Nest's WebRTC live video.

**Fix.** Pay the one-time Device Access fee and publish the OAuth app to Production so tokens keep working. On browsers that cannot play the WebRTC stream, show the last ring time and the last motion time instead of a live video. Do not put the OAuth client secret in this repo or in chat.

## Tailscale fills up with machines that are long gone

**Symptom.** The tailnet admin page lists machines that have been offline for a long time. It gets harder to see which node is actually the NAS, and old names linger in ACL reviews.

**Cause.** Reinstalled and retired devices leave nodes behind. Tailscale does not drop them on its own.

**Fix.** Prune offline stale nodes on a schedule. Keep node names in the tailnet admin and in local env vars. Do not add them to this repo.

## Off-site backup is Hyper Backup to Backblaze B2

**Symptom.** A bad upgrade or a full volume turns into "tell the agent to fix backups," and the only off-site copy is what would get retargeted or deleted.

**Cause.** Hyper Backup sending to Backblaze B2 is the off-site layer. Changing the job is destructive. The agent is not a backup product.

**Fix.** The agent may read whether the last job succeeded and when it finished, if that status is exposed as a read-only field. It does not start, retarget, or delete Hyper Backup tasks. The health check in this repo does not read backup status yet. If you add that later, keep it read-only.

## A password-manager CLI on a headless box blamed the keyring

**Symptom.** The CLI exits immediately with a cryptic keyring or secret-service error. The account password is fine. Unlocking the same vault on a desktop works.

**Cause.** The process was attached to a D-Bus session that has no keyring. A headless box often has no graphical session, so the daemon the CLI expects is not on that bus. The OAuth sign-in also failed, because nothing on the box was registered to catch the custom URL scheme the provider redirects to.

**Fix.** Wrap the CLI so it joins the session that actually has a keyring. Export `XDG_RUNTIME_DIR` and `DBUS_SESSION_BUS_ADDRESS` from that session before exec. On a headless box, install a handler for the provider's URL scheme, or finish the OAuth login on a machine that has a browser and copy only the resulting token into the wrapper's environment. Do not print the vault password, the callback URL, or the token into chat.

## Codes and passwords were going into the transcript

**Symptom.** A one-time code or a password shows up in the agent chat, and later in a bug report or a shared session.

**Cause.** Chat was used as the channel that carries the secret. Transcripts are logs.

**Fix.** Never paste codes or passwords into chat. Hand them over through a masked secret input, or through a file on the operator's own desktop that is gitignored and is not echoed back. Scope every API token to the one job it is for. Details and the recovery-mail rule are in [../SECURITY.md](../SECURITY.md).

## A day-old domain and a mail trial do not deliver

**Symptom.** Outgoing mail sits queued for hours. The first messages from a day-old domain land in Gmail's spam. A service's verification code never appears in the inbox you are watching. After a nameserver change, some machines still resolve the old records for hours.

**Cause.** A new mail-provider trial can hold outgoing mail until the account is paid, and the hold lifts when you pay. A day-old domain has no reputation, so Gmail spam-folders those first messages. Incoming service mail can land in the provider's own spam folder. Public resolvers cache the previous records for the TTL they already learned, which is often hours, so a correct zone still looks wrong from the outside.

**Fix.** Pay the provider before anything depends on outbound mail. Check the provider spam folder for incoming codes. After a nameserver change, wait out resolver caches before rewriting the zone to "fix" it. An agent can be the account-recovery mailbox by reading a forwarding alias: it may report that a message arrived, with the timestamp and the sender, and it must not print the code, the reset link, or the raw message into chat.
