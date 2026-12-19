# Changelog

## 5.4.0 (2026-12-19)

This release syncs every role from the merged state of its source repository (the default branch, not local checkouts). 85 roles changed: 29 with role changes, listed below, and 56 with regenerated documentation only.

**Changes:**

- `mysql`:
  - MariaDB servers are detected at run time, and their databases and users are now managed with the `ansible.mariadb` collection (new collection dependency, `>=6.0.0`). MySQL servers keep using `ansible.mysql`.
  - MySQL 8.4 is supported: the root password is set with `caching_sha2_password`.
  - The role automates the server through PyMySQL.
  - The role ships its own `mysql_server_engine` module in `library/` for the server detection.
- `backup`, `restore`, `roundcubemail` and `zabbix_server`: SQL backups, restores and schema imports are routed to `ansible.mariadb` or `ansible.mysql` by the detected server engine. `roundcubemail` and `zabbix_server` also use PyMySQL for their database steps.
- `fish`: repository keys that are expired or revoked are rejected before the repository is configured. The EL 7 and Fedora 28-30 repository mappings are removed, because those repositories have no fish builds.
- `nodejs`: switching between legacy NodeSource repository versions works again.
- `openjdk`: RPM repository keys are imported from verified local files. The EL repository mappings are fixed for AlmaLinux 8, CentOS 8 and 9, and RHEL 8.
- `perforce`: on SUSE, the role uses the configured Python interpreter.
- `telegraf`: the SUSE repository mappings are fixed.
- `zabbix_repository`: Zabbix keys are verified before the repository is installed.
- `bind`, `datadog`, `git`, `lemp_stack`, `rclone` and `sonarqube`: facts are read from `ansible_facts` instead of injected top-level variables, which ansible-core deprecates. Variable names and defaults are unchanged.
- `anaconda`, `mediawiki`, `moodle`, `postgresql_replication` and `zabbix_web`: only their `requirements.yml` changed (test and core dependency updates). `postgresql_replication` now pins its deb822 PostgreSQL dependency.
- `glusterfs`: the source role now installs a patched fork of `gluster.gluster` from git (version `1.0.3-buluma.1`). A collection cannot depend on a git source, so this collection keeps `gluster.gluster >=1.0.0` from Galaxy, as before, and does not include that patch.
- `htpasswd`, `jitsi`, `netdata`, `rsyslog`, `sensu` and `wireguard`: documentation only (`meta/preferences.yml` and README). `netdata` lists its tested platforms again. `wireguard` documents the private management example with the `firewall` and `openssh` roles, which now runs on Rocky Linux and AlmaLinux too.
- Regenerated documentation only: `azure_cli`, `bamboo`, `bareos_fd`, `beats`, `buildkit`, `centos_base`, `crowd`, `demo`, `dhcpd`, `digitalocean_agent`, `docker`, `drush`, `elasticsearch`, `enpass`, `erlang`, `etherpad`, `gimp`, `gitlab`, `gitlab_runner`, `haproxy`, `irslackd`, `jenkins`, `jira`, `kernel`, `kibana`, `local`, `logstash`, `mailhog`, `mate`, `maven`, `memcached`, `metricbeat`, `mssql`, `nfs`, `nsswitch`, `nvim`, `obsproject`, `owncloud`, `postfix`, `rabbitvcs`, `remi`, `revealmd`, `rpmfusion`, `ruby_gems`, `rundeck`, `security`, `tfe`, `tomcat`, `transmission`, `update_pip_packages`, `vagrant`, `varnish`, `vault_configuration`, `vector`, `virtualbox`, `xinetd`.
- Collection tooling: `UPDATING.sh` now copies each role's `library/` directory, except `f5ansible`, whose vendored F5 modules are not used by its tasks. `check_modules.py` accepts modules from a role's own `library/`.

**Not tested:** none of these copies have run on real hosts from this collection. Each source role's Molecule run is the evidence.

## 5.3.1 (2026-12-19)

**Fixes:**

- `firewall` (26.12.1): on Rocky Linux, AlmaLinux, and RHEL/CentOS Stream 9 and 10, the role now selects firewalld instead of ufw, which those systems do not ship. Before, it installed firewalld and then failed with "Failed to find required executable ufw". This fixes the known issue listed in 5.3.0. Any platform without a more specific entry now falls back to its OS family (RedHat and Suse use firewalld) before the ufw default, so SLES and openSUSE Tumbleweed also get firewalld; those two are not covered by CI. Debian, Ubuntu, Alpine, Fedora, CentOS/RHEL 7-8 and openSUSE Leap keep the backend they had.

