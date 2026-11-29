# sys_hdd_textfile

Writes the spin state and the temperature of hard disks as Prometheus metrics for the textfile collector of node_exporter or Grafana Alloy. A systemd timer runs the script every minute. It asks each disk with `smartctl -n standby`, which returns without waking a disk in standby: such a disk reports `hdparm_disk_state 0` and no temperature, a spinning one `hdparm_disk_state 1` and `hdparm_disk_temp` in degrees Celsius. With these two metrics you can see whether an array spins down.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The script needs `smartctl`, for example from `mindrunner.linux.sys_smartd`, and a metrics agent that reads the textfile directory.

## Variables

- `sys_hdd_textfile_dir`: the directory the textfile collector reads. It defaults to the shared `host_textfile_dir`, and without that to `/var/lib/alloy/textcollector`.
- `sys_hdd_textfile_drives`: the disks, as kernel names such as `sda`.

`ansible-doc -t role mindrunner.linux.sys_hdd_textfile` lists the variables.

## Example

```yaml
- name: Export the spin state of the array disks
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_smartd
    - role: mindrunner.linux.sys_hdd_textfile
      vars:
        sys_hdd_textfile_dir: /var/lib/prometheus/node-exporter
        sys_hdd_textfile_drives: [sda, sdb]
```
