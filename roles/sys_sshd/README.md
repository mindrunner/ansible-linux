# sys_sshd

Writes the configuration of the OpenSSH server. The role replaces `/etc/ssh/sshd_config` with a file built from its variables, checks it with `sshd -t` before it goes live, and restarts sshd when it changed. The defaults allow keys only: no passwords, no keyboard-interactive login, root only with a key.

The accounts and their keys come from `mindrunner.linux.sys_users`, the firewall rule for the port from `mindrunner.linux.sys_ufw`. Both this role and `sys_ufw` take the port from the shared variable `host_ssh_port`.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The file has no `Include` line, so files in `/etc/ssh/sshd_config.d`, such as the ones cloud-init writes, have no effect any more. The role also removes them, unless `sys_sshd_dropin_cleanup_enabled` is `false`.

sshd runs as a plain service on every distribution: `ssh.service` on Debian and Ubuntu, `sshd.service` on Arch Linux. Ubuntu 24.04 and 26.04 start sshd through `ssh.socket` by default. That socket takes its port from `sshd-socket-generator`, which reads `sshd_config` only at boot and at `systemctl daemon-reload`, so a new `Port` would not take effect until the next reboot. The role switches these hosts to the service the way the `README.Debian` of `openssh-server` describes: it links the generator to `/dev/null` in `/etc/systemd/system-generators`, disables and stops `ssh.socket` and enables `ssh.service`. Debian 13 already runs the service and only gets the generator link. sshd stops for a moment during the switch; open sessions stay.

For host keys in an agent, such as TPM keys of `ssh-tpm-agent`, list the public key files in `sys_sshd_host_keys` and set `sys_sshd_host_key_agent` to the agent's socket. The role only writes the configuration, so the keys and the agent have to be there first. `sshd -t` fails when the socket cannot be reached, and the role then does not write the file, but `sshd -t` does not check that the agent holds the listed keys. If the agent is down when sshd starts and no other host key is listed, sshd exits with "no hostkeys available".

A wrong `sys_sshd_allow_users` or a key setting that does not match your accounts locks you out. Keep a second session open when you change them.

## Variables

Nothing has to be set.

- `sys_sshd_allow_users`: the accounts that may log in. Empty lets every account in.
- `sys_sshd_port`: the port, from `host_ssh_port` or 22.
- `sys_sshd_password_authentication`: off by default.
- `sys_sshd_host_keys` and `sys_sshd_host_key_agent`: the host key files and the socket of an agent that holds their private keys. The defaults are the three keys OpenSSH generates in `/etc/ssh` and no agent.
- `sys_sshd_dropin_cleanup_enabled`: removes every file in `/etc/ssh/sshd_config.d`. On by default.

`ansible-doc -t role mindrunner.linux.sys_sshd` lists the variables.

## Example

```yaml
- name: Configure the SSH server
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_sshd
      vars:
        sys_sshd_log_level: VERBOSE
        sys_sshd_client_alive_interval: 60
        sys_sshd_allow_users:
          - ops
```
