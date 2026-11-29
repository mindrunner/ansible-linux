# sys_nic_watchdog

Brings back a network card that dropped off the PCIe bus, without a reboot. Some cards do that now and then, for example the Intel I226-V with the igc driver ("PCIe link lost, device now detached"). A timer checks the card every minute; when the interface is gone, the kernel logged a lost link for it or the gateway stopped answering, the watchdog removes the PCI device and rescans the bus.

The role can also set the PCIe ASPM policy on the kernel command line, which keeps the link out of its power saving states, and send a Telegram message after each reset.

## Requirements

Runs on Ubuntu 24.04 and 26.04, on Debian 13 and on Arch Linux. The ASPM parameter is written to systemd-boot entries only; with GRUB, set it with `mindrunner.linux.sys_bootloader` instead.

`/usr/local/sbin/nic-watchdog --test-notify` sends a test message without a reset.

## Variables

- `sys_nic_watchdog_pci_address`: required. The card's PCI address, as `lspci -D` prints it.
- `sys_nic_watchdog_interface`: required. The card's interface name.
- `sys_nic_watchdog_boot_entries`: systemd-boot entries that get `pcie_aspm.policy=`.
- `sys_nic_watchdog_telegram_bot_token` and `sys_nic_watchdog_telegram_chat_id`: a bot and a chat for the message after a reset.

`ansible-doc -t role mindrunner.linux.sys_nic_watchdog` lists the variables.

## Example

```yaml
- name: Watch the onboard network card
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_nic_watchdog
      vars:
        sys_nic_watchdog_pci_address: "0000:00:05.0"
        sys_nic_watchdog_interface: ens5
```
