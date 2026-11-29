# sys_samba

Installs Samba as a standalone server with user accounts (`security = user`, tdbsam) and writes `/etc/samba/smb.conf` with your shares. The global section turns on the `fruit` module for macOS clients, the `[homes]` share gives every Samba user their home directory, and a share can be a Time Machine target. `testparm` checks the file before it is written; a change restarts smb and nmb.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux, where the units are called `smb` and `nmb` (`smbd` and `nmbd` on Debian and Ubuntu). The role does not create Samba users; add them with `smbpasswd -a`. The shared directories have to exist.

## Variables

- `sys_samba_shares`: the shares.
- `sys_samba_hosts_allow`: the networks that may connect. With the default, an empty list, every host may.

`ansible-doc -t role mindrunner.linux.sys_samba` lists the variables and the keys of a share.

## Example

```yaml
- name: Share /srv/media read-only
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_samba
      vars:
        sys_samba_hosts_allow:
          - 192.168.1.0/24
          - 127.0.0.1
        sys_samba_shares:
          - name: media
            path: /srv/media
            valid_users: [alice]
            writable: false
```
