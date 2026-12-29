# Changelog

## Unreleased

- `app_caddy`, `app_dl`: you can pin the Caddy images to a digest. The new `app_caddy_builder_image`, `app_dl_caddy_image` and `app_dl_caddy_builder_image` take `name:tag@sha256:digest`, and `app_caddy_image` does so in the DNS challenge modes too, where a digest broke the build before. Without them nothing changes: the images and the tag of the built image stay the same, and no container is recreated.

## 0.17.1 (2026-12-28)

- `sys_bootloader` now replaces the console log level in the selected systemd-boot entry when you supply `loglevel=`. An old `ignore_loglevel` flag no longer overrides it.

## 0.17.0 (2026-12-27)

- When you set `sys_users_become_user`, `sys_users` sets the login password before it removes blanket installer grants. The new `sys_users_become_password` defaults to `ansible_become_password`. Install passlib on the controller to use this mode.
- `sys_users_retire_empty_admin_group` lets you retire a passwordless sudo rule for an unused group.

## 0.16.0 (2026-12-17)

- `sys_kernel` can save a custom GRUB default before reboot and retain a previous kernel for manual recovery. Both options default to off. Saving a default now clears a conflicting one-time boot entry.

## 0.15.0 (2026-12-16)

- The collection needs ansible-core 2.22 or newer, the current stable line. `meta/runtime.yml` and the `min_ansible_version` of every role say 2.22, and CI tests ansible-core 2.22 only.
- The dependencies in `galaxy.yml` start at the oldest major that its maintainers test with ansible-core 2.22: `community.general` 12.0.0 and `community.docker` 5.0.0; `community.crypto` 3.0.0 and `ansible.posix` 2.0.0 stay.

## 0.14.1 (2026-12-16)

- `ops_telegraf`: Telegraf 1.41.0 (was 1.40.4). Since 1.41 Telegraf fails to start when the paths given by `-config` and `-config-directory` hold no configuration file at all. The unit passes both, and `/etc/telegraf/telegraf.conf` is always there, so an empty `/etc/telegraf/telegraf.d` still starts. The role keeps `skip_processors_after_aggregators = false`, whose default turned to `true` in 1.41.

## 0.14.0 (2026-12-16)

- `sys_docker`: on Ubuntu and Debian Docker now comes from Docker's apt repository (`docker-ce`, `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin`, `docker-compose-plugin`). Before, the role installed the distribution's `docker.io`, which was 26.1.5 on Debian 13, a line upstream ended in February 2025, and 29.1.3 on Ubuntu, with about 25 Docker CVEs from 2026 still to be evaluated there. When one of the distribution's Docker packages listed in the new `sys_docker_remove_packages` is installed, the role downloads Docker's packages, stops `docker.socket` and `docker.service`, removes those packages and installs Docker's. That stops Docker once: images, containers and volumes stay, and containers with restart policy `always` start again with the new daemon. `sys_docker_repo_enabled` is on for Debian too, and `sys_docker_install_recommends` is `true` everywhere, because Debian's `docker.io` with its needrestart recommendation is gone. The role now also makes sure `docker.service` is enabled and running on Ubuntu and Debian. To keep the distribution's packages, set `sys_docker_packages`, `sys_docker_repo_enabled: false` and `sys_docker_remove_packages: []`.
- `app_redis_local`: stays with the distribution's package. The README says why.

## 0.13.0 (2026-12-16)

- `ops_alloy`: on Ubuntu and Debian, `ops_alloy_version` now defaults to `1.22.1-1`, the newest Alloy in Grafana's apt repository on 2026-12-15. Before, the default was empty and a host kept whatever version it got at its first install. A host with an older package is upgraded to 1.22.1-1 on the next run. Before that a real run updates the package lists, because lists older than the pinned release have no candidate for it. A check run leaves the lists alone and reports the install as a change when they don't have the pinned version yet. The role restarts Alloy after the upgrade, because the package does not restart it. A host with a newer package fails the run, because the role does not downgrade; set `ops_alloy_version` to its version or to `""`. `ops_alloy_upgrade_enabled` has no effect on Ubuntu and Debian unless `ops_alloy_version` is set to `""`. Arch Linux stays unpinned.
- `app_envoy`: Envoy 1.40.2. The binary is a new build; the release notes list only the CA bundle of Envoy's Docker image.
- `app_caddy`, `app_dl`: both take their Caddy release from the shared `host_caddy_version` and without it from one release of the collection, 2.11.9. A unit test keeps the two defaults equal. Setting `app_caddy_version` or `app_dl_caddy_version` still overrides it for one role.

