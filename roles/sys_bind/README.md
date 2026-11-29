# sys_bind

Runs BIND (named) as a resolver for the addresses you allow, as a secondary for zones of another primary, as the primary for zones whose records come from Ansible, and as the primary for zones that clients change with RFC 2136 dynamic updates signed with a TSIG key. `named-checkconf` and `named-checkzone` check every file before it is written. The server hides its version, allows no zone transfers and limits its response rate.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. On Arch Linux the role writes `/etc/named.conf` and keeps the zones in `/var/named`; Arch Linux also gets the localhost zones of its package. On Debian and Ubuntu the role writes `/etc/bind/named.conf` and keeps the zones in `/var/cache/bind`; it writes no localhost zones there, because the files differ between releases (Ubuntu 24.04 ships `named.conf.default-zones`, Debian 13 and Ubuntu 26.04 do not). named then answers the loopback reverse zones from its automatic empty zones, and `localhost.` gets NXDOMAIN.

## Variables

Nothing has to be set; the defaults give a resolver for the host itself.

- `sys_bind_listen_ipv4`, `sys_bind_listen_ipv6` and `sys_bind_allow_recursion`: where named listens and who may resolve through it.
- `sys_bind_slave_zones` with `sys_bind_master_server`: secondary zones.
- `sys_bind_primary_zones`: zones with their records.
- `sys_bind_dynamic_zones` with `sys_bind_tsig_keys`: zones for dynamic updates.

`ansible-doc -t role mindrunner.linux.sys_bind` lists the variables and the keys of a zone.

## Example

```yaml
- name: Serve an internal zone
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_bind
      vars:
        sys_bind_primary_zones:
          - name: int.example.com
            file: int.example.com.zone
            allow_query: [localhost, 10.0.0.0/8]
            records:
              - { name: "@", type: A, value: 10.0.0.1 }
              - { name: ns, type: A, value: 10.0.0.1 }
              - { name: www, type: A, value: 10.0.0.2 }
```
