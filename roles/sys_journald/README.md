# sys_journald

Keeps the systemd journal on disk and sets how much space and how much time it may use, and how many lines a service may write before journald drops them. The role writes the drop-in `/etc/systemd/journald.conf.d/50-retention.conf` with `Storage=persistent` and the limits you set, and restarts journald when the file changes. A limit you leave empty keeps the journald default.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux.

## Variables

All limits are optional and take the units of journald.conf(5):

- `sys_journald_system_max_use`: the most disk space the journal may use (`SystemMaxUse`).
- `sys_journald_system_keep_free`: the disk space journald leaves free (`SystemKeepFree`).
- `sys_journald_max_retention_sec`: the age after which entries go (`MaxRetentionSec`).
- `sys_journald_rate_limit_interval_sec`, `sys_journald_rate_limit_burst`: the rate limit for each service (`RateLimitIntervalSec`, `RateLimitBurst`). `0` as interval keeps every line, which a service that logs thousands of lines a second needs.

`ansible-doc -t role mindrunner.linux.sys_journald` lists the variables.

## Example

```yaml
- name: Keep 90 days of journal, at most 30 GB
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_journald
      vars:
        sys_journald_system_max_use: 30G
        sys_journald_system_keep_free: 100G
        sys_journald_max_retention_sec: 90d
```
