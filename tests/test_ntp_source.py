#!/usr/bin/python3
#
# regression tests for the ntp.conf time source line (#219)
#
"""
Regression tests for ntpSourceLine() and the ntp.conf template.

Background: the ntp.conf template used "server @@firewallip@@ iburst prefer".
Setups without a firewall (skipfw = True) have an empty firewallip, so
linuxmuster-update-ntpconf wrote the invalid line "server  iburst prefer"
and ntpsec ran without any time source. This also happened on every
linuxmuster-base7 package update (postinst) and on linuxmuster-import-subnets.
"""

import re
from pathlib import Path

import pytest

pytest.importorskip('environment', reason='requires linuxmuster-common (environment.py) on sys.path')

from linuxmuster_base7.functions import ntpSourceLine  # noqa: E402
from linuxmuster_base7.functions.core import NTP_FALLBACK_POOL  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / 'share' / 'templates' / 'ntp.conf'


@pytest.mark.parametrize('firewallip', ['10.0.0.254', ' 10.0.0.254 ', '172.16.0.1'])
def test_firewall_ip_is_used(firewallip):
    assert ntpSourceLine(firewallip) == 'server ' + firewallip.strip() + ' iburst prefer'


@pytest.mark.parametrize('firewallip', ['', '   ', None, False])
def test_no_firewall_falls_back_to_pool(firewallip):
    assert ntpSourceLine(firewallip) == 'pool ' + NTP_FALLBACK_POOL + ' iburst'


def test_template_uses_ntpsource_placeholder():
    content = TEMPLATE.read_text()
    assert '@@ntpsource@@' in content
    assert 'server @@firewallip@@' not in content


@pytest.mark.parametrize('firewallip', ['', '10.0.0.254'])
def test_rendered_template_has_valid_time_source(firewallip):
    content = TEMPLATE.read_text().replace('@@ntpsource@@', ntpSourceLine(firewallip))
    # every server/pool line must name a host
    for line in content.splitlines():
        if re.match(r'^(server|pool)\b', line):
            assert re.match(r'^(server|pool) \S+ ', line), line
    assert re.search(r'^(server|pool) \S+ iburst', content, re.M)
    # signed time for Windows clients must stay configured
    assert 'mssntp' in content
    assert 'ntpsigndsocket @@ntpsockdir@@' in content
