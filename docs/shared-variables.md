# Shared variables

Some values are the same for every role on a host. They have collection-wide names with the prefix `host_`. No role defines them. A role that needs one maps it onto a variable of its own in `defaults/main.yaml`, so you can set the shared variable once and still override it for one role.

| Variable | Type | Default | Meaning | Read by |
|---|---|---|---|---|
| `host_ssh_port` | int | `22` | Port of the SSH server. | `ops_exposure_scan`, `sys_sshd`, `sys_ufw` |
| `host_textfile_dir` | path | `/var/lib/alloy/textcollector`, the directory of `ops_alloy` | Directory of the Prometheus textfile collector, where roles write their `.prom` files. | `ops_alloy`, `ops_exposure_scan`, `ops_log_archive`, `sys_hdd_textfile`, `sys_io_accounting`, `sys_xfs_quota` |
