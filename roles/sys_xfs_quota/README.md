# sys_xfs_quota

Keeps the XFS project quota files `/etc/projects` and `/etc/projid` in line with a list of projects, and exports the used space and the limits of each project on one mount as Prometheus metrics: `node_xfs_project_used_bytes`, `node_xfs_project_soft_limit_bytes` and `node_xfs_project_hard_limit_bytes`, with the labels `mountpoint` and `project`. A limit of 0 means none.

The role does not tag files and does not set limits. Both stay manual, so a limit can change at any time without a run of the role:

```sh
xfs_quota -x -c 'project -s <name>' <mount>
xfs_quota -x -c 'limit -p bhard=<size> <name>' <mount>
```

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The file system is XFS and mounted with the option `prjquota`; the role does not touch `/etc/fstab`. An exporter has to read the textfile directory, for example `mindrunner.linux.ops_alloy`.

## Variables

- `sys_xfs_quota_mount`: required. The XFS mount point.
- `sys_xfs_quota_projects`: the projects, as items with `name`, `id` and `path`.
- `sys_xfs_quota_textfile_dir`: the textfile directory. It defaults to the shared `host_textfile_dir`.

`ansible-doc -t role mindrunner.linux.sys_xfs_quota` lists the variables.

## Example

```yaml
- name: Export the project quotas of /srv
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_xfs_quota
      vars:
        sys_xfs_quota_mount: /srv
        sys_xfs_quota_projects:
          - name: media
            id: 10
            path: /srv/media
        sys_xfs_quota_textfile_dir: /var/lib/node_exporter/textfile
```
