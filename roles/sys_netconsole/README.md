# sys_netconsole

Sends the kernel's messages to another host over UDP with netconsole, or receives them there. A crash or a hang then still leaves a log on the receiver after the sender's disk is gone. A receiver runs socat and writes what arrives into its journal.

## Requirements

Runs on Ubuntu 26.04, on Debian 13 and on Arch Linux. The kernel needs the `netconsole` module. The receiver's firewall has to let the UDP port in from the sender.

The sender picks its network card by MAC address. Linux documents that from 6.15 on; the Debian 13 kernel 6.12 has it too. The Ubuntu 24.04 kernel 6.8 does not, and `modprobe netconsole` fails there with "No such device". A receiver works on Ubuntu 24.04 as well.

netconsole binds to the network card when the module loads. If the card goes away and comes back, for example after a PCI rescan, restart `netconsole.service`.

## Variables

- `sys_netconsole_mode`: required, `sender` or `receiver`.
- `sys_netconsole_local_mac` and `sys_netconsole_remote_ip`: required on a sender. The card is found by its MAC address, so a renamed interface keeps working.
- `sys_netconsole_remote_mac`: the receiver's MAC address, or its gateway's. Without it the sender uses broadcast.
- `sys_netconsole_receiver_identifier`: the journal identifier on the receiver, for `journalctl -t`.

`ansible-doc -t role mindrunner.linux.sys_netconsole` lists the variables.

## Example

```yaml
- name: Send kernel messages to the log host
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_netconsole
      vars:
        sys_netconsole_mode: sender
        sys_netconsole_local_mac: "52:54:00:12:34:56"
        sys_netconsole_remote_ip: 192.0.2.10

- name: Receive kernel messages
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_netconsole
      vars:
        sys_netconsole_mode: receiver
        sys_netconsole_receiver_identifier: netconsole-web1
```
