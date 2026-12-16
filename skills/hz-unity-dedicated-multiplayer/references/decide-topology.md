# Decide the Topology

Choose before changing code. The three shapes, from the player's side:

| Topology | Who runs the simulation | A player leaves | Typical Quest use |
|---|---|---|---|
| Listen server / host | One headset | The match ends or host migration runs | Small co-op, prototypes |
| Host through a relay | One headset; a relay forwards traffic | Same as above | Co-op behind strict NATs |
| Dedicated server | A headless server process | The match goes on | Competitive, physics-heavy, more than 4 players |

## Pick dedicated servers when

- The game is competitive: a host sees state first and can cheat.
- Physics or ball ownership matters (sports, shooters): host latency decides
  every contested moment.
- Matches have more than a few players, or spectators.
- Host migration exists in the code. It is the largest source of desync bugs
  in host games, and a dedicated server removes it entirely.
- Headsets run hot or on battery: a host headset does extra simulation and
  networking work every frame.

## Keep host/client when

- Sessions are private co-op among friends and ending when the host leaves is
  acceptable.
- There is no budget for servers that run while people play.

## Costs to plan for

- **A server per match** while it runs. Make servers stop themselves when the
  match ends or empties, and cap test deployments.
- **A second build target.** The Linux Dedicated Server build must keep
  compiling as the game changes; add it to CI.
- **Matchmaking or a server list.** Players need a way to reach a server:
  a matchmaker for Quick Match, group presence for invites, or both.

## What stays the same

Gameplay code that already runs on the authority (server or host) keeps
working. Netcode for GameObjects and Photon Fusion both run the same
`NetworkBehaviour` code on a dedicated server; only start-up, connection, and
host-only code change.

## Record the decision

Write down the topology, players per match, regions, and how players find a
server (matchmaker, invite, server list). The rest of the work follows from
those four answers.
