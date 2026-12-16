# ops_alloy

Installs Grafana Alloy and writes its configuration. On Ubuntu and Debian the package comes from Grafana's apt repository, on Arch Linux from the distribution. Alloy collects the metrics of the host, scrapes the exporters you list and sends the series to your Prometheus remote write endpoints. With a Loki target it also ships the journal. It can ship container logs and take OTLP as well.

## Requirements

Runs on Ubuntu 24.04 and 26.04 and on Debian 13, where the host has to reach `apt.grafana.com`, and on Arch Linux.

Grafana's package and the Arch Linux package `grafana-alloy` name things differently:

| | Ubuntu, Debian | Arch Linux |
|---|---|---|
| Unit and account | `alloy` | `grafana-alloy` |
| Configuration | `/etc/alloy/config.alloy` | `/etc/grafana-alloy/config.alloy` |
| Environment | `/etc/default/alloy` | `/etc/default/grafana-alloy` |

On Arch Linux the role also creates the group `alloy` and adds `grafana-alloy` to it, so roles that write into the textfile directory as members of `alloy` work the same on every distribution. Arch Linux only has the newest Alloy, so `ops_alloy_version` is empty there by default and must stay empty.

Container logs need Docker on the host, for example from `sys_docker`.

## Variables

Nothing has to be set. Without a target Alloy collects metrics and sends them nowhere.

- `ops_alloy_prometheus_targets`: remote write endpoints, each with `name`, `url`, `username` and `password`. The name ends up in a component name, so use letters, digits and underscores only.
- `ops_alloy_loki_targets`: Loki push endpoints with the same keys. Alloy ships the journal once you list one.
- `ops_alloy_journal_drop_selectors`: journal lines that stay out of Loki, as LogQL selectors with optional line filters, such as `{unit="noisy.service"} !~ "WARN|ERROR"`. They stay in the journal.
- `ops_alloy_external_labels`: labels for every series and every log line, such as the name of a cluster. Alloy also sets `hostname` and `instance` to `ops_alloy_hostname`, which is the inventory name unless you change it.
- `ops_alloy_scrape_targets`: exporters to scrape, each with `job_name` and `targets`.
- `ops_alloy_drop_metrics`, `ops_alloy_drop_labels`: regular expressions for metrics and labels that should not be sent.
- `ops_alloy_unix_systemd_full_state_units_regex`: with the systemd collector on, which is the default, only the state `failed` of each unit is sent. Units that match this expression send every state.
- `ops_alloy_docker_logs_enabled`: ship container logs through the Docker API. For that the `alloy` user joins the `docker` group.
- `ops_alloy_otel_enabled`: an OTLP receiver on 127.0.0.1. Its traces go to `ops_alloy_tempo_endpoint`.
- `ops_alloy_custom_args`: flags of the Alloy process. By default they bind Alloy's HTTP server to 127.0.0.1.
- `ops_alloy_version`: the version of the package. On Ubuntu and Debian it defaults to a tested release of Grafana's repository; set it to `""` to take whatever the repository has.
- `ops_alloy_upgrade_enabled`: every run upgrades the package to the newest version in the repository. On Ubuntu and Debian that needs `ops_alloy_version: ""`, because the default pins a version there. Without it and without a pin, the role installs the package once and leaves its version alone.

Your targets' passwords are in the configuration, which is why only root and the group `alloy` can read it (mode 0640).

The textfile collector reads `ops_alloy_textfile_dir`, which defaults to the shared `host_textfile_dir` and without that to `/var/lib/alloy/textcollector`. This role creates the directory for the user and group `alloy` with mode 2775, so an account has to be in the group `alloy` to write there. It also writes `/etc/tmpfiles.d/alloy-textfile.conf`, so systemd-tmpfiles creates the directory with the same owner and mode at every boot; a directory under `/tmp` would otherwise be missing after a reboot until the next run of the role. Other roles of this collection that write metric files take the directory as `<role>_textfile_dir`, which also defaults to `host_textfile_dir`, and the group as `<role>_textfile_group`.

Docker's configuration is left alone. If your containers log through Docker's journald driver, their lines come in with the journal and get a `container` label.

`ansible-doc -t role mindrunner.linux.ops_alloy` lists the variables.

## Example

```yaml
- name: Ship metrics and logs
  hosts: all
  become: true
  roles:
    - role: mindrunner.linux.ops_alloy
      vars:
        ops_alloy_external_labels:
          cluster: example
        ops_alloy_prometheus_targets:
          - name: main
            url: https://prometheus.example.com/api/v1/write
            username: writer
            password: "{{ vault_prometheus_password }}"
        ops_alloy_loki_targets:
          - name: main
            url: https://loki.example.com/loki/api/v1/push
            username: writer
            password: "{{ vault_loki_password }}"
```