## 0.12.0 (2026-12-16)

- The collection needs ansible-core 2.20 or newer. ansible-core 2.19 went end of life on 2026-11-30. `meta/runtime.yml` and the `min_ansible_version` of every role say 2.20, and CI tests ansible-core 2.20 and 2.22.
- The dependencies in `galaxy.yml` start at the oldest major that its maintainers test with ansible-core 2.20: `community.general` 10.0.0, `community.crypto` 3.0.0, `community.docker` 4.0.0 and `ansible.posix` 2.0.0.

## 0.11.3 (2026-12-07)

- `sys_docker`, `ops_alloy`: the signing key of the repository is read with `uri` and written with `copy`. Before, `get_url` with `force: true` downloaded it, which sends only a HEAD request in check mode and so reported the key as changed on every `--check`. A real run still replaces the key when the vendor changes it, and the first run after the update leaves the key file of an earlier run as it is.
- `sys_packages`, `sys_tailscale`: refreshing the apt package lists no longer counts as a change. apt reported one whenever the lists were older than `sys_packages_cache_valid_time` or 10 minutes, so a check run never came out without changes. Installs and upgrades still report theirs.
- `tests/check_roles.py` fails on `get_url` with `force: true` and on an `apt` task that only refreshes the lists without `changed_when: false`.

## 0.11.2 (2026-12-06)

- `sys_tailscale`: the Tailnet Lock signer fallback now moves on to the next signing node after any failure on one, and fails the run only when all of them failed, with one reason per signing node. Before, it moved on only when a signing node was unreachable or `tailscale lock sign` returned non-zero. A failed become on a signing node, such as "Incorrect sudo password", a module error or a timeout failed the host, and the later signing nodes were never tried. The command has a 60 second timeout now. The wait for the signature is part of each attempt, so a signature that does not reach the host within a minute also moves on to the next signing node instead of failing the run.

## 0.11.1 (2026-12-06)

- `ops_alloy`: the role also writes `/etc/tmpfiles.d/alloy-textfile.conf`, so systemd-tmpfiles makes `ops_alloy_textfile_dir` at every boot with owner and group `alloy` and mode 2775. Before, the role made the directory only at rollout time. A directory on a tmpfs such as `/tmp/textcollector` was gone after a reboot, and a writer either failed or made it as root with mode 755 until the next run. With an empty `ops_alloy_textfile_dir` the file is removed.

## 0.11.0 (2026-12-06)

- `sys_ufw`: `sys_ufw_interface_rules` opens single ports on single interfaces (`ufw allow in on <interface> to any port <port>`), with an optional `source` and `state: absent`. Unlike `sys_ufw_trusted_interfaces`, the rest of the traffic on that interface stays denied.
- `sys_ufw_docker`: an item of `sys_ufw_docker_allow` takes an optional `interface`. Its route rule then matches only traffic that comes in on that interface.
- `sys_tailscale`: `sys_tailscale_instances` runs extra tailscaled instances as `tailscaled@<name>`, each logged in to a tailnet of its own with its own state, socket, UDP port and interface (`ts<name>` by default, at most 15 characters). It logs in with an auth key or an OAuth client secret read from a file, never from the command line, and does not run `tailscale up` again once the instance is logged in. `state: absent` logs an instance out and removes it. Extra instances never manage netfilter. Once an instance is present, the role also switches netfilter off for the main instance, because every tailscaled deletes all Tailscale iptables rules when it starts or stops; ufw then has to allow the main interface, such as `tailscale0` in `sys_ufw_trusted_interfaces`. Tailnet Lock signing stays with the main instance. With the default `[]` nothing changes.

## 0.10.0 (2026-12-06)

- `sys_sshd`: `sys_sshd_host_keys` sets the `HostKey` lines and `sys_sshd_host_key_agent` sets `HostKeyAgent`. With both, sshd can serve host keys an agent holds, such as the TPM keys of `ssh-tpm-agent`. The defaults are the three files the template listed before and no agent, so the file of a host that sets neither stays the same. `sshd -t` fails when the agent socket cannot be reached, but it does not check that the agent holds the listed keys.

## 0.9.0 (2026-12-06)

