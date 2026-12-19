# [Ansible role logstash](#ansible-role-logstash)

Logstash for Linux.

|GitHub|Issues|Pull Requests|Version|Downloads|
|------|------|-------------|-------|---------|
|[![github](https://github.com/buluma/ansible-role-logstash/actions/workflows/molecule.yml/badge.svg)](https://github.com/buluma/ansible-role-logstash/actions/workflows/molecule.yml)|[![Issues](https://img.shields.io/github/issues/buluma/ansible-role-logstash.svg)](https://github.com/buluma/ansible-role-logstash/issues/)|[![PullRequests](https://img.shields.io/github/issues-pr-closed-raw/buluma/ansible-role-logstash.svg)](https://github.com/buluma/ansible-role-logstash/pulls/)|[![Version](https://img.shields.io/github/release/buluma/ansible-role-logstash.svg)](https://github.com/buluma/ansible-role-logstash/releases/)|[![Ansible Role](https://img.shields.io/ansible/role/d/buluma/logstash)](https://galaxy.ansible.com/ui/standalone/roles/buluma/logstash/documentation)|

## [Example Playbook](#example-playbook)

This example is taken from [`molecule/default/converge.yml`](https://github.com/buluma/ansible-role-logstash/blob/master/molecule/default/converge.yml) and is tested on each push, pull request and release.

```yaml
---
- name: Converge
  hosts: all
  become: true
  gather_facts: true
  roles:
    - role: buluma.logstash
```

The machine needs to be prepared. In CI this is done using [`molecule/default/prepare.yml`](https://github.com/buluma/ansible-role-logstash/blob/master/molecule/default/prepare.yml):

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
    - role: buluma.core_dependencies

  tasks:
    - name: Gather facts
      ansible.builtin.setup:

    - name: Configure Elastic packages (Debian)
      when: ansible_facts['os_family'] == 'Debian'
      block:
        - name: Install python3-debian
          ansible.builtin.apt:
            name: python3-debian
            state: present

        - name: Remove legacy Elastic APT source
          ansible.builtin.file:
            path: /etc/apt/sources.list.d/elastic-7.x.list
            state: absent

        - name: Add Elastic APT repository
          ansible.builtin.deb822_repository:
            name: elastic-7.x
            types: deb
            uris: https://artifacts.elastic.co/packages/7.x/apt
            suites: stable
            components: main
            signed_by: https://artifacts.elastic.co/GPG-KEY-elasticsearch
            state: present
          register: logstash_elastic_repository

        - name: Update APT cache for Elastic packages  # noqa: no-handler
          ansible.builtin.apt:
            update_cache: true
          when: logstash_elastic_repository is changed

    - name: Add Elastic GPG key (RedHat/Fedora)
      ansible.builtin.rpm_key:
        key: https://artifacts.elastic.co/GPG-KEY-elasticsearch
        state: present
      when: ansible_facts['os_family'] == 'RedHat'

    - name: Add Elastic yum repository
      ansible.builtin.yum_repository:
        name: elastic-7.x
        description: Elastic repository for 7.x packages
        baseurl: https://artifacts.elastic.co/packages/7.x/yum
        gpgkey: https://artifacts.elastic.co/GPG-KEY-elasticsearch
        gpgcheck: true
        enabled: true
      when: ansible_facts['os_family'] == 'RedHat'
```

Also see a [full explanation and example](https://buluma.github.io/how-to-use-these-roles.html) on how to use these roles.

## [Role Variables](#role-variables)

The default values for the variables are set in [`defaults/main.yml`](https://github.com/buluma/ansible-role-logstash/blob/master/defaults/main.yml):

```yaml
---
logstash_type: elastic
```

## [Requirements](#requirements)

- pip packages listed in [requirements.txt](https://github.com/buluma/ansible-role-logstash/blob/master/requirements.txt).

## [State of used roles](#state-of-used-roles)

The following roles are used to prepare a system. You can prepare your system in another way.

| Requirement | GitHub |
|-------------|--------|
|[buluma.bootstrap](https://galaxy.ansible.com/buluma/bootstrap)|[![Build Status GitHub](https://github.com/buluma/ansible-role-bootstrap/workflows/Ansible%20Molecule/badge.svg)](https://github.com/buluma/ansible-role-bootstrap/actions)|
|[buluma.core_dependencies](https://galaxy.ansible.com/buluma/core_dependencies)|[![Build Status GitHub](https://github.com/buluma/ansible-role-core_dependencies/workflows/Ansible%20Molecule/badge.svg)](https://github.com/buluma/ansible-role-core_dependencies/actions)|

## [Context](#context)

This role is part of many compatible roles. Have a look at [the documentation of these roles](https://buluma.github.io/) for further information.

Here is an overview of related roles:

![dependencies](https://raw.githubusercontent.com/buluma/ansible-role-logstash/png/requirements.png "Dependencies")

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

If you find issues, please register them on [GitHub](https://github.com/buluma/ansible-role-logstash/issues).

## [License](#license)

[Apache-2.0](https://github.com/buluma/ansible-role-logstash/blob/master/LICENSE).

## [Author Information](#author-information)

[buluma](https://buluma.github.io/)