**Not tested:** the role has not run on real hosts from this collection. Its Molecule run, which applies firewalld rules for real on Rocky and AlmaLinux 9 and 10, is the evidence.

## 5.3.0 (2026-12-19)

**Changes:**

- `firewall` (26.12.0): opt-in forwarding between interfaces, for example a WireGuard site-to-site gateway. It is off by default, and with default variables the role behaves exactly as before.
  - **New variables:**
    - `firewall_forwarding`: a list of `{interfaces: [A, B]}`. Each pair is forwarded both ways.
    - `firewall_forwarding_zone`: firewalld only, default `internal`.
    - `firewall_forwarding_ipv4` and `firewall_forwarding_ipv6`: set the kernel forwarding values through `ansible.posix.sysctl`. Both default to `false`.
  - **How each backend does it:**
    - ufw: route rules
    - firewalld: the interfaces join the forwarding zone
    - iptables: FORWARD accept rules before the existing reject
  - **Known limits:**
    - with firewalld, the forwarded interfaces get that zone's inbound rules, and `firewall_services` still applies only to the default zone
    - removing a pair from the list does not remove its existing rules
    - there is no NAT/masquerade

**Known issue:** on Rocky Linux, AlmaLinux, and RHEL/CentOS Stream 9 and 10, the `firewall` role selects ufw instead of firewalld and fails ("Failed to find required executable ufw"). This was already the case in earlier releases. A fix is in progress.

**Not tested:** the role has not run on real hosts from this collection; its Molecule run is the evidence. Since #44, that run applies ufw and firewalld rules for real.

## 5.2.1 (2026-12-19)

**Fixes:**

- `bitbucket`: installs failed on every platform because the role pinned Bitbucket 10.2.8, and the alvistack repositories only keep the newest 10.2 patch. The pin is now 10.2.11. The source role now has a daily workflow that opens a pull request for each new patch, so later bumps reach this collection with each sync. This copy also picks up the source role's changes since the 4.0.0 sync:
  - opensuse keys are fetched over https, and apt keys are checked against a pinned fingerprint (ANS-60)
  - unsupported repository platforms are rejected early with a message
  - Yum version locks are replaced with DNF version locks (ANS-95)
  - regenerated documentation
- `debug`: the variable dump no longer uses the internal `vars` dictionary, which is deprecated and removed in ansible-core 2.24. Output now appears under `msg` instead of `vars`. A user variable named exactly like a fact key is left out of the dump.
- `grafana` (v0.3.1):
  - with `grafana_use_provisioning: false`, `jsonData` and `secureJsonData` are now passed through when datasources are created via the API
  - grafana.net dashboards are downloaded with `get_url` instead of `curl`
  - the temporary directory on the controller is removed after every run, including failed ones

**Not tested:** these copies have not run on real hosts from this collection; each source role's Molecule run is the evidence.

## 5.2.0 (2026-12-19)

**New roles:**

