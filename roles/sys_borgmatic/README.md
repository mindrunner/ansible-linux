# sys_borgmatic

Backs up a host with borg and borgmatic. The role writes one borgmatic configuration per entry of `sys_borgmatic_configs` to `/etc/borgmatic.d/`, creates an SSH key for the borg traffic and runs the backup from a systemd timer. The consistency checks have timers of their own, so the daily backup always takes about the same time: a forced repository and archives check every month, and optionally a full data verification for a repository on the same host or LAN.

A host can also keep the repositories of other hosts (`sys_borgmatic_serve`): the role creates a borg user, one directory per client and an authorized key per client that only allows `borg serve` in that client's directory, and checks the hosted repositories every week without their passphrases.

Optional parts: a failure mail through msmtp, a Prometheus metric with the time of the last successful backup, skipping runs on metered connections or on battery, and a hook that stages Coolify recovery files and database exports for the backup.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. Collection `ansible.posix`. The failure mail needs a working msmtp, the metered check NetworkManager.

A serve host reads the public keys of its clients from the same run, so run the role on the clients and the serve host together. The public key of each client also has to be authorized on any other remote repository by hand.

## Variables

- `sys_borgmatic_configs`: the backup configurations. With the default, an empty list, the role installs borg, borgmatic and the SSH key and nothing else.
- `sys_borgmatic_passphrase`: the repository passphrase, unless a configuration has its own. Keep it in a vault.
- `sys_borgmatic_serve` and `sys_borgmatic_serve_clients`: for a host that keeps the repositories of others.

`ansible-doc -t role mindrunner.linux.sys_borgmatic` lists the variables and the keys of a configuration.

## Example

```yaml
- name: Back up the home directories
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_borgmatic
      vars:
        sys_borgmatic_passphrase: "{{ lookup('ansible.builtin.env', 'BORG_PASSPHRASE') }}"
        sys_borgmatic_configs:
          - name: home
            archive_name_format: "{hostname}-home-{now}"
            source_directories:
              - /home
            exclude_patterns:
              - "*/.cache"
            repositories:
              - path: ssh://borg@backup.example.com/./repos/{{ inventory_hostname }}/home
                label: backup
```
