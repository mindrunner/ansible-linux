# sys_kernel

Installs custom kernels built by the `ops_kernel_build` role and picks the kernel GRUB boots. By default, a release that is not running yet gets a one-time trial boot, so a kernel that hangs falls back to the old one on the next power cycle. The role never reboots and always keeps a distribution kernel as the fallback. With `sys_kernel_distro_cleanup_enabled` it removes the kernel metapackages and the older distribution kernels, so they no longer fill /boot.

## Requirements

Runs on x86_64 hosts with Ubuntu 24.04 or 26.04 or Debian 13 that boot with GRUB and have Secure Boot off. The custom kernels are not signed for shim. The role checks this before it changes anything.

The kernels come from an HTTP artifact store as `linux-<release>-amd64.tar`, the archive `ops_kernel_build` publishes.

## Variables

- `sys_kernel_default`: the release to boot, such as `6.18.65-custom1`, or `distro` to go back to the newest distribution kernel.
- `sys_kernel_permanent_enabled` (default `false`) saves the target on the first run when enabled. Use it after testing the release on a canary. If the host fails to boot, select a rescue kernel manually in GRUB.
- `sys_kernel_keep_previous_enabled` (default `false`) protects one installed custom kernel outside the requested releases from cleanup. The role prefers the running kernel, then the newest remaining release with a GRUB entry. This option never downloads a rescue image and has no effect in `distro` mode.
- `sys_kernel_releases`: more releases to keep installed, so a switch needs no download.
- `sys_kernel_download_url`, `sys_kernel_download_user`, `sys_kernel_download_password`: the artifact store.
- `sys_kernel_source_name`: has to match `ops_kernel_build_source_name` of the build.
- `sys_kernel_distro_cleanup_enabled`: purge the distribution kernel metapackages (`linux-generic`, `linux-image-amd64`, ...) and every distribution kernel except the running one, the newest one and the ones GRUB's saved and pending entries boot. Off by default.

`ansible-doc -t role mindrunner.linux.sys_kernel` lists all variables.

With the default trial policy a new release takes two runs. The first run installs it and arms the trial boot. After you reboot into it, the second run makes it the saved default. If the host came back on the old kernel, the trial failed and the saved default is unchanged.

With `sys_kernel_distro_cleanup_enabled`, a distribution kernel that was the saved default stays until the custom kernel has taken its place, so cleanup can remove it on a later run if a newer distribution kernel is available.

The helper `/usr/local/sbin/sys-kernel --source-name <name> state` prints the running kernel, the GRUB entries and the saved and pending boot entries as JSON.

## Example

```yaml
- name: Boot a custom kernel
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.sys_kernel
      vars:
        sys_kernel_default: 6.18.65-custom1
        sys_kernel_download_url: https://artifacts.example.com/kernel
```
