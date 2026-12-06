# sys_msmtp

Installs msmtp as the sendmail of the host, so that cron, backup tools and other local programs can send mail through an SMTP server. The role writes `/etc/msmtprc` with the accounts you give and, if you set aliases, `/etc/aliases`, which maps local recipients such as `root` to real addresses.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. Your play has to gather facts, because the role picks the package manager from them.

## Variables

- `sys_msmtp_accounts`: the accounts, each with its name in `account` and the msmtp commands of the account as the other keys.
- `sys_msmtp_aliases`: where mail to `root` and other local names goes.

`/etc/msmtprc` holds the passwords and only root can read it by default. Programs that run as another user, such as cron jobs in the crontab of a normal user, then can't send mail. There are two ways to change that:

- `sys_msmtp_relay_enabled: true` runs msmtpd as a relay on 127.0.0.1. Only the relay and root can read the passwords, in `/etc/msmtpd/msmtprc`. `/etc/msmtprc` points at the relay and every user can read it. Every local process that reaches 127.0.0.1 can send mail through the relay, like with a local mail server. On Debian and Ubuntu this needs the AppArmor profile of msmtp off, which is the package default.
- `sys_msmtp_config_group` and `sys_msmtp_config_mode` give a group read access to `/etc/msmtprc`, and with it to the passwords.

`ansible-doc -t role mindrunner.linux.sys_msmtp` lists the variables.

## Example

```yaml
- name: Send local mail through an SMTP server
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_msmtp
      vars:
        sys_msmtp_defaults:
          auth: true
          tls: true
          tls_trust_file: /etc/ssl/certs/ca-certificates.crt
          logfile: ~/.msmtp.log
        sys_msmtp_accounts:
          - account: example
            host: smtp.example.com
            port: 465
            tls_starttls: false
            from: "{{ inventory_hostname }}@example.com"
            user: system@example.com
            password: "{{ vault_smtp_password }}"
        sys_msmtp_aliases:
          root: admin@example.com
          default: admin@example.com
```
