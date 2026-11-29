# sys_swap

Creates a swap file, turns it on, adds it to `/etc/fstab` and sets `vm.swappiness` in `/etc/sysctl.d/99-swapfile.conf`. The role never touches a file it did not make: it fails if the path holds a file that is not swap or a swap file of another size. To resize, turn the swap off and remove the file first.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The role allocates the file with `fallocate`, so the file system has to accept a preallocated file as swap; swapon(8) says XFS does since Linux 4.18. Collection `ansible.posix`.

## Variables

Nothing has to be set. The defaults create a 1 GiB `/swapfile` and set a swappiness of 60.

- `sys_swap_path`: where the swap file goes.
- `sys_swap_size_mb`: its size in MiB.
- `sys_swap_swappiness`: `vm.swappiness`.

`ansible-doc -t role mindrunner.linux.sys_swap` lists the variables.

## Example

```yaml
- name: Add 4 GiB of swap
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_swap
      vars:
        sys_swap_size_mb: 4096
        sys_swap_swappiness: 10
```
