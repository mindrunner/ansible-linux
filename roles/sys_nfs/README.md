# sys_nfs

Installs and starts the kernel NFS server and writes `/etc/exports` from a list of directories and their clients. A change to the file runs `exportfs -arv`, which applies the new exports without a restart.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The exported directories have to exist; the role does not create them.

## Variables

- `sys_nfs_exports`: the exported directories with their clients and options.

`ansible-doc -t role mindrunner.linux.sys_nfs` lists the variables.

## Example

```yaml
- name: Export /srv/nfs to the LAN
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_nfs
      vars:
        sys_nfs_exports:
          - path: /srv/nfs
            clients:
              - host: 192.168.1.0/24
                options: [rw, sync, no_subtree_check, root_squash]
```
