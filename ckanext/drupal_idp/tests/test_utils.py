import pytest

from ckanext.drupal_idp import config, utils


class TestSessionCookieName:
    @pytest.mark.usefixtures("with_request_context")
    def test_http(self):
        assert utils.session_cookie_name() == "SESS49960de5880e8c687434170f6476605b"

    @pytest.mark.usefixtures("with_request_context")
    def test_https(self, ckan_config, monkeypatch):
        monkeypatch.setitem(ckan_config, "ckan.site_url", "https://test.net")
        assert utils.session_cookie_name() == "SSESS49960de5880e8c687434170f6476605b"

    @pytest.mark.ckan_config(config.CONFIG_STATIC_HOST, "my.site.com")
    def test_static_host(self):
        assert utils.session_cookie_name() == "SESSe181b034216cdf301d365b2fc8aa54db"


def test_decode_sid():
    cookie = "x7kHcLGoGrro66NTty7EPBluIVK8HNUOMvVpUT_6g7o"
    expected = "y7ZGy1KGrckATBB5gixhyKBS2BfhMeLmdMuX4_H-Uak"
    assert utils.decode_sid(cookie) == expected
