# mindrunner.linux

Ansible roles for Linux servers. The roles set up the host (disks, network, firewall, users, kernel settings), install monitoring agents and run services such as reverse proxies on it.

Every role works on one host and installs from public sources only. You find the rules all roles follow in [docs/role-standard.md](docs/role-standard.md).

The roles came from [mindrunner.solana](https://github.com/mindrunner/ansible-solana), which keeps the roles for Solana validator and RPC hosts.

## Roles

| Role | What it does |
|---|---|
| `app_caddy` | Runs Caddy in a container as an HTTPS reverse proxy |
| `app_envoy` | Runs Envoy as a TLS front proxy for services on the host |
| `app_redis_local` | Runs a Redis on the loopback interface as an in-memory cache |
| `ops_alloy` | Installs Grafana Alloy and writes its configuration for metrics, logs and traces |
| `ops_cadvisor` | Runs cAdvisor in a container to export container metrics |
| `ops_dns` | Manages Cloudflare DNS records that point at the host |
| `ops_exposure_scan` | Scans hosts from outside and reports every open port their firewall variables do not allow |
| `ops_kernel_build` | Builds kernel.org kernels as Debian packages and publishes them to an artifact store |
| `ops_telegraf` | Installs Telegraf as a bridge from InfluxDB line protocol to Prometheus |
| `sys_auditd` | Installs auditd with a watch rule set and sends audit events to syslog |
| `sys_bond` | Bonds network interfaces with netplan |
| `sys_bootloader` | Sets the kernel command line for GRUB or systemd-boot |
| `sys_chrony` | Replaces systemd-timesyncd with chrony |
| `sys_cpupower` | Sets the CPU frequency governor |
| `sys_disable_services` | Stops, disables and masks systemd units |
| `sys_disk_discover` | Assigns the data disks of a host to mount points from a layout |
| `sys_disk_init` | Partitions, formats and mounts data drives and mounts tmpfs ramdisks |
| `sys_docker` | Installs Docker Engine and the compose plugin |
| `sys_fail2ban` | Installs fail2ban and starts its service |
| `sys_hostname` | Sets the system hostname |
| `sys_kernel` | Installs custom kernel packages and picks the GRUB boot kernel with a trial boot |
| `sys_modprobe_blacklist` | Blacklists kernel modules and unloads them |
| `sys_network` | Adds a private network address to the netplan file of the host and applies it |
| `sys_packages` | Installs, purges and upgrades packages with apt or pacman |
| `sys_reboot` | Reboots the host and can stop systemd units first |
| `sys_resolved` | Configures systemd-resolved and links /etc/resolv.conf to it |
| `sys_ring_buffers` | Sets the RX and TX ring buffer sizes of network interfaces |
| `sys_rsyslog` | Keeps the messages of chosen programs out of the rsyslog files |
| `sys_swapoff` | Turns off swap |
| `sys_sysctl` | Sets kernel parameters in a sysctl file |
| `sys_tailscale` | Installs Tailscale and logs the node in |
| `sys_tailscale_tags` | Sets the tags of a Tailscale node through the Tailscale API |
| `sys_ufw` | Sets up the ufw firewall with default deny for incoming traffic |
| `sys_ufw_docker` | Makes ufw filter the published ports of Docker containers |
| `sys_unattended_upgrades` | Turns automatic security updates on or off |
| `sys_users` | Creates user accounts with their SSH keys and sudo rights |

## Install

Add the collection to your `requirements.yaml` and pin a tag:

```yaml
collections:
  - name: git+https://github.com/mindrunner/ansible-linux.git
    type: git
    version: v0.1.0
```

```sh
ansible-galaxy collection install -r requirements.yaml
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