- `sys_kernel`: `sys_kernel_distro_cleanup_enabled` (off by default) purges the distribution kernel metapackages (`linux-generic`, `linux-image-generic-hwe-26.04`, `linux-image-amd64`). It also purges every installed distribution kernel except the running one, the newest one and the ones the saved and the pending GRUB entry boot. Before, every upgrade installed another distribution kernel and nothing removed the old ones, so on a host with a 1 GB /boot the role's free-space check failed before it could install the next custom release. The role marks the kept kernels as manually installed, and with them whatever the removed metapackages depend on or recommend (`linux-firmware`, the microcode packages), so `apt autoremove` does not remove them. Kept distribution kernels get no updates any more. A distribution kernel that was the saved default goes in the run after the custom kernel replaced it, so a new release now takes three runs. With `sys_kernel_default: distro` nothing changes.

## 0.8.0 (2026-12-06)

- `sys_users`: `ssh_keys: []` on an account now removes every key from its `authorized_keys` and leaves an empty file. Before, the role skipped an account with an empty list, so its old keys stayed. A file that does not exist stays absent, and an account without `ssh_keys` keeps its file as it is.
- `sys_sshd`: sshd runs as `ssh.service` on Ubuntu too, without `ssh.socket`. Before, the role enabled `ssh.service` next to the socket that Ubuntu 24.04 and 26.04 enable by default. A changed `Port` then reached the socket only after a reboot, and a `systemctl daemon-reload` left the socket without listeners while sshd bound the port itself. The role now links `sshd-socket-generator` to `/dev/null`, stops sshd, disables and stops `ssh.socket` and starts `ssh.service`. Debian 13 already runs `ssh.service` without the socket and only gets the generator link. Arch Linux has no `ssh.socket`, and nothing changes there.

## 0.7.1 (2026-12-06)

- `sys_packages`: on Arch Linux, `sys_packages_purge` and `sys_packages_blocked` failed with "failed to list package(s) to remove" as soon as one of the listed packages was installed. The tasks passed `--nosave` in `extra_args`, and `community.general.pacman` first runs `pacman --remove --print`, which pacman refuses together with `--nosave`. They use the module's `remove_nosave` option now, which needs `community.general` 4.6.0 or newer (the minimum in `galaxy.yml` was 1.0.0).

## 0.7.0 (2026-12-06)

- `sys_tailscale`: breaking change: `sys_tailscale_lock_signers` (a list, default `[]`) replaces `sys_tailscale_lock_signer` (a string). Rename the variable and put the old value in a list. The role tries the signing nodes in list order and signs on the first one that is reachable and where `tailscale lock sign` succeeds. It skips the others and prints why. If none of them signs, the run fails and names each signing node with its reason. Check mode lists the signing nodes it would try. With the lock off, or with an empty list, the role behaves as before.

## 0.6.0 (2026-12-06)

- `sys_sshd`: `sys_sshd_dropin_cleanup_enabled` (on by default) removes every file in `/etc/ssh/sshd_config.d`, such as `50-cloud-init.conf` or the `permit-root-login.conf` of a provider image. The `sshd_config` of the role has no `Include`, so these files had no effect, but they looked like live settings.
- `sys_users`: `sys_users_root_ssh_keys` sets root's `authorized_keys` exclusively. `[]` removes every key, so root has none. Unset (the default), the file stays as it is.

## 0.5.0 (2026-12-06)

- `sys_tailscale`: `sys_tailscale_lock_signer` names a Tailnet Lock signing node, or `localhost` for the controller. When the tailnet uses Tailnet Lock and the node key of the host is not signed, the role runs `tailscale lock sign` on that node with become and waits until the host reports its key as signed. The role now reads `tailscale lock status` on every run: when Tailnet Lock is on, the node key is not signed and `sys_tailscale_lock_signer` is `""` (the default), the run fails with the `tailscale lock sign` command to run by hand. Check mode only reports it. With the lock off nothing changes.

## 0.4.0 (2026-12-05)

- `sys_packages`: `sys_packages_testing_install` installs the listed packages from Arch Linux's `extra-testing` repository while it has a newer version than the stable repositories. The role adds `[extra-testing]` after `[extra]` in `/etc/pacman.conf` with `Usage = Sync Search`, so `pacman -Syu` and dependencies still come only from the stable repositories. An empty list (the default) leaves `/etc/pacman.conf` as it was.

## 0.3.1 (2026-12-05)

- `sys_packages`: yay runs with `--sudoloop=false` for the AUR install and upgrade. With `sudoloop` on in the build account's yay config, yay ran `sudo -v`, which asked for a password that Ansible cannot give. sudo failed three times and pam_faillock locked the account for 10 minutes, so later become steps and the user's own sudo failed too.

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
