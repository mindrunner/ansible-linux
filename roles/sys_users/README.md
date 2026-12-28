# sys_users

Creates user accounts and sets their SSH keys, and removes the accounts you name. On request the role also lets the admin group use sudo without a password, sets the root password and root's SSH keys, and gives every account an htop configuration.

The key handling is exclusive: an account's `authorized_keys` file ends up with the keys from your list and no others. A wrong list locks you out of that account.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. Needs the `ansible.posix` collection. On Arch Linux admin accounts go into `wheel`, and the role writes `/etc/sudoers.d/10-admin-group` so that group can use sudo. The groups you name have to exist.

## Variables

- `sys_users_accounts`: the accounts. Each item has a `username` and can have `groups`, `admin`, `shell` and `ssh_keys`. `ssh_keys: []` removes every key from the account's `authorized_keys`. Without `ssh_keys` the file stays as it is.
- `sys_users_admin_nopasswd_enabled`: set it to `true` to give the admin group passwordless sudo. The default is off, and the role then removes its sudoers file.
- `sys_users_root_password_hash`: a password hash for root. Without it the root password stays as it is.
- `sys_users_root_ssh_keys`: the keys of root, exclusive like those of the accounts. `[]` removes every key from root's `authorized_keys`. Unset, the file stays as it is.
- `sys_users_htoprc_src`: an htop configuration file on the controller. Accounts that have none get a copy.

- `sys_users_absent`: accounts to remove, with their home directory and the sudo rules in `/etc/sudoers.d` that name them.

An account you take off `sys_users_accounts` is not removed from the host. Name it in `sys_users_absent` for that.

`ansible-doc -t role mindrunner.linux.sys_users` lists the variables.

## Password-based sudo

Set `sys_users_become_user` to the SSH login name when Ansible uses that account for password-based sudo. List it once in `sys_users_accounts` with `admin: true`, leave `sys_users_admin_nopasswd_enabled` off and install passlib on the controller. Give each host its own random `ansible_become_password`. This supplies `sys_users_become_password`. An empty `sys_users_become_user` leaves the login password and installer rules alone.

Test console recovery before the first run. Leave the original login open. After it sets the password, the role removes rules that let the login run any command without a password in `90-cloud-init-users` and `90-netboot-admin`. It does the same for `sys_users_admin_group` in `/etc/sudoers`. Rules for specific commands stay in place.

On hosts with local accounts, set `sys_users_retire_empty_admin_group: wheel` to drop a stale rule for `wheel` in `/etc/sudoers`. Choose a group other than `sys_users_admin_group`. If the rule exists, the role checks for both primary and supplementary members before changing any accounts. It stops on a lookup error or if anyone belongs to the group. If the group is absent or empty, only its blanket NOPASSWD rule goes away. The role never deletes the group.

Check other sudoers drop-ins for local overrides. From a fresh login, test that passwordless sudo fails and Ansible can still become root.

## Example

```yaml
- name: Create the accounts
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_users
      vars:
        sys_users_accounts:
          - username: alice
            admin: true
            groups:
              - docker
            ssh_keys:
              - ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIexamplekeyexamplekeyexamplekeyexamplekey00 alice@example.com
        sys_users_admin_nopasswd_enabled: true
```
