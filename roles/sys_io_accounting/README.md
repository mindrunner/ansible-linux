# sys_io_accounting

Shows which cgroup reads and writes one disk, as Prometheus metrics. The role turns on IO accounting down to each login session, so a single SSH session that keeps a disk busy can be found, and a timer writes `cgroup_io_bytes_total{cgroup, op}` for the device behind one mount point into a textfile collector. Only cgroups that touched the device get a series; `cgroup="/"` is the total of the whole system, kernel threads included.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux, with cgroup v2 and Python 3. The textfile directory has to exist and be read by an exporter, for example `mindrunner.linux.ops_alloy`.

The kernel counts IO per whole device, so the mount point has to sit on one: a RAID, an LVM volume or a disk without partitions. For a file system on a partition the role writes no series.

## Variables

- `sys_io_accounting_mount`: required. A mount point on the device to watch.
- `sys_io_accounting_textfile_dir`: the textfile directory. It defaults to the shared `host_textfile_dir`.

`ansible-doc -t role mindrunner.linux.sys_io_accounting` lists the variables.

## Example

```yaml
- name: Export the IO on the data disk per cgroup
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_io_accounting
      vars:
        sys_io_accounting_mount: /srv
        sys_io_accounting_textfile_dir: /var/lib/node_exporter/textfile
```
