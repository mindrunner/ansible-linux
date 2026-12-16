# Shared variables

Some values are the same for every role on a host. They have collection-wide names with the prefix `host_`. No role defines them. A role that needs one maps it onto a variable of its own in `defaults/main.yaml`, so you can set the shared variable once and still override it for one role.

| Variable | Type | Default | Meaning | Read by |
|---|---|---|---|---|
| `host_caddy_version` | str | `2.11.9`, the Caddy release of this collection | Caddy release for every role that runs Caddy. | `app_caddy`, `app_dl` |
| `host_ssh_port` | int | `22` | Port of the SSH server. | `sys_sshd`, `sys_ufw` |
| `host_textfile_dir` | path | `/var/lib/alloy/textcollector`, the directory of `ops_alloy` | Directory of the Prometheus textfile collector, where roles write their `.prom` files. | `ops_alloy`, `ops_exposure_scan`, `sys_hdd_textfile`, `sys_io_accounting`, `sys_xfs_quota` |
