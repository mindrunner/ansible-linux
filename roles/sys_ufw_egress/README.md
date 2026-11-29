# sys_ufw_egress

Keeps an ordered set of `ufw route` rules for one Docker network at the top of ufw's forward chain, for example to limit what the containers of that network may reach. `mindrunner.linux.sys_ufw_docker` only adds allow rules, in no fixed order; an egress limit needs its exceptions before its denies, and both above the host's route allows.

Each set has a name. Its rules carry the ufw comment `egress-<name>`, so the role only ever deletes and re-adds its own set, and several sets live next to each other. The set is applied again when a rule in it changes or when ufw lost one of its rules, for example after `ufw reset`.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. ufw has to be installed and enabled, for example by `mindrunner.linux.sys_ufw`, and Docker's forwarding filtered through ufw by `mindrunner.linux.sys_ufw_docker`.

The block of `sys_ufw_docker` sends packets to ufw's route rules before its check for established connections, so the rules also see reply packets. Write them so replies still pass; replies go to ephemeral ports, 32768 and up.

## Variables

- `sys_ufw_egress_name`: required. The name of the set.
- `sys_ufw_egress_rules`: required. The rules in order, each as the arguments of `ufw route`.

`ansible-doc -t role mindrunner.linux.sys_ufw_egress` lists the variables.

## Example

```yaml
- name: Limit what the app network may reach
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_ufw
    - role: mindrunner.linux.sys_ufw_docker
    - role: mindrunner.linux.sys_ufw_egress
      vars:
        sys_ufw_egress_name: app
        sys_ufw_egress_rules:
          - allow from 172.30.0.0/16 to 192.0.2.53 port 53 proto udp
          - deny from 172.30.0.0/16 to 192.0.2.0/24
          - deny from 192.0.2.0/24 to 172.30.0.0/16
```
