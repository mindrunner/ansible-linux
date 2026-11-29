# sys_os_fixes

Undoes what Ubuntu installer images and in-place release upgrades leave behind on a server. Every fix has a switch: removing the `policy-rc.d` of an installer image, removing the logrotate file of cloud-init that Ubuntu 26.04 replaced, enabling `systemd-networkd-wait-online` and resetting a failed `logrotate.service`.

## Requirements

Runs on Ubuntu 24.04 and 26.04. Facts are optional.

## Variables

Nothing has to be set. The two removals are on by default, because they only remove files that an image or an upgrade left behind.

- `sys_os_fixes_networkd_wait_online_enabled`: set it on hosts whose network systemd-networkd manages.
- `sys_os_fixes_logrotate_reset_failed_enabled`: set it to clear the failure that the cloud-init logrotate file caused.

`ansible-doc -t role mindrunner.linux.sys_os_fixes` lists the variables.

## Example

```yaml
- name: Clean up after the installer and release upgrades
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_os_fixes
      vars:
        sys_os_fixes_networkd_wait_online_enabled: true
        sys_os_fixes_logrotate_reset_failed_enabled: true
```
