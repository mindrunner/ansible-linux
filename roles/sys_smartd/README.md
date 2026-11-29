# sys_smartd

Installs smartmontools and writes `/etc/smartd.conf`, so that smartd watches the SMART attributes and the temperature of the disks and runs self-tests on a schedule. Disks that run hotter than the others, such as NVMe drives, can get their own temperature limits. A change to the file restarts smartd.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. On Debian and Ubuntu the unit is called `smartmontools`, on Arch Linux `smartd`. For mail warnings the host needs a mail command that smartd can call, such as msmtp or a local MTA.

## Variables

Nothing has to be set. The defaults monitor every disk, log an info message at 45 °C and a critical one at 50 °C, run a short self-test every day at 02:00 and a long one every Saturday at 03:00, and send no mail.

- `sys_smartd_email`: where smartd sends warnings.
- `sys_smartd_device_overrides`: disks with their own temperature limits.

`ansible-doc -t role mindrunner.linux.sys_smartd` lists the variables.

## Example

```yaml
- name: Watch the disks
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_smartd
      vars:
        sys_smartd_email: root@example.com
        sys_smartd_device_overrides:
          - device: /dev/nvme0
            temp_warn: 70
            temp_crit: 80
```
