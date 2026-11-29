# sys_syncthing

Installs Syncthing for one user. On request the role also enables the system unit `syncthing@<user>.service`, opens the Syncthing ports in ufw, publishes the GUI on the tailnet with `tailscale serve`, and turns off relays, discovery and NAT port mapping so that the devices sync only over the tailnet. The role does not touch folders or devices; it changes the settings it names through `syncthing cli` and leaves the rest of the configuration alone.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The GUI and tailnet settings need a running Syncthing of the user, as a system unit (`sys_syncthing_manage_service`) or a user unit, and `sys_syncthing_tailscale_serve` needs Tailscale on the host. Collection `community.general` for ufw.

## Variables

- `sys_syncthing_user`: the user that runs Syncthing. Required.
- `sys_syncthing_manage_service`: enable the system unit for that user.
- `sys_syncthing_tailscale_serve` and `sys_syncthing_tailnet_only`: the tailnet settings.

`ansible-doc -t role mindrunner.linux.sys_syncthing` lists the variables.

## Example

```yaml
- name: Run Syncthing for alice
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_syncthing
      vars:
        sys_syncthing_user: alice
        sys_syncthing_manage_service: true
```
