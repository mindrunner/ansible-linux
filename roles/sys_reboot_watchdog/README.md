# sys_reboot_watchdog

Shortens the time a hanging reboot waits before the hardware watchdog resets the machine. When a reboot gets stuck after all services are stopped, for example on a driver that does not let go, systemd waits 10 minutes by default. The role sets `RebootWatchdogSec=` in a drop-in of the system manager and checks that systemd uses it.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The reset needs a hardware watchdog device; without one, systemd ignores the setting.

## Variables

- `sys_reboot_watchdog_sec`: the timeout, written the way `systemctl show -p RebootWatchdogUSec` prints it, such as `2min`.

`ansible-doc -t role mindrunner.linux.sys_reboot_watchdog` lists the variables.

## Example

```yaml
- name: Reset a hanging reboot after two minutes
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_reboot_watchdog
      vars:
        sys_reboot_watchdog_sec: 2min
```
