# sys_hd_idle

Spins down hard disks that have been idle for a while, with hd-idle. The role can also move timers that touch the disks into one time window, so the disks wake once a night and not whenever a timer happens to run.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. On Debian and Ubuntu the role installs the `hd-idle` package. Arch Linux has hd-idle in the AUR only, so install it first, for example with `mindrunner.linux.sys_packages`.

## Variables

Nothing has to be set.

- `sys_hd_idle_timeout`: seconds of no access before a disk spins down.
- `sys_hd_idle_window_timers`: timers to move into the window, as `{unit: OnCalendar}`.

`ansible-doc -t role mindrunner.linux.sys_hd_idle` lists the variables.

## Example

```yaml
- name: Spin down idle disks
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_hd_idle
      vars:
        sys_hd_idle_timeout: 1800
        sys_hd_idle_window_timers:
          fstrim.timer: "*-*-* 03:30"
```
