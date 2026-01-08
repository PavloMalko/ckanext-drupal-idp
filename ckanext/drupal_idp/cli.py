import click

import ckan.model as model
import ckan.plugins.toolkit as tk
from ckan.lib.redis import connect_to_redis

from . import utils


def get_commands():
    return [drupal_idp]


@click.group(short_help="ckanext-drupal-idp CLI")
def drupal_idp():
    """ """
    pass


@drupal_idp.group()
def user():
    """User management"""
    pass


@user.command()
def list():
    """List all users with DrupalID"""
    users = model.Session.query(model.User).filter(
        model.User.plugin_extras.has_key("drupal_idp")
    )
    for user in users:
        click.echo(f"{user.name}:")
        extras = user.plugin_extras["drupal_idp"]
        click.echo(f"\tID: {extras['id']}")
        click.echo(f"\tRoles: {', '.join(extras['roles'])}")
        click.echo(f"\tEmail: {extras['email']}")
        click.echo()


@user.command()
def cookie_name():
    """Print expected name of the authentication cookie."""
    click.echo(utils.session_cookie_name())


@user.command()
def sync_deleted_users():
    """Checks Redis for deleted Drupal users and deactivates them in CKAN."""
    r = connect_to_redis()
    key = "ckan_sync:delete_queue"

    members = r.smembers(key)

    if not members:
        click.echo("No users to delete.")
        return

    count = 0
    for member in members:
        username = member.decode("utf-8")
        try:
            user = model.User.by_name(username)
            if user:
                if user.is_active:
                    tk.get_action("user_patch")(
                        {"ignore_auth": True},
                        {"id": user.id, "state": model.State.DELETED},
                    )
                    click.echo(f"User '{username}' deactivated.")
                    count += 1
                else:
                    click.echo(f"User '{username}' already deleted.")
            else:
                click.echo(f"User '{username}' not found in CKAN.")

            r.srem(key, member)

        except Exception as e:
            click.echo(f"Error processing {username}: {e}")

    click.echo(f"Sync complete. {count} users deactivated.")
