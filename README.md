# ckanext-drupal-idp

SSO plugin for CKAN that authenticates users based on Drupal session cookies.

## Overview

This plugin enables seamless Single Sign-On (SSO) between a Drupal instance and CKAN. It works by:

1.  Detecting Drupal session cookies (`SESS...` or `SSESS...`) in the request.
2.  Looking up the session ID in a shared **Redis** store.
3.  Retrieving user details (ID, email, roles, extra fields) from the Redis session data.
4.  Creating or updating the corresponding user in CKAN.
5.  Logging the user in automatically.

## Requirements

*   CKAN >= 2.9
*   Redis (accessible by both Drupal and CKAN)
*   `ckanext-toolbelt`

## Installation

1.  Activate your CKAN virtual environment.
2.  Install the plugin:

    ```bash
    pip install -e .
    ```

3.  Add `drupal_idp` to the `ckan.plugins` setting in your CKAN config file (e.g., `/etc/ckan/default/ckan.ini`).

## Configuration

Add the following settings to your CKAN config file:

### Core Settings

```ini
# URL to redirect unauthenticated users to for login.
# Default: /user/login
ckanext.drupal_idp.login_url = https://my-drupal-site.com/user/login

# Whether to preserve the 'came_from' parameter (redirect destination) when redirecting to login.
# Default: false
ckanext.drupal_idp.keep_destination = true

# Skip Drupal authentication for static resources (static/index, webassets/index).
# Default: false
ckanext.drupal_idp.skip_static = true

# If true, sets the CKAN user ID to match the Drupal UID.
# Default: false
ckanext.drupal_idp.same_id = true
```

### Static Hostname

If CKAN cannot automatically determine the Drupal hostname to calculate the cookie hash, you can set it manually. This is useful for local testing or when running behind proxies.

```ini
# Expected hostname of the Drupal site (used to calculate the session cookie name).
ckanext.drupal_idp.host = my.site.com
```

### User Synchronization

```ini
# Synchronize extra fields from Drupal to CKAN user extras.
# Space-separated list of field names.
# Default: []
ckanext.drupal_idp.extra_fields = field_name field_department

# Inherit sysadmin status from a specific Drupal role.
# Default: false
ckanext.drupal_idp.admin_role.inherit = true

# The Drupal role name that grants sysadmin status in CKAN.
# Default: administrator
ckanext.drupal_idp.admin_role.name = administrator
```

## Redis Data Structure

The plugin expects user session data to be stored in Redis.

**Key Format:** `ckan_auth_session:{drupal_session_id}`

**Value (JSON):**

```json
{
  "name": "drupal_username",
  "email": "user@example.com",
  "fullname": "Display Name",
  "drupal_uid": 123,
  "roles": ["authenticated", "administrator"],
  "image_url": "http://...",
  "extras": {
    "field_name": "value",
    "field_department": "IT"
  }
}
```

## CLI Commands

The plugin provides a `drupal-idp` command group for managing users and debugging.

```bash
# List all users synchronized via Drupal IDP
ckan drupal-idp user list

# Print the expected Drupal session cookie name for the current configuration
ckan drupal-idp user cookie-name

# Sync deleted users (deactivates CKAN users found in the Redis delete queue)
# Queue key: ckan_sync:delete_queue
ckan drupal-idp user sync-deleted-users
```

## Developer installation

To install ckanext-drupal-idp for development, activate your CKAN virtualenv and
do:
```bash
	git clone https://github.com/DataShades/ckanext-drupal-idp.git
	cd ckanext-drupal-idp
	pip install -e .
```

## Tests

To run the tests, do:
```bash
    pytest --ckan-ini=test.ini ckanext/drupal_idp
```
