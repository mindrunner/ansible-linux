# sys_ddclient

Runs ddclient, which keeps DNS names pointed at the host's address when that address changes. It updates names at a dynamic DNS provider and, with RFC 2136, names on your own DNS server. With `sys_ddclient_state: absent` the role stops ddclient and removes it.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. For the RFC 2136 names the role installs `nsupdate` (package `bind` on Arch Linux, `bind9-dnsutils` on Debian and Ubuntu).

The configuration file holds the provider password. When the role removes ddclient, that file stays on the host: Arch Linux keeps a changed file as `ddclient.conf.pacsave`, Debian and Ubuntu keep `/etc/ddclient.conf` until the package is purged.

## Variables

- `sys_ddclient_hosts`: the names to update at the provider. They need `sys_ddclient_server`, `sys_ddclient_login` and `sys_ddclient_password`.
- `sys_ddclient_nsupdate_hosts`: the names to update on your own DNS server, as items with `host`, `server`, `zone` and `ttl`. They need the TSIG key in `sys_ddclient_nsupdate_key`.
- `sys_ddclient_mail`: an address for ddclient's status mails. ddclient in daemon mode mails every update, failure and warning to it; without it you do not hear about failures.

`ansible-doc -t role mindrunner.linux.sys_ddclient` lists the variables.

## Example

```yaml
- name: Keep the home address in DNS
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_ddclient
      vars:
        sys_ddclient_server: dyndns.example.net
        sys_ddclient_login: home.example.net
        sys_ddclient_password: change-me
        sys_ddclient_hosts:
          - home.example.net
        sys_ddclient_nsupdate_hosts:
          - host: home.example.org
            server: ns1.example.org
            zone: example.org
            ttl: 60
        sys_ddclient_nsupdate_key:
          name: home-update
          algorithm: hmac-sha256
          secret: c2VjcmV0c2VjcmV0c2VjcmV0c2VjcmV0c2VjcmV0MDA=
```
