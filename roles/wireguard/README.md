# [Ansible role wireguard](#ansible-role-wireguard)

Configure WireGuard tunnels on systemd Linux hosts.

|GitHub|Issues|Pull Requests|Version|Downloads|
|------|------|-------------|-------|---------|
|[![github](https://github.com/buluma/ansible-role-wireguard/actions/workflows/molecule.yml/badge.svg)](https://github.com/buluma/ansible-role-wireguard/actions/workflows/molecule.yml)|[![Issues](https://img.shields.io/github/issues/buluma/ansible-role-wireguard.svg)](https://github.com/buluma/ansible-role-wireguard/issues/)|[![PullRequests](https://img.shields.io/github/issues-pr-closed-raw/buluma/ansible-role-wireguard.svg)](https://github.com/buluma/ansible-role-wireguard/pulls/)|[![Version](https://img.shields.io/github/release/buluma/ansible-role-wireguard.svg)](https://github.com/buluma/ansible-role-wireguard/releases/)|[![Ansible Role](https://img.shields.io/ansible/role/d/buluma/wireguard)](https://galaxy.ansible.com/ui/standalone/roles/buluma/wireguard/documentation)|

## [Example Playbook](#example-playbook)

This example is taken from [`molecule/default/converge.yml`](https://github.com/buluma/ansible-role-wireguard/blob/master/molecule/default/converge.yml). The Molecule workflow runs this scenario.

```yaml
---
- name: Converge wireguard
  hosts: all
  become: true
  vars:
    wireguard_interface: wg-molecule
    wireguard_addresses:
      - 192.0.2.1/32
    wireguard_private_key: "{{ ('WireGuard Molecule fixture' | hash('sha256'))[:32] | b64encode }}"
  tasks:
    - name: Configure the disposable WireGuard interface
      block:
        - name: Apply the WireGuard role
          ansible.builtin.import_role:
            name: ansible-role-wireguard
      rescue:
        - name: Read the test interface service journal
          ansible.builtin.command:
            argv:
              - journalctl
              - "--unit=wg-quick@{{ wireguard_interface }}.service"
              - --no-pager
              - --lines=30
          register: wireguard_test_journal
          changed_when: false

        - name: Report the WireGuard convergence failure
          ansible.builtin.fail:
            msg: "{{ ansible_failed_task.name }} failed. Service journal: {{ wireguard_test_journal.stdout_lines }}"
```

The machine needs to be prepared. In CI this is done using [`molecule/default/prepare.yml`](https://github.com/buluma/ansible-role-wireguard/blob/master/molecule/default/prepare.yml):

```yaml
---
- name: Prepare Molecule host
  hosts: all
  become: true
  gather_facts: false
  roles:
    - role: buluma.bootstrap
```

## Usage

Configures a WireGuard interface and its explicit peers on Linux with systemd, kernel WireGuard support, and a distribution package that provides `wg-quick@.service`. Run the role with fact gathering and privilege escalation.

| Variable | Default | Purpose |
| --- | --- | --- |
| `wireguard_interface` | `wg0` | Interface name, up to 15 characters. |
| `wireguard_packages` | `wireguard-tools` and the distribution IP routing package | Packages supplying WireGuard and routing tools. |
| `wireguard_addresses` | `[]` | Required list of local IPv4 or IPv6 interface addresses with prefix lengths. |
| `wireguard_listen_port` | `null` | Fixed UDP listen port for hosts that receive connections. |
| `wireguard_private_key` | Empty | Required WireGuard private key. Supply it from Ansible Vault or another secret store. |
| `wireguard_peers` | `[]` | Explicit peers. Each requires `public_key` and a list of CIDRs in `allowed_ips`. Optional fields are `preshared_key`, `endpoint`, and `persistent_keepalive` in seconds. |

Configuration is stored as root in `/etc/wireguard/<interface>.conf` with mode `0600` inside a `0700` directory. The role enables the systemd unit at boot and restarts it when the managed configuration changes. Apply tunnel changes over an independent management connection because restarting briefly interrupts the tunnel.

### Site-to-site and management access

The example configures a gateway with a remote site and a roaming management client. Set the vault-backed variables in inventory. Endpoint values are `host:port` or `[IPv6]:port`.

```yaml
- name: Configure the VPN gateway
  hosts: vpn_gateway
  become: true
  roles:
    - role: wireguard
      wireguard_private_key: "{{ vault_wireguard_gateway_private_key }}"
      wireguard_addresses:
        - 10.200.0.1/24
      wireguard_listen_port: 51820
      wireguard_peers:
        - public_key: "{{ wireguard_remote_site_public_key }}"
          allowed_ips:
            - 10.200.0.2/32
            - 192.168.40.0/24
          endpoint: vpn.example.net:51820
          persistent_keepalive: 25
        - public_key: "{{ wireguard_management_public_key }}"
          allowed_ips:
            - 10.200.0.10/32
```

On the remote site, configure the gateway peer with its public key and the gateway-side subnets in `allowed_ips`. Enable IP forwarding on site gateways, permit forwarding through their firewalls, and arrange return routes from each LAN. Allow inbound WireGuard UDP on listening endpoints. For host-only private management, configure the client to route the gateway's tunnel IP through its gateway peer and permit management traffic on the gateway's WireGuard interface.

This role owns the interface configuration. Manage forwarding, firewall policy, and LAN return routes separately.

### Private management with the firewall and openssh roles

This example gives a management client SSH access to a host over the tunnel. [buluma.firewall](https://github.com/buluma/ansible-role-firewall) opens SSH and the WireGuard UDP port with ufw or firewalld, and [buluma.openssh](https://github.com/buluma/ansible-role-openssh) configures sshd. Install both roles and the `ansible.posix` and `community.general` collections they use.

```yaml
- name: Configure private management access
  hosts: managed_hosts
  become: true
  roles:
    - role: buluma.wireguard
      wireguard_private_key: "{{ vault_wireguard_host_private_key }}"
      wireguard_addresses:
        - 10.200.0.1/24
      wireguard_listen_port: 51820
      wireguard_peers:
        - public_key: "{{ wireguard_management_public_key }}"
          allowed_ips:
            - 10.200.0.10/32
    - role: buluma.firewall
      firewall_services:
        - name: ssh
        - name: 51820
          protocol: udp
    - role: buluma.openssh
      openssh_password_authentication: "no"
      openssh_permit_root_login: prohibit-password
```

The management client then connects to `10.200.0.1` through its tunnel.

- Leave `openssh_listen_addresses` at its default of all addresses. If sshd listens only on the tunnel address, it fails to start at boot whenever it starts before `wg-quick@<interface>`, and a broken tunnel leaves no way in.
- buluma.firewall only opens ports. It cannot limit a port to the WireGuard interface or to a source address, so with this example SSH stays reachable on every interface. Keep `ssh` in `firewall_services`, because ufw blocks other incoming connections once it is enabled. To accept SSH only through the tunnel, replace the `ssh` entry with an interface rule managed outside these roles, such as `ufw allow in on wg0 to any port 22 proto tcp`, and apply it from a console in case it locks you out.
- On Rocky Linux and AlmaLinux 9 and 10 it needs buluma.firewall 26.12.1 or later; earlier versions select ufw there but install firewalld. It is tested on Debian, Ubuntu, Fedora, Rocky Linux and AlmaLinux.

The `management` Molecule scenario applies this combination and checks that the tunnel is up, that the active firewall allows SSH and the WireGuard port, and that sshd answers on the tunnel address: `molecule test -s management`.

### Test

Run the integration playbook from the role directory against a disposable systemd Linux host with WireGuard kernel support and working package repositories. The playbook checks input rejection, file permissions, live peer routes, and repeat-run idempotence.

```sh
ANSIBLE_ROLES_PATH=.. ansible-playbook -i <test-inventory> tests/converge.yml
```

## [Role Variables](#role-variables)

The default values for the variables are set in [`defaults/main.yml`](https://github.com/buluma/ansible-role-wireguard/blob/master/defaults/main.yml):

```yaml
---
wireguard_interface: wg0
wireguard_packages:
  - wireguard-tools
  - "{{ (ansible_facts.os_family == 'RedHat') | ternary('iproute', 'iproute2') }}"
wireguard_addresses: []
wireguard_listen_port: null
wireguard_private_key: ""
wireguard_peers: []
```

## [Requirements](#requirements)

- pip packages listed in [requirements.txt](https://github.com/buluma/ansible-role-wireguard/blob/master/requirements.txt).


## [Context](#context)

This role is part of many compatible roles. Have a look at [the documentation of these roles](https://buluma.github.io/) for further information.

Here is an overview of related roles:

![dependencies](https://raw.githubusercontent.com/buluma/ansible-role-wireguard/png/requirements.png "Dependencies")

## [Compatibility](#compatibility)

The Molecule workflow targets these [container images](https://hub.docker.com/u/buluma):

|container|tags|
|---------|----|
|[EL](https://hub.docker.com/r/buluma/docker-molecule-images)|10, 9|
|[Debian](https://hub.docker.com/r/buluma/docker-molecule-images)|all|
|[Fedora](https://hub.docker.com/r/buluma/docker-molecule-images)|44, 43|
|[Ubuntu](https://hub.docker.com/r/buluma/docker-molecule-images)|all|

The minimum version of Ansible required is 2.19.

If you find issues, please register them on [GitHub](https://github.com/buluma/ansible-role-wireguard/issues).

## [License](#license)

[Apache-2.0](https://github.com/buluma/ansible-role-wireguard/blob/master/LICENSE).

## [Author Information](#author-information)

[buluma](https://buluma.github.io/)
