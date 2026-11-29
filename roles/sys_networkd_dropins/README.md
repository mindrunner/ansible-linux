# sys_networkd_dropins

Writes drop-in files for systemd-networkd, such as a DHCP host name for one interface, and reloads networkd when one changes. The `.network` files that the drop-ins extend are not managed by the role; they can come from netplan, an installer or another role. If the initramfs carries the networkd configuration, the role can rebuild it after a change.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux, on hosts whose network is run by systemd-networkd. On Ubuntu and Debian with netplan the `.network` files are in `/run/systemd/network`, and a drop-in directory in `/etc/systemd/network` with the same name extends them.

## Variables

- `sys_networkd_dropins_files`: the drop-ins, as a dict of path below `/etc/systemd/network` and content. The role writes the content as it is, without a header line.
- `sys_networkd_dropins_initramfs_command`: the command that rebuilds the initramfs after a change, such as `["mkinitcpio", "-P"]`.

`ansible-doc -t role mindrunner.linux.sys_networkd_dropins` lists the variables.

## Example

```yaml
- name: Give the second interface its own DHCP host name
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_networkd_dropins
      vars:
        sys_networkd_dropins_files:
          10-netplan-ens5.network.d/hostname.conf: |
            [DHCPv4]
            Hostname=web1-lan
```
