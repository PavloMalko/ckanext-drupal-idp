from __future__ import annotations

import json
import logging

import ckan.plugins as plugins
import ckan.plugins.toolkit as tk
from ckan import model
from ckan.views import _get_user_for_apitoken

from ckanext.drupal_idp import cli, config, helpers, signals, utils, views
from ckanext.drupal_idp.logic import action, auth

log = logging.getLogger(__name__)


@tk.blanket.actions(action.get_actions)
@tk.blanket.auth_functions(auth.get_auth_functions)
@tk.blanket.helpers(helpers.get_helpers)
@tk.blanket.blueprints(views.get_blueprints)
@tk.blanket.cli(cli.get_commands)
@tk.blanket.config_declarations
class DrupalIdpPlugin(plugins.SingletonPlugin):
    plugins.implements(plugins.IAuthenticator, inherit=True)

    # IAuthenticator

    def identify(self):
        """
        Check Redis store for Druapl cookies
        """

        # skip routes with static content as they never require authentication
        static = {
            ("static", "index"),
            ("webassets", "index"),
        }
        if config.skip_static() and tk.get_endpoint() in static:
            log.debug("Skip static route")
            return

        # skip authentication for user set via API token. Most likely this is
        # XLoader request and we don't want it to authenticate via drupal
        api_user = _get_user_for_apitoken()
        if api_user:
            return

        cookies = tk.request.cookies
        drupal_session_id = None

        for name, value in cookies.items():
            if name.startswith("SSESS") or name.startswith("SESS"):
                drupal_session_id = value
                break

        if not drupal_session_id:
            return

        # Check Redis store
        try:
            r = utils.get_redis_conn()
            redis_key = f"ckan_auth_session:{drupal_session_id}"
            user_data_raw = r.get(redis_key)

            if not user_data_raw:
                return  # Redis session is empty

            user_data = json.loads(user_data_raw)

        except Exception as e:
            log.error(f"Redis auth error: {e}")
            return

        # Check CKAN user
        user_name = user_data.get("name")
        user = model.User.by_name(user_name)

        if not user:
            # Create CKAN user
            try:
                user_data_dict = {
                    "name": user_name,
                    "email": user_data.get("email"),
                    "fullname": user_data.get("fullname"),
                    "password": utils.make_password(),
                }

                if config.same_id():
                    user_data_dict["id"] = user_data.get("drupal_uid")

                new_user_dict = tk.get_action("user_create")(
                    context={"ignore_auth": True}, user_data_dict=user_data_dict
                )

                user = model.User.by_name(user_name)
                signals.after_create.send(new_user_dict["id"], user=new_user_dict)
            except Exception as e:
                log.error(f"Failed to create user {user_name}: {e}")
                return

        dirty = False

        redis_image = user_data.get("image_url", "")
        current_image = user.image_url or ""

        if current_image != redis_image:
            user.image_url = redis_image
            dirty = True

        extra_fields = config.extra_fields.replace(",", " ").split()
        drupal_info = {
            "drupal_id": user_data.get("drupal_uid"),
            "roles": user_data.get("roles", []),
            "email": user_data.get("email"),
        }

        redis_extras = user_data.get("extras", {})

        for field in extra_fields:
            if field in redis_extras:
                drupal_info[field] = redis_extras[field]

        if user.plugin_extras is None:
            user.plugin_extras = {}

        current_extras = user.plugin_extras.get("drupal_idp", {})

        if current_extras != drupal_info:
            user.plugin_extras["drupal_idp"] = drupal_info
            dirty = True

        if (
            config.inherit_admin_role()
            and config.admin_role_name() in user_data.get("roles", [])
            and not user.sysadmin
        ):
            user.sysadmin = True
            dirty = True

        if dirty:
            user.save()
            signals.after_update.send(user.id, user=user)

        if tk.check_ckan_version("2.10") or tk.check_ckan_version("2.11"):
            tk.login_user(model.User.get(user["name"]))
        else:
            tk.c.user = user["name"]
            tk.c.userobj = user
