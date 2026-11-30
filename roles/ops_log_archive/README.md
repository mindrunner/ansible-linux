# ops_log_archive

Uploads the logs of the host to an S3 bucket every hour, compressed with zstd, so they outlive the local journal and the host. A timer runs a few minutes after every full hour and uploads each complete hour since the last run. The units you list get objects of their own with their lines exactly as the program wrote them; the rest of the journal goes into one object per hour. Log files that a program appends to, such as a Firedancer log, are uploaded in pieces of new lines.

## Requirements

Runs on Ubuntu 26.04. The host needs `curl` 7.75 or newer for AWS SigV4, which the role installs together with `zstd` and Python.

The account needs `s3:PutObject` on the bucket and nothing else. Expiry and storage classes are a lifecycle rule of the bucket.

## Variables

- `ops_log_archive_bucket`, `ops_log_archive_region`: the bucket and its region.
- `ops_log_archive_access_key_id`, `ops_log_archive_secret_access_key`: the key of the account that writes. The role puts them into `/etc/ops-log-archive/credentials.env` (mode 0600), which the unit reads as `EnvironmentFile`. The script hands the key to curl on standard input.
- `ops_log_archive_units`: units archived on their own, such as a validator's.
- `ops_log_archive_files`: glob patterns of log files to archive.

To read an hour back, download its object and decompress it: `zstdcat 20261130T11Z.log.zst`.

Each run writes `ops_log_archive.prom` into the textfile directory. Alert on `time() - ops_log_archive_last_success_timestamp_seconds`, which grows when uploads fail.

`ansible-doc -t role mindrunner.linux.ops_log_archive` lists the variables.

## Example

```yaml
- name: Archive the validator log for a year
  hosts: validators
  become: true
  roles:
    - role: mindrunner.linux.ops_log_archive
      vars:
        ops_log_archive_bucket: example-logs
        ops_log_archive_region: eu-west-1
        ops_log_archive_access_key_id: "{{ vault_log_archive_key_id }}"
        ops_log_archive_secret_access_key: "{{ vault_log_archive_secret }}"
        ops_log_archive_units:
          - validator.service
        ops_log_archive_files:
          - /var/log/validator/*.log
```
