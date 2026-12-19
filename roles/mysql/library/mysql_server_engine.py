#!/usr/bin/python

DOCUMENTATION = r"""
---
module: mysql_server_engine
short_description: Identify the database engine on a configured connection
description:
  - Connects to a MySQL-compatible database and reads its server version.
  - Supports check mode because the probe does not change database state.
requirements:
  - PyMySQL or mysqlclient
options:
  login_host:
    description: Database hostname for TCP connections.
    type: str
    default: localhost
  login_port:
    description: Database port for TCP connections.
    type: int
    default: 3306
  login_unix_socket:
    description: Unix socket to use instead of TCP.
    type: path
  login_user:
    description: Database username.
    type: str
  login_password:
    description: Database password.
    type: str
  config_file:
    description:
      - Connection defaults file, read if it exists.
      - An empty value disables reading connection defaults.
    type: path
    default: ~/.my.cnf
"""

EXAMPLES = r"""
- name: Detect the installed database engine over its Unix socket
  mysql_server_engine:
    login_unix_socket: /run/mysqld/mysqld.sock
"""

RETURN = r"""
engine:
  description: Engine identified by the server version.
  returned: success
  type: str
  sample: mariadb
"""

import os
from contextlib import closing

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.common.text.converters import to_text


def main():
    module = AnsibleModule(
        argument_spec={
            "login_host": {"type": "str", "default": "localhost"},
            "login_port": {"type": "int", "default": 3306},
            "login_unix_socket": {"type": "path"},
            "login_user": {"type": "str"},
            "login_password": {"type": "str", "no_log": True},
            "config_file": {"type": "path", "default": "~/.my.cnf"},
        },
        supports_check_mode=True,
    )

    password_option = "password"
    try:
        import pymysql as connector
    except ImportError:
        try:
            import MySQLdb as connector
        except ImportError:
            module.fail_json(msg="The database engine probe requires PyMySQL or mysqlclient.")
        password_option = "passwd"

    params = module.params
    options = {"connect_timeout": 30}
    if params["login_unix_socket"]:
        options["unix_socket"] = params["login_unix_socket"]
    else:
        options.update(host=params["login_host"], port=params["login_port"])
    if params["config_file"] and os.path.isfile(params["config_file"]):
        options["read_default_file"] = params["config_file"]
    if params["login_user"] is not None:
        options["user"] = params["login_user"]
    if params["login_password"] is not None:
        options[password_option] = params["login_password"]

    try:
        with closing(connector.connect(**options)) as connection:
            with closing(connection.cursor()) as cursor:
                cursor.execute("SELECT VERSION()")
                version = to_text(cursor.fetchone()[0])
    except (connector.Error, OSError, ValueError) as error:
        # Connection errors may include credentials supplied through an option file.
        code = error.args[0] if error.args and isinstance(error.args[0], int) else "unavailable"
        module.fail_json(msg=f"Could not query the database server version (error code: {code}).")

    module.exit_json(changed=False, engine="mariadb" if "mariadb" in version.lower() else "mysql")


if __name__ == "__main__":
    main()
