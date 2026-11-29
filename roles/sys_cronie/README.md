# sys_cronie

Installs and starts cronie, which brings anacron along on Arch Linux, and manages the crontab of one user: `MAILTO`, `SHELL=/bin/bash` and a list of jobs. It can also set the window in `/etc/anacrontab` in which anacron starts the daily, weekly and monthly jobs.

## Requirements

Arch Linux only. On Debian and Ubuntu cron comes from other packages, which this role does not manage. Mail from cron needs a mail command on the host, such as msmtp-mta.

## Variables

Nothing has to be set.

- `sys_cronie_user`: the user whose crontab the role manages (default `root`).
- `sys_cronie_mailto`: where cron mails the output of the jobs.
- `sys_cronie_jobs`: the cron jobs.

`ansible-doc -t role mindrunner.linux.sys_cronie` lists the variables and the keys of a job.

## Example

```yaml
- name: Run a nightly cleanup
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_cronie
      vars:
        sys_cronie_mailto: root@example.com
        sys_cronie_anacron_start_hours_range: "3-5"
        sys_cronie_jobs:
          - name: tmp-cleanup
            minute: "15"
            hour: "3"
            job: "find /var/tmp -type f -mtime +7 -delete"
```
