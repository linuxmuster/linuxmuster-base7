#!/usr/bin/python3
#
# regression tests for the per-subnet ntp.conf restrict lines (#218)
#
"""
Regression tests for restrictedSubnetLines() in cli/update_ntpconf.py.

Background: linuxmuster-update-ntpconf wrote bare "restrict <subnet>" lines.
ntpd/ntpsec only applies the flags of the most specific matching restrict
entry, so "mssntp" from "restrict default ..." did not apply to clients in
the imported subnets. ntpd answered their MS-SNTP requests unsigned and
Windows domain members (NT5DS) discarded the time.
"""

import pytest

pytest.importorskip('environment', reason='requires linuxmuster-common (environment.py) on sys.path')

from linuxmuster_base7.cli.update_ntpconf import restrictedSubnetLines  # noqa: E402


def test_every_subnet_line_has_mssntp():
    lines = restrictedSubnetLines(['10.0.0.0/16', '10.16.1.0/24']).split('\n')
    assert lines == [
        'restrict 10.0.0.0/16 nomodify mssntp',
        'restrict 10.16.1.0/24 nomodify mssntp',
    ]


def test_noquery_is_not_set():
    # mode 6 monitoring from the school subnets keeps working
    assert 'noquery' not in restrictedSubnetLines(['10.0.0.0/16'])


def test_no_subnets_gives_empty_string():
    # used to be None, which made content.replace() fail
    assert restrictedSubnetLines([]) == ''
