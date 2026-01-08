from __future__ import annotations

import ckan.plugins.toolkit as tk

CONFIG_EXTRA_FIELDS = "ckanext.drupal_idp.extra_fields"
CONFIG_ADMIN_ROLE_NAME = "ckanext.drupal_idp.admin_role.name"
CONFIG_INHERIT_ADMIN_ROLE = "ckanext.drupal_idp.admin_role.inherit"
CONFIG_PUBLIC_PATH = "ckanext.drupal_idp.public_path"
CONFIG_SAME_ID = "ckanext.drupal_idp.same_id"
CONFIG_SKIP_STATIC = "ckanext.drupal_idp.skip_static"
CONFIG_STATIC_HOST = "ckanext.drupal_idp.host"

DEFAULT_ADMIN_ROLE = "administrator"
DEFAULT_EXTRA_FIELDS = []
DEFAULT_PUBLIC_PATH = "/sites/default/files/"
DEFAULT_SKIP_STATIC = False

CONFIG_KEEP_DESTINATION = "ckanext.drupal_idp.keep_destination"
DEFAULT_KEEP_DESTINATION = False


def keep_destination() -> bool:
    return tk.asbool(tk.config.get(CONFIG_KEEP_DESTINATION, DEFAULT_KEEP_DESTINATION))


def skip_static() -> bool:
    return tk.asbool(tk.config.get(CONFIG_SKIP_STATIC, DEFAULT_SKIP_STATIC))


def public_path() -> str:
    return tk.config.get(CONFIG_PUBLIC_PATH, DEFAULT_PUBLIC_PATH)


def extra_fields() -> list[str]:
    return tk.aslist(tk.config.get(CONFIG_EXTRA_FIELDS, DEFAULT_EXTRA_FIELDS))


def same_id() -> bool:
    return tk.asbool(tk.config.get(CONFIG_SAME_ID))


def static_host() -> str | None:
    return tk.config.get(CONFIG_STATIC_HOST)


def inherit_admin_role() -> bool:
    return tk.asbool(tk.config.get(CONFIG_INHERIT_ADMIN_ROLE))


def admin_role_name() -> str:
    return tk.config.get(CONFIG_ADMIN_ROLE_NAME, DEFAULT_ADMIN_ROLE)
