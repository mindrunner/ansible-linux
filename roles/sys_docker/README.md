# sys_docker

Installs Docker Engine with the buildx and compose plugins. On Ubuntu and Debian the role adds Docker's apt repository and its signing key, removes the distribution's own Docker packages (`docker.io`, `containerd`, `runc` and the others Docker's install guides name) and installs `docker-ce`, `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin` and `docker-compose-plugin`. The role downloads Docker's packages before it stops anything. Images, containers and volumes stay, and containers with restart policy `always` start again with the new daemon. On Arch Linux the role installs `docker` and `docker-compose` with pacman and enables `docker.service`, which the Arch package leaves off. If you give daemon settings, the role writes them to `/etc/docker/daemon.json` and restarts Docker when they change.

Docker comes from Docker's repository rather than the distribution because `docker.io` lags far behind upstream on both: Debian 13 ships 26.1, a line upstream ended in February 2025, and Ubuntu's tracker listed about 25 Docker CVEs from 2026 as not yet evaluated in December 2026.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. Your play has to gather facts, because the role reads the distribution, its release and the architecture from them. On Ubuntu and Debian the host has to reach `download.docker.com`.

## Variables

Nothing has to be set.

- `sys_docker_packages`: the packages to install, if you want others than the default of your distribution.
- `sys_docker_repo_enabled`: whether Docker's apt repository is added.
- `sys_docker_remove_packages`: the packages removed before the install. Set it to `[]` together with `sys_docker_packages` and `sys_docker_repo_enabled: false` if you want the distribution's `docker.io` after all.
- `sys_docker_daemon_config`: the settings of `/etc/docker/daemon.json` as a dictionary, for example the log driver. Empty leaves the file alone. The role compares settings, not text, so a file with the same settings in another layout is left alone.

`ansible-doc -t role mindrunner.linux.sys_docker` lists the variables.

## Example

```yaml
- name: Install Docker
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_docker
      vars:
        sys_docker_daemon_config:
          log-driver: journald
```
