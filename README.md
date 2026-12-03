# mindrunner.linux

Ansible roles for Linux servers. The roles set up the host (disks, network, firewall, users, kernel settings), install monitoring agents and run services such as reverse proxies on it.

Every role works on one host and installs from public sources only. You find the rules all roles follow in [docs/role-standard.md](docs/role-standard.md).

The roles came from [mindrunner.solana](https://github.com/mindrunner/ansible-solana), which keeps the roles for Solana validator and RPC hosts.

## Roles

| Role | What it does |
|---|---|
| `app_caddy` | Runs Caddy in a container as an HTTPS reverse proxy |
| `app_dl` | Serves files over HTTP with Caddy, basic auth for downloads and WebDAV uploads |
| `app_envoy` | Runs Envoy as a TLS front proxy for services on the host |
| `app_redis_local` | Runs a Redis on the loopback interface as an in-memory cache |
| `ops_alloy` | Installs Grafana Alloy and writes its configuration for metrics, logs and traces |
| `ops_cadvisor` | Runs cAdvisor in a container to export container metrics |
| `ops_dns` | Manages Cloudflare DNS records that point at the host |
| `ops_exposure_scan` | Scans hosts from outside and reports every open port their firewall variables do not allow |
| `ops_kernel_build` | Builds kernel.org kernels as Debian packages and publishes them to an artifact store |
| `ops_log_archive` | Uploads the journal and log files to an S3 bucket every hour |
| `ops_telegraf` | Installs Telegraf as a bridge from InfluxDB line protocol to Prometheus |
| `sys_auditd` | Installs auditd with a watch rule set and sends audit events to syslog |
| `sys_bind` | Runs BIND as resolver and as secondary, primary and dynamic DNS server |
| `sys_bond` | Bonds network interfaces with netplan |
| `sys_bootloader` | Sets the kernel command line for GRUB or systemd-boot |
| `sys_borgmatic` | Backs up with borgmatic on systemd timers and can host the repositories of other hosts |
| `sys_chrony` | Replaces systemd-timesyncd with chrony |
| `sys_cpupower` | Sets the CPU frequency governor |
| `sys_cronie` | Runs cronie and manages a user's cron jobs and the anacron start window |
| `sys_ddclient` | Keeps DNS names pointed at the host's changing address with ddclient |
| `sys_disable_services` | Stops, disables and masks systemd units |
| `sys_disk_discover` | Assigns the data disks of a host to mount points from a layout |
| `sys_disk_init` | Partitions, formats and mounts data drives and mounts tmpfs ramdisks |
| `sys_docker` | Installs Docker Engine and the compose plugin |
| `sys_fail2ban` | Installs fail2ban and starts its service |
| `sys_hd_idle` | Spins down idle hard disks with hd-idle |
| `sys_hdd_textfile` | Exports the spin state and temperature of hard disks to the textfile collector |
| `sys_hostname` | Sets the system hostname |
| `sys_io_accounting` | Exports per-cgroup disk IO of one device as Prometheus metrics |
| `sys_journald` | Keeps the journal on disk and sets its size and age limits |
| `sys_kernel` | Installs custom kernel packages and picks the GRUB boot kernel with a trial boot |
| `sys_modprobe_blacklist` | Blacklists kernel modules and unloads them |
| `sys_msmtp` | Sets up msmtp as the sendmail of the host, with accounts and aliases |
| `sys_netconsole` | Sends kernel messages to another host over UDP, or receives them |
| `sys_network` | Adds a private network address to the netplan file of the host and applies it |
| `sys_networkd_dropins` | Writes drop-ins for systemd-networkd |
| `sys_nfs` | Runs an NFS server and writes /etc/exports |
| `sys_nic_watchdog` | Brings back a network card that dropped off the PCIe bus |
| `sys_os_fixes` | Undoes what Ubuntu installer images and in-place release upgrades leave behind |
| `sys_packages` | Installs, purges and upgrades packages with apt or pacman |
| `sys_reboot` | Reboots the host and can stop systemd units first |
| `sys_reboot_watchdog` | Resets the machine when a reboot hangs after the services are stopped |
| `sys_resolved` | Configures systemd-resolved and links /etc/resolv.conf to it |
| `sys_ring_buffers` | Sets the RX and TX ring buffer sizes of network interfaces |
| `sys_rsyslog` | Keeps the messages of chosen programs out of the rsyslog files |
| `sys_samba` | Runs a standalone Samba server with shares, macOS support and Time Machine |
| `sys_smartd` | Installs smartd and sets its checks, temperature limits and self-tests |
| `sys_sshd` | Writes the configuration of the OpenSSH server |
| `sys_swap` | Creates a swap file, turns it on and sets vm.swappiness |
| `sys_swapoff` | Turns off swap |
| `sys_syncthing` | Installs Syncthing and can publish its GUI on the tailnet and keep its sync on the tailnet |
| `sys_sysctl` | Sets kernel parameters in a sysctl file |
| `sys_tailscale` | Installs Tailscale and logs the node in |
| `sys_tailscale_tags` | Sets the tags of a Tailscale node through the Tailscale API |
| `sys_ufw` | Sets up the ufw firewall with default deny for incoming traffic |
| `sys_ufw_docker` | Makes ufw filter the published ports of Docker containers |
| `sys_ufw_egress` | Applies an ordered set of ufw route rules for one Docker network |
| `sys_unattended_upgrades` | Turns automatic security updates on or off |
| `sys_users` | Creates user accounts with their SSH keys and sudo rights |
| `sys_xfs_quota` | Keeps the XFS project quota files and exports the usage as Prometheus metrics |

## Install

The collection is on Ansible Galaxy:

```sh
ansible-galaxy collection install mindrunner.linux
```

To pin a version, add it to your `requirements.yaml`:

```yaml
collections:
  - name: mindrunner.linux
    version: 0.3.1
```

```sh
ansible-galaxy collection install -r requirements.yaml
```

You can also install it from git and pin a tag:

```yaml
collections:
  - name: git+https://github.com/mindrunner/ansible-linux.git
    type: git
    version: v0.3.1
```

The collection needs ansible-core 2.19 or newer.

## Use

Call a role by its full name, `mindrunner.linux.<role>`, in a play that runs with `become: true`.

```sh
ansible-doc -t role --list mindrunner.linux
ansible-doc -t role mindrunner.linux.<role>
```

The first command lists the roles, the second prints the variables of one role. Each role's README has an example play.

## Development

```sh
python3 -m venv .venv
.venv/bin/pip install -r tests/requirements.txt ansible-core
PATH="$PWD/.venv/bin:$PATH" tests/check.sh
```

`tests/check.sh` runs the same checks as CI.

## License

Apache-2.0, see [LICENSE](LICENSE).
