# app_dl

Publishes the files of a directory over HTTP with Caddy, as a Compose project. Downloads and directory listings need one basic auth user, uploads with HTTP PUT another one. The image is Caddy with the WebDAV module, made from the official Caddy images at a pinned version.

## Requirements

Docker Engine with the compose plugin, for example from `mindrunner.linux.sys_docker`, and the collection `community.docker`. The host has to reach Docker Hub and the Go module proxy for the build. Caddy listens on port 80 without TLS, so put it behind a proxy that terminates TLS, or keep it on a private network.

## Variables

- `app_dl_download_htpasswd` and `app_dl_upload_htpasswd`: the bcrypt hashes of the two passwords. `caddy hash-password` prints one.
- `app_dl_dir`: where the project lives, `/opt/dl` by default. The files are served from its subdirectory `data`.
- `app_dl_user` and `app_dl_group`: the owner of the project, root by default. A name that does not exist yet becomes a system account with no login shell.
- `app_dl_previous_dirs`: earlier project directories. The role stops the project there and moves the first one to `app_dl_dir`, with its data, if that does not exist yet.
- `app_dl_caddy_image` and `app_dl_caddy_builder_image`: the official Caddy images the project builds on, by default at the version in `app_dl_caddy_version`. To pin them, set both to `name:tag@sha256:digest`.
- `app_dl_network_mode`: `host` to listen on port 80 of the host. By default the container is only on the network of its project.

`ansible-doc -t role mindrunner.linux.app_dl` lists the variables.

## Example

```yaml
- name: Serve build artifacts
  hosts: dl
  become: true
  roles:
    - role: mindrunner.linux.sys_docker
    - role: mindrunner.linux.app_dl
      vars:
        app_dl_network_mode: host
        app_dl_data_dirs:
          - releases
        app_dl_download_htpasswd: "$2a$14$..."
        app_dl_upload_htpasswd: "$2a$14$..."
```

Upload a file with `curl -u upload:<password> -T artifact.tar.gz http://<host>/releases/artifact.tar.gz`.
