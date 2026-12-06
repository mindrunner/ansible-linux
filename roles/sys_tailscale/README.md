# sys_tailscale

Installs Tailscale and logs the node in to your tailnet. The role wraps the `machine` role of the `artis3n.tailscale` collection and adds three things around it.

- A node that is logged in does not run `tailscale up` again. The wrapped role runs it whenever tags, arguments or the key change, and a tag change there can log the node out. Set `sys_tailscale_up_on_change_enabled` if you want that behaviour back.
- The package upgrade survives a connection that runs over the tailnet. With `sys_tailscale_upgrade_enabled` the role upgrades the package in the background, reconnects and then waits for the result.
- A tailscaled drop-in can switch off port and socket forwarding for Tailscale SSH.
- When the tailnet uses Tailnet Lock, the first signing node in `sys_tailscale_lock_signers` that can sign signs the node key, and a node that stays locked out fails the run.
- `sys_tailscale_instances` runs more tailscaled instances on the host, each logged in to a tailnet of its own.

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
- `sys_tailscale_instances`: extra tailscaled instances, see below. The default `[]` adds none.

The role passes these values to the wrapped role. You can still set that role's other variables, such as `tailscale_up_timeout`, under their own names.

An inventory that already has `tailscale_authkey`, `tailscale_args` or `tailscale_tags` can keep them and set `sys_tailscale_authkey: "{{ tailscale_authkey }}"`.

`ansible-doc -t role mindrunner.linux.sys_tailscale` lists the variables.

## Tailnet Lock

With Tailnet Lock on, a new node cannot reach the tailnet until a trusted signing node signs its node key. The role reads `tailscale lock status` on every run, after the login. With the lock off, or with a signed node key, it changes nothing.

If the lock is on and the node key is not signed:

- With `sys_tailscale_lock_signers` set, the role runs `tailscale lock sign <node key>` on the signing nodes in list order. After a signing node signs, it waits up to a minute until the host reports its key as signed, and stops there. Any failure on a signing node moves on to the next one and prints why: an unreachable node, a failed become (such as a wrong sudo password), a command that fails or runs longer than a minute, or a signature that does not reach the host. If none of them signs, the run fails and names each signing node with its reason. Check mode lists the signing nodes it would try.
- Without it, the run fails and the message gives the `tailscale lock sign` command to run by hand on a signing node. Check mode only reports it.

A new node key needs a new signature. `tailscale up --force-reauth` or a wiped `/var/lib/tailscale` gives the node a new key, and the next run of the role signs it.

Before you set the list:

- Tailnet Lock is initialised with `tailscale lock init`, and every signing node in the list is one of its trusted keys. The control plane refuses `tailscale lock init` (403) on a node that joined with an OAuth client or another trust credential, so run it once from a node logged in as a user. After that, tagged nodes that joined with an OAuth client can sign nodes, remove keys, co-sign a key revocation and use a disablement secret (tested with Tailscale 1.106.4).
- The signing nodes are in the inventory and become works on them, because signing needs root there. Use `localhost` when the controller is a signing node.
- Until its key is signed, a new host is locked out of the tailnet. The first connection to it has to go over another path, such as its public address.

## Extra instances

Each entry of `sys_tailscale_instances` runs `tailscaled@<name>` from the template unit `/etc/systemd/system/tailscaled@.service`. It has its own state in `/var/lib/tailscale<name>`, its own socket `/run/tailscale<name>/tailscaled.sock`, its own UDP port and its own interface, `ts<name>` unless you set `tun`. Linux allows 15 characters for an interface name, and the role checks that. Talk to an instance with `tailscale --socket=/run/tailscale<name>/tailscaled.sock`.

An instance that is not logged in runs `tailscale up` with its `authkey` (an auth key, or an OAuth client secret together with `tags`), its `args` and `--netfilter-mode=off`. The key reaches tailscale through a file on `/run` that the role deletes afterwards, so it never shows on a command line. Once the instance is logged in, the role does not run `tailscale up` again. Tailnet Lock signing is for the main instance only.

Things to know before you add an instance:

- Every tailscaled deletes all Tailscale iptables rules when it starts and when it stops, also the rules of the other instances (tested with Tailscale 1.106.4 on Ubuntu 24.04). So the role switches netfilter off for the main instance too, and for each extra instance on every run. Without these rules nothing accepts traffic on a Tailscale interface before ufw sees it, so give ufw a rule for each interface: the main one usually in `sys_ufw_trusted_interfaces`, an extra one as single ports with `sys_ufw_interface_rules` of `mindrunner.linux.sys_ufw` and `interface` in `sys_ufw_docker_allow` of `mindrunner.linux.sys_ufw_docker`. A main instance that is an exit node or a subnet router also loses the forwarding and masquerading rules tailscaled used to add.
- All instances put their routes into the same routing table (52). An address that is a node in two of the tailnets is reached through only one of them.
- Pass `--accept-dns=false` in `args` unless the instance should change the resolver of the host, which the main instance usually owns.

To remove an instance, set its `state` to `absent`. The role logs it out, stops and disables the unit and deletes its settings and state.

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
        sys_tailscale_instances:
          - name: example
            port: 41642
            authkey: "{{ vault_example_tailnet_authkey }}"
            args: --accept-dns=false --accept-routes=false
```
