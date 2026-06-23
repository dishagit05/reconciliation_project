import pytest
from decimal import Decimal
from src.recon.utils import parse_amount, parse_timestamp


def test_parse_amount_valid():
    assert parse_amount('100.00') == Decimal('100.00')
    assert parse_amount('0.50') == Decimal('0.50')


@pytest.mark.parametrize('bad', ['', None, '12.345', 'not-a-number'])
def test_parse_amount_invalid(bad):
    with pytest.raises(Exception):
        parse_amount(bad)


def test_parse_timestamp_valid():
    dt = parse_timestamp('2026-06-22T10:00:00Z')
    assert dt.isoformat().startswith('2026-06-22T10:00:00')
