# sys_tailscale

Installs Tailscale and logs the node in to your tailnet. The role wraps the `machine` role of the `artis3n.tailscale` collection and adds three things around it.

- A node that is logged in does not run `tailscale up` again. The wrapped role runs it whenever tags, arguments or the key change, and a tag change there can log the node out. Set `sys_tailscale_up_on_change_enabled` if you want that behaviour back.
- The package upgrade survives a connection that runs over the tailnet. With `sys_tailscale_upgrade_enabled` the role upgrades the package in the background, reconnects and then waits for the result.
- A tailscaled drop-in can switch off port and socket forwarding for Tailscale SSH.
- When the tailnet uses Tailnet Lock, the first reachable signing node in `sys_tailscale_lock_signers` signs the node key, and a node that stays locked out fails the run.

## Requirements

Runs on Ubuntu 24.04 and 26.04 and on Arch Linux. Needs the `artis3n.tailscale` collection.

On Ubuntu the package comes from the Tailscale apt repository that the wrapped role adds. On Arch Linux the role installs the `tailscale` package from the distribution with pacman, and the wrapped role only logs the node in.

## Variables

- `sys_tailscale_authkey`: an auth key or an OAuth client secret. You need it for the first login of a node.
- `sys_tailscale_tags`: the tags of the node, without `tag:`. You need them with an OAuth client secret.
- `sys_tailscale_args`: extra arguments for `tailscale up`, such as `--ssh`.
- `sys_tailscale_upgrade_enabled`: upgrade the package on every run. The default is off.
- `sys_tailscale_ssh_forwarding_enabled`: set it to `false` to switch off SSH forwarding.
- `sys_tailscale_lock_signers`: the inventory hostnames of Tailnet Lock signing nodes, tried in order. Without them (the default `[]`) the role signs nothing.

The role passes these values to the wrapped role. You can still set that role's other variables, such as `tailscale_up_timeout`, under their own names.

An inventory that already has `tailscale_authkey`, `tailscale_args` or `tailscale_tags` can keep them and set `sys_tailscale_authkey: "{{ tailscale_authkey }}"`.

`ansible-doc -t role mindrunner.linux.sys_tailscale` lists the variables.

## Tailnet Lock

With Tailnet Lock on, a new node cannot reach the tailnet until a trusted signing node signs its node key. The role reads `tailscale lock status` on every run, after the login. With the lock off, or with a signed node key, it changes nothing.

If the lock is on and the node key is not signed:

- With `sys_tailscale_lock_signers` set, the role runs `tailscale lock sign <node key>` on the signing nodes in list order. It skips a signing node that is unreachable or where the command fails, and prints why. After the first one that signs, it waits up to a minute until the host reports its key as signed. If none of them signs, the run fails and names each signing node with its reason. Check mode lists the signing nodes it would try.
- Without it, the run fails and the message gives the `tailscale lock sign` command to run by hand on a signing node. Check mode only reports it.

A new node key needs a new signature. `tailscale up --force-reauth` or a wiped `/var/lib/tailscale` gives the node a new key, and the next run of the role signs it.

Before you set the list:

- Tailnet Lock is initialised with `tailscale lock init`, and every signing node in the list is one of its trusted keys. The control plane refuses `tailscale lock init` (403) on a node that joined with an OAuth client or another trust credential, so run it once from a node logged in as a user. After that, tagged nodes that joined with an OAuth client can sign nodes, remove keys, co-sign a key revocation and use a disablement secret (tested with Tailscale 1.106.4).
- The signing nodes are in the inventory and become works on them, because signing needs root there. Use `localhost` when the controller is a signing node.
- Until its key is signed, a new host is locked out of the tailnet. The first connection to it has to go over another path, such as its public address.

## Example

```yaml
- name: Join the tailnet
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_tailscale
      vars:
        sys_tailscale_authkey: "{{ vault_tailscale_authkey }}"
        sys_tailscale_tags:
          - server
        sys_tailscale_args: --ssh
```
