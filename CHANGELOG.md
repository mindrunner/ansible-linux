# Changelog

## 0.3.1 (2026-12-03)

- `ops_exposure_scan`: the SSH port of a target is `sys_ufw_ssh_port`, without it the shared `host_ssh_port`, and without both 22. A target that set only `host_ssh_port` had port 22 left out of the scan and its real SSH port reported as open.
- `galaxy.yml`: each dependency has an upper bound below its next major version, which CI has not tested: `ansible.posix` <3.0.0, `artis3n.tailscale` <2.0.0, `community.crypto` <4.0.0, `community.docker` <6.0.0, `community.general` <15.0.0, `kewlfft.aur` <1.0.0.
- The built archive leaves out `.ansible-lint`, `.gitignore`, the `.ansible`, `.pytest_cache` and `__pycache__` directories, `.claude`, `.venv*` and `*.tar.gz`.
- The collection is published to Ansible Galaxy. A pushed `v*` tag runs `.github/workflows/release.yaml`, which checks the tag against `galaxy.yml` and `CHANGELOG.md`, runs the tests, publishes the archive and creates the GitHub release. README and `docs/role-standard.md` describe the install from Galaxy first and from git second.
- `docs/role-standard.md` names the roles that read variables of another role (`sys_disk_init`, `sys_disk_discover`, `ops_exposure_scan`) and why. `docs/shared-variables.md` lists `ops_log_archive` as a reader of `host_textfile_dir` and `ops_exposure_scan` as a reader of `host_ssh_port`.

## 0.3.0 (2026-12-01)

- `ops_cadvisor`, `app_dl`, `app_caddy`: a user or group other than root that does not exist yet is created as a system account with no login shell, so each service can own its files under an account of its own. Existing accounts are left as they are.
- `ops_cadvisor`, `app_dl`, `app_caddy`: `*_previous_dirs` lists project directories of earlier installs. The role stops the Compose project in each, moves the first one to the new project directory if that does not exist yet (the data of `app_dl` and the certificates of `app_caddy` go with it, and the moved files get the new owner), and removes the others.

## 0.2.3 (2026-12-01)

- `sys_users`: `sys_users_absent` removes the accounts it names, with their home directory, and deletes the lines in `/etc/sudoers.d` that start with their name, such as the `ubuntu` rule cloud-init writes to `90-cloud-init-users`. The role refuses root, the account Ansible logs in with and accounts that are also in `sys_users_accounts`.

## 0.2.2 (2026-11-30)

- `ops_log_archive`: log files are streamed to zstd in 1 MB blocks. The first upload of a Firedancer log read the whole file into memory (1.3 GB on one host); with a 500 MB test file the peak is now 17 MB instead of 969 MB.

## 0.2.1 (2026-11-30)

- `ops_log_archive`: the object key of a log file keeps only `A-Za-z0-9._-` of the file name. S3 answered 403 to keys with `+`, so Firedancer logs (`...GMT+00`) were never uploaded.

## 0.2.0 (2026-11-30)

- `ops_alloy`: `ops_alloy_journal_drop_selectors` keeps journal lines out of Loki. Each entry is a LogQL selector with optional line filters, applied with `stage.match` and `action = "drop"`. The lines stay in the journal.
- `sys_journald`: `sys_journald_rate_limit_interval_sec` and `sys_journald_rate_limit_burst` set the rate limit for each service. `0` as interval turns it off.
- New role `ops_log_archive`: uploads every complete hour of the journal and the new lines of listed log files to an S3 bucket, compressed with zstd. Listed units get objects of their own in their original format.

## 0.1.1 (2026-11-30)

- `ops_exposure_scan`: the argument spec lists `ops_exposure_scan_addresses`, `ops_exposure_scan_dns` and `ops_exposure_scan_extra_allow`, the variables a target sets for its scan. They were only in the README.

## 0.1.0 (2026-11-29)

- First release: 36 roles and the `disk_layout` filter plugin, moved from `mindrunner.solana` 0.1.4 with their variables and defaults unchanged. Call them as `mindrunner.linux.<role>` instead of `mindrunner.solana.<role>`, and the filters as `mindrunner.linux.<filter>`.
- New roles from mindrunner/infra: `sys_bind`, `sys_borgmatic`, `sys_cronie`, `sys_ddclient`, `sys_hd_idle`, `sys_hdd_textfile`, `sys_io_accounting`, `sys_journald`, `sys_netconsole`, `sys_networkd_dropins`, `sys_nfs`, `sys_nic_watchdog`, `sys_reboot_watchdog`, `sys_samba`, `sys_smartd`, `sys_sshd`, `sys_swap`, `sys_syncthing`, `sys_ufw_egress` and `sys_xfs_quota`.
- New roles `app_dl` (one role for the two download servers of the consumers), `sys_msmtp` and `sys_os_fixes`.
- Shared variables `host_ssh_port` and `host_textfile_dir`, documented in docs/shared-variables.md. `sys_ufw` takes its SSH port from `host_ssh_port`; `ops_alloy`, `ops_exposure_scan`, `sys_hdd_textfile`, `sys_io_accounting` and `sys_xfs_quota` take their textfile directory from `host_textfile_dir`. Both fall back to the old defaults.
- `sys_docker`: new variable `sys_docker_daemon_config` writes `/etc/docker/daemon.json` and restarts Docker when the settings change.
- `ops_telegraf`: installs the pinned release archive on Debian and Ubuntu too, and removes the InfluxData apt repository and its key that earlier versions added. That fixes `apt update` failing with "File has unexpected size". Check mode no longer fails on hosts without `/opt/telegraf`.