- `grafana`: installs and configures Grafana, synced from [buluma/ansible-role-grafana v0.3.0](https://github.com/buluma/ansible-role-grafana/releases/tag/v0.3.0). Its Molecule run on 14 platforms (AlmaLinux/Rocky 8-10, Debian 12-13, Fedora 43-45, Ubuntu 22.04/24.04/26.04) checks Grafana health, VictoriaMetrics (prometheus type) and InfluxDB datasource provisioning, dashboard provisioning, and idempotence.
- `wireguard`: configures a WireGuard interface with explicitly listed peers (site-to-site tunnels and private management access), synced from [buluma/ansible-role-wireguard 26.12.0](https://github.com/buluma/ansible-role-wireguard/releases/tag/26.12.0). Interface and peer settings are validated before anything is written, so values cannot inject extra `wg-quick` directives. The role owns only the interface: IP forwarding, firewall policy and LAN return routes are managed separately. Its Molecule run on 11 platforms (AlmaLinux/Rocky 9-10, Debian 12-13, Fedora 43-44, Ubuntu 22.04/24.04/26.04) checks the running key pair, listen port, peer, address and routes, the rejection of injected directives, and idempotence. It does not send traffic through a tunnel.
- New collection dependency `community.grafana` (>=3.0.0). The role uses it to create datasources through the API when `grafana_use_provisioning: false`.

**Not tested:** neither role has run on real hosts from this collection; each role's Molecule run is the evidence. Known `grafana` limits: grafana.net dashboard downloads use `curl` on the controller and leave a temporary directory there, and the API datasource path does not pass `jsonData`.

## 5.1.1 (2026-11-22)

**Fixes:**

- `postgres`: creating a user with `postgres_users[].db` failed with "Unsupported parameters ... db" because community.postgresql 5.0.0 removed the `db` alias from `postgresql_user`. The role passes `login_db` now, which earlier community.postgresql releases also accept. The role variable is unchanged.

## 5.1.0 (2026-11-21)

**Changes:**

- Repository and signing key hardening in nine roles: `crun`, `fish`, `netdata`, `nodejs`, `openjdk`, `perforce`, `telegraf`, `virtualbox` and `zabbix_repository`. Repository, key and release package URLs that used plain http are https now (opensuse, perforce, virtualbox, zabbix, telegraf's opensuse Go repositories, fish's OBS repository and Launchpad PPA, NodeSource's old EL path, the okay.com.mx rpm in netdata).
- Keys are checked before they are trusted. The key is downloaded to a private temporary directory and refused unless it holds exactly the pinned fingerprint (`zabbix_repository`: only the four known keys). Only that key is then exported from a temporary keyring and installed, so apt and rpm never see anything else from the download. Key file names and locations are unchanged, so existing installs are updated in place. The temporary gpg-agent is stopped before cleanup. `rpm_key` now imports the verified local file. The apt and rpm hosts need `gpg`, the roles install `gnupg` or `gnupg2` where they did not before.
- `telegraf`: new variables `telegraf_apt_gpgkey`, `telegraf_gpgkey_fingerprint`, `telegraf_zypper_gpgkey` and `telegraf_zypper_gpgkey_fingerprint`. The default openSUSE repository no longer uses `auto_import_keys`, a user supplied `telegraf_zypper_baseurl` still does. The pinned OBS key expires on 2027-11-16.
- `netdata`: new variable `netdata_epel_repo_gpg_key_fingerprints` for the optional EPEL setup, the EPEL key is imported with its fingerprint checked.
- `nodejs`: the NodeSource apt key is checked against `6F71F525282841EEDAF851B42F59B5F99B1BE0B4` and installed as before, the RPM keys `2E55207A95D9944B0CC932615DDBE8D434FA74DD` (18.x to 20.x) and `242B813831AF09562B6C46F76B88DA4E3AF28A14` (22.x and later) are pinned. The last one has no independent source, it is trusted because it verifies the packages in the repository.
- `fish`: the OBS key (`24A63B31CAB41B33EC48801E2CE2AC08D880C8E4`) and the Ubuntu PPA keys are checked and exported the same way, EL release 3 is not covered by CI.
- `crun`: the changed tasks are in files the role does not include, so they have no effect yet.
- Synced from the merged state of the source repositories, not from local checkouts.

**Not tested:** none of the changes ran on real hosts from this collection, each role's Molecule run is the evidence. The Suse paths, CentOS/RHEL 7 (gpg 1.x has no `--show-keys`) and the datadog Windows hardening from 5.0.0 are not covered by CI.

## 5.0.0 (2026-11-21)

**Breaking changes:**

- `vault_configuration`: no default TLS certificate and private key any more. Every `tcp` listener without `tls_disable: true` must set `tls_cert` or `tls_cert_file`, and `tls_key` or `tls_key_file`, otherwise the role fails and names the listener. The old default key was public, so rotate it if you ran the role with it.
- `fish`: the default release is now 4. The release 4 repository has no EL builds, so on EL hosts the role fails early with a message. Set `fish_release_version: 3` there. Release 3 on EL 9 now works (Rocky and AlmaLinux are mapped), release 3 on EL 10 and on Fedora 42 and later stops with a message.
- `nodejs`: the default is now Node.js 26.x (was 20.x, end of life). Versions 22.x and later use NodeSource's `nodistro` RPM repository on EL, 18.x to 20.x keep the release rpm. Pin `nodejs_version` to keep your major.
- `datadog`: re-vendored from upstream 4.21.0 to 5.6.0. Python 2, Agent 5, Ansible older than 2.10 and older Amazon Linux 2 and CentOS are no longer supported. Variables removed: `datadog_inject_apm_flavor`, `datadog_ignore_old_centos_python3_error`, `datadog_apm_instrumentation_languages`, the Docker APM injection variables and `datadog_agent5_*_repo`. Added: `datadog_apm_instrumentation_libraries`, `datadog_installer_*`, `datadog_windows_skip_install`, `datadog_windows_force_reinstall` and new GPG key variables. See the role README for the full list.

**Changes:**

- `datadog`: the copy in 4.0.0 still had `win_ansible.builtin.shell`, a module name that does not exist, in its Windows tasks. Hosts running those tasks failed with "couldn't resolve module/action". It also has two local hardenings: `no_log` on the single step instrumentation tasks when `datadog_installer_auth` is set, and a Windows remote-update check that only trusts a Datadog-signed `datadog-installer.exe` under Program Files\Datadog (switch off with `datadog_remote_update_verify_installer: false`). Not yet tested on a Windows host.
- `solr`: Solr 10 is supported with `solr_version: "10.1.0"` and Java 21 or newer installed first. It is started in standalone (user-managed) mode through a systemd drop-in and its cores are created with `--solr-url`. The default stays 9.11.0. The major version was compared as a string, so `'10' >= '5'` was false, that is fixed. The Nashorn jar is 15.7.
- `tomcat`: instances accept Tomcat 10.1 and 11 (11.0.29) and download their own major version (before, every instance downloaded the global `tomcat_version`). The default stays 9 (9.0.124), 10.1 is 10.1.62. Java needed: 9 runs on 8 and newer, 10.1 on 11 and newer, 11 on 17 and newer.
- `openjdk` and `crun`: the opensuse alvistack and Adoptium apt keys are fetched over https and installed only if their fingerprint is the listed id. `bamboo`: opensuse URLs use https.
- `bareos_fd` and `users`: the test keys are generated for every run instead of being committed. The role code is unchanged.
- Updated pinned versions: docker_compose 5.8.0, firefox 160.0.1, gitea 28.4.0, gitlab 19.6.1, kubernetes 1.37, netdata 2.13.0, sonarqube 26.11.0.134175, vector 0.62.0 (the deb now comes from GitHub releases), victoriametrics 1.156.0 and irslackd 0ccfdc3.
- CI: the collection tests now also run on ansible-core 2.19, the declared minimum, and check that every module the roles call resolves, including those in files loaded with `include_tasks`, which `--syntax-check` skips.
- Synced from the merged state of the source repositories, not from local checkouts. `redmine_1` is unchanged.

## 4.0.0 (2026-11-20)

**Breaking changes:**

- `apt_repository`: items in `apt_repositories` now use `name`, `uris`, `suites`, `components`, `types`, `architectures`, `signed_by` and `state`. The old `repo` and `validate_certs` keys are no longer supported, and the role fails with a message that says how to convert. A PPA is now a normal repository with its URI and an explicit key. Remove the old one-line source files by hand before upgrading, otherwise a repository is listed twice.
- `bitbucket`: `bitbucket.properties` is now written with mode 0600 instead of 0644, which is the mode Bitbucket applies to it.

**Changes:**

- Replaced `ansible.builtin.apt_repository`, deprecated in ansible-core and removed in 2.25, with `ansible.builtin.deb822_repository` in 27 roles: apt_repository, azure_cli, bareos_repository, beats, bitbucket, code, crun, datadog, docker_ce, elastic_repo, enpass, firefox, fish, gitlab, hashicorp, influxdb2, jenkins, jitsi, kubernetes, mssql, nodejs, npm, openjdk, perforce, sensu, varnish and virtualbox. They install `python3-debian` on Debian and Ubuntu targets, remove the sources and keys that earlier versions wrote, and refresh the apt cache when a repository changes.
- Set `min_ansible_version` to 2.19 in every role, matching the collection, except `redmine_1`, whose source repository is archived.
- Updated pinned versions: terraform 1.17.2, vault 2.2.2, telegraf 1.40.3, go 1.27.4, maven 3.10.1, drush 13.8.1, cfssl 1.7.2, daemonize 1.7.8, tree-sitter 0.27.2, etherpad 3.3.20, kernel 6.12.118, ruby 4.0.10 and ocis 8.2.3.
- Replaced injected fact variables with `ansible_facts[...]` in virtualbox and python_pip, and silenced a harmless ansible-lint warning on the templated `types` value in the migrated roles.
- Synced all roles from their source repositories again (236 roles).

## 3.0.0 (2026-11-13)

**Breaking changes:**

- Requires ansible-core 2.19 or newer.
- Removed roles whose source repositories are archived or deleted: artifactory, atom, bios_update, blender, borgbackup, brightbox_ruby, bugzilla, buildah, cassandra, checkmk_agent, cloud_init, cobbler, containers_common, cve_2021_44228, desktop, digitalocean, docker_arm, docker_services, dryrun, eclipse, ecr_container_build, envoy, foreman.
- Roles with hyphens in their source name now use underscores: `digitalocean_agent`, `lemp_stack`, `netiq_sentinel_syslog_event_source`, `redmine_1`.
- Roles depending on other buluma roles now use the copies inside this collection (`buluma.roles.<role>`) instead of standalone Galaxy roles.

**Changes:**

- Synced all roles from their source repositories (236 roles, up from 73).
- Declared all required collections in galaxy.yml with minimum versions.
- Collection is published to Galaxy only when a GitHub release is published.
