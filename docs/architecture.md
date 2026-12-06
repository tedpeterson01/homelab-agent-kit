# Architecture

Where the agent runs decides what it can see and what a bad prompt can reach. Pick a placement before you create credentials.

## Cloud VM or a machine on the LAN

**Cloud VM (default for this kit).** The agent runs off-site. The NAS stays on the LAN. They meet through Tailscale or another overlay, on one port. A mistake is limited to what that tailnet identity is allowed to open. Egress from the VM is a datacenter address.

**Machine on the LAN.** The agent runs next to the NAS. It can reach anything that host can route to, which is more than a status check needs. Choose this when a task has to use the home connection itself (see below), and bind status tools to localhost.

The NAS is not joined to the agent by publishing DSM on the public internet.

## When Tailscale helps

Use an overlay when all of these are true:

- DSM and SSH are not exposed on the public internet.
- The agent runs off-site and still needs one port: the NAS admin SSH port, or a local status HTTP port.
- You can put the agent and the NAS on the same tailnet and allow the agent's tag to reach that port only.

The overlay moves packets. It does not narrow an over-broad SSH user. ACLs should allow the agent tag to the status port and deny the rest of the LAN.

MagicDNS names and tailnet addresses belong in your tailnet config and in local environment variables. They do not belong in this repository.

Skip the overlay when the agent already runs on a LAN host you administer and you do not want a second identity. In that case do not publish the status port beyond localhost.

## When a residential IP matters

Some checks only mean something from the home connection:

- A remote-access or streaming test that treats datacenter addresses as hostile.
- An indexer or tracker that ties reputation to the home address.
- "Can a device on the LAN open the server," which is a LAN path, not an egress path.

Run those from a machine at home, or from a node that egresses through the home connection on purpose. A failure from the cloud VM is often just the datacenter address. Do not record the home public address in the repo or in an issue. Call it "the residential egress."

Browsing from the agent is off unless a specific check needs it. Status checks do not need a browser. When a site only behaves on a residential address, the pattern that held up is a browser container on the home network. See [lessons-learned.md](lessons-learned.md).

## Request flow

```
you, in chat
  -> agent
       -> skill: check the media stack
            -> tool: media_stack_status (read-only, no arguments)
            -> script: safe-compose-ps.sh (local docker, ssh, or a demo file)
       -> short reply: what failed, what changed, what to do next
  -> NAS, one Compose project
       source of truth; the agent does not keep a second inventory
```

The shipped tool stops after the read. For a later action that changes state:

1. Read status. Note which project and which service look wrong.
2. If the skill is read-only, report and stop.
3. If you asked for a restart, restart that one Compose service. Do not bring the project down to clear a single exited container.
4. Read status again. If it is still down, report the healthcheck line and stop. Do not loop restarts.

The agent does not discover hosts. Host, shell port, and project directory come from environment variables you set on the agent host: `NAS_HOST`, `NAS_SSH_PORT`, `MEDIA_COMPOSE_DIR`. Names and meanings are in [synology.md](synology.md) and [media-stack.md](media-stack.md).
