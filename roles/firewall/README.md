# [Ansible role firewall](#ansible-role-firewall)

Manage firewall ports on all (known) Linux operating systems.

|GitHub|Issues|Pull Requests|Version|Downloads|
|------|------|-------------|-------|---------|
|[![github](https://github.com/buluma/ansible-role-firewall/actions/workflows/molecule.yml/badge.svg)](https://github.com/buluma/ansible-role-firewall/actions/workflows/molecule.yml)|[![Issues](https://img.shields.io/github/issues/buluma/ansible-role-firewall.svg)](https://github.com/buluma/ansible-role-firewall/issues/)|[![PullRequests](https://img.shields.io/github/issues-pr-closed-raw/buluma/ansible-role-firewall.svg)](https://github.com/buluma/ansible-role-firewall/pulls/)|[![Version](https://img.shields.io/github/release/buluma/ansible-role-firewall.svg)](https://github.com/buluma/ansible-role-firewall/releases/)|[![Ansible Role](https://img.shields.io/ansible/role/d/buluma/firewall)](https://galaxy.ansible.com/ui/standalone/roles/buluma/firewall/documentation)|

## [Example Playbook](#example-playbook)

This example is taken from [`molecule/default/converge.yml`](https://github.com/buluma/ansible-role-firewall/blob/master/molecule/default/converge.yml) and is tested on each push, pull request and release.

```yaml
---
- name: Converge
  hosts: all
  become: true
  gather_facts: true

  roles:
    - role: buluma.firewall
```

The machine needs to be prepared. In CI this is done using [`molecule/default/prepare.yml`](https://github.com/buluma/ansible-role-firewall/blob/master/molecule/default/prepare.yml):

```yaml
---
- name: Prepare
  hosts: all
  become: true
  gather_facts: false

  pre_tasks:
    - name: Install sudo if missing
      ansible.builtin.raw: "{{ ansible_pkg_mgr | default('dnf') }} install -y sudo"
      become: false
      changed_when: false
      failed_when: false

    - name: Install python3 if missing
      ansible.builtin.raw: >-
        if [ -x /usr/bin/python3 ]; then exit 0; fi;
        if command -v apt-get >/dev/null 2>&1; then apt-get update && apt-get install -y python3;
        elif command -v dnf >/dev/null 2>&1; then dnf install -y python3;
        elif command -v yum >/dev/null 2>&1; then yum install -y python3;
        elif command -v zypper >/dev/null 2>&1; then zypper -n install python3;
        else exit 1; fi
      become: false
      changed_when: false
      failed_when: false

    - name: Configure passwordless sudo
      ansible.builtin.raw: >-
        if ! grep -q '^%wheel ALL=(ALL) NOPASSWD: ALL' /etc/sudoers; then
          echo '%wheel ALL=(ALL) NOPASSWD: ALL' >> /etc/sudoers;
        fi;
        visudo -cf /etc/sudoers
      become: false
      changed_when: false
      failed_when: false

  roles:
    - role: buluma.bootstrap
```

Also see a [full explanation and example](https://buluma.github.io/how-to-use-these-roles.html) on how to use these roles.

## [Role Variables](#role-variables)

The default values for the variables are set in [`defaults/main.yml`](https://github.com/buluma/ansible-role-firewall/blob/master/defaults/main.yml):

```yaml
---
# defaults file for firewall

# If you don't specify a protocol in `firewall_services`, fall back to this.
firewall_default_protocol: tcp

# If you don't specify a rule in `firewall_services`, fall back to this.
firewall_default_rule: allow

# A list of service to allow traffic to.
firewall_services:
  - name: ssh

# A bit more difficult example:
# firewall_services:
#   - name: ssh
#   - name: https
#   - name: 5353
#     protocol: udp
#   - name: 1234
#     protocol: tcp
#   - name: 1337
#     state: absent

# A list of interface pairs to allow forwarding (routing) between, in both
# directions. Return traffic of allowed connections is accepted too. The
# default, an empty list, leaves forwarding exactly as it was.
# - ufw: adds `ufw route allow in on A out on B` and the reverse.
# - firewalld: adds both interfaces to `firewall_forwarding_zone` and enables
#   intra-zone forwarding there. Forwarding then applies between all
#   interfaces in that zone, and their incoming traffic follows that zone.
# - iptables: adds `-A FORWARD -i A -o B -j ACCEPT` and the reverse, plus an
#   ESTABLISHED,RELATED rule, before the final FORWARD REJECT.
# Removing a pair from this list does not remove it from ufw or firewalld.
# This does not enable kernel forwarding, see `firewall_forwarding_ipv4`.
firewall_forwarding: []

# For example, a WireGuard site-to-site gateway with its LAN on eth1:
# firewall_forwarding:
#   - interfaces:
#       - wg0
#       - eth1

# The firewalld zone that the interfaces in `firewall_forwarding` are put in.
# It is created if it does not exist. Only used with firewalld.
firewall_forwarding_zone: internal

# Enable IPv4 forwarding in the kernel (net.ipv4.ip_forward = 1), persisted in
# /etc/sysctl.d/90-firewall-forwarding.conf. `false` leaves it untouched.
firewall_forwarding_ipv4: false

# Enable IPv6 forwarding in the kernel (net.ipv6.conf.all.forwarding = 1),
# persisted like `firewall_forwarding_ipv4`. With forwarding on, Linux ignores
# IPv6 router advertisements unless an interface sets accept_ra = 2.
# `false` leaves it untouched.
firewall_forwarding_ipv6: false
```

## [Requirements](#requirements)

- pip packages listed in [requirements.txt](https://github.com/buluma/ansible-role-firewall/blob/master/requirements.txt).

## [State of used roles](#state-of-used-roles)

The following roles are used to prepare a system. You can prepare your system in another way.

| Requirement | GitHub |
|-------------|--------|
|[buluma.bootstrap](https://galaxy.ansible.com/buluma/bootstrap)|[![Build Status GitHub](https://github.com/buluma/ansible-role-bootstrap/workflows/Ansible%20Molecule/badge.svg)](https://github.com/buluma/ansible-role-bootstrap/actions)|

## [Context](#context)

This role is part of many compatible roles. Have a look at [the documentation of these roles](https://buluma.github.io/) for further information.

Here is an overview of related roles:

![dependencies](https://raw.githubusercontent.com/buluma/ansible-role-firewall/png/requirements.png "Dependencies")

## [Compatibility](#compatibility)

This role has been tested on these [container images](https://hub.docker.com/u/buluma):

|container|tags|
|---------|----|
|[EL](https://hub.docker.com/r/buluma/docker-molecule-images)|10, 9|
|[Debian](https://hub.docker.com/r/buluma/docker-molecule-images)|all|
|[Fedora](https://hub.docker.com/r/buluma/docker-molecule-images)|44, 43|
|[Ubuntu](https://hub.docker.com/r/buluma/docker-molecule-images)|all|

The minimum version of Ansible required is 2.19, tests have been done on:

- The previous version.
- The current version.
- The development version.

If you find issues, please register them on [GitHub](https://github.com/buluma/ansible-role-firewall/issues).

## [License](#license)

[Apache-2.0](https://github.com/buluma/ansible-role-firewall/blob/master/LICENSE).

## [Author Information](#author-information)

[buluma](https://buluma.github.io/)
