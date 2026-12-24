#!/usr/bin/env python3
"""
CAC (Customer Acquisition Cost) Calculator

Calculate blended and channel-specific CAC for marketing campaigns.
Supports multiple time periods and channel breakdowns.
"""

import argparse
import json
import math
import sys
from typing import Dict, List, Optional

# Used when no --file is given, so the tool can be tried without any input.
EXAMPLE_DATA = [
    {'channel': 'LinkedIn Ads', 'spend': 15000, 'customers': 10},
    {'channel': 'Google Search', 'spend': 12000, 'customers': 20},
    {'channel': 'SEO/Organic', 'spend': 5000, 'customers': 15},
    {'channel': 'Partnerships', 'spend': 3000, 'customers': 5},
]

def validate_channel_data(data) -> List[Dict]:
    """Return data unchanged if it is a usable channel list, else raise ValueError"""
    if not isinstance(data, list) or not data:
        raise ValueError("expected a non-empty JSON list of channels")

    seen = set()
    for number, entry in enumerate(data, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"entry {number}: expected an object with channel, spend, customers")
        missing = [key for key in ('channel', 'spend', 'customers') if key not in entry]
        if missing:
            raise ValueError(f"entry {number}: missing {', '.join(missing)}")

        name, spend, customers = entry['channel'], entry['spend'], entry['customers']
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"entry {number}: channel must be a non-empty name")
        # Results are keyed by channel name, and 'blended' holds the totals.
        if name == 'blended':
            raise ValueError(f"entry {number}: 'blended' is reserved for the totals; rename this channel")
        if name in seen:
            raise ValueError(f"entry {number}: channel '{name}' is listed twice; combine its numbers")
        seen.add(name)
        # bool is a subclass of int, so rule it out explicitly.
        if (isinstance(spend, bool) or not isinstance(spend, (int, float))
                or not math.isfinite(spend) or spend < 0):
            raise ValueError(f"entry {number} ({name}): spend must be a plain number, "
                             "0 or more (no quotes, $ or commas)")
        if isinstance(customers, bool) or not isinstance(customers, int) or customers < 0:
            raise ValueError(f"entry {number} ({name}): customers must be a whole number, "
                             "0 or more (no quotes or commas)")
    return data

def load_channel_data(path: str) -> List[Dict]:
    """Load channel data from a JSON file, or from stdin when path is '-'"""
    if path == '-':
        return validate_channel_data(json.load(sys.stdin))
    # utf-8-sig also accepts the byte-order mark some Windows editors add.
    with open(path, encoding='utf-8-sig') as f:
        return validate_channel_data(json.load(f))

def calculate_cac(total_spend: float, customers_acquired: int) -> float:
    """Calculate basic CAC"""
    if customers_acquired == 0:
        return 0.0
    return round(total_spend / customers_acquired, 2)

def calculate_channel_cac(channel_data: List[Dict]) -> Dict:
    """
    Calculate CAC per channel
    
    Args:
        channel_data: List of dicts with 'channel', 'spend', 'customers' keys
        
    Returns:
        Dict with channel CAC breakdown and blended CAC
    """
    results = {}
    total_spend = 0
    total_customers = 0
    
    for channel in channel_data:
        name = channel['channel']
        spend = channel['spend']
        customers = channel['customers']
        
        cac = calculate_cac(spend, customers)
        results[name] = {
            'spend': spend,
            'customers': customers,
            'cac': cac
        }
        
        total_spend += spend
        total_customers += customers
    
    results['blended'] = {
        'total_spend': total_spend,
        'total_customers': total_customers,
        'blended_cac': calculate_cac(total_spend, total_customers)
    }
    
    return results

def print_results(results: Dict):
    """Pretty print CAC results"""
    print("\n" + "="*60)
    print("CAC CALCULATION RESULTS")
    print("="*60 + "\n")
    
    for channel, data in results.items():
        if channel == 'blended':
            print("-"*60)
            print(f"BLENDED CAC")
            print(f"  Total Spend: ${data['total_spend']:,.2f}")
            print(f"  Total Customers: {data['total_customers']:,}")
            print(f"  Blended CAC: ${data['blended_cac']:,.2f}")
        else:
            print(f"{channel.upper()}")
            print(f"  Spend: ${data['spend']:,.2f}")
            print(f"  Customers: {data['customers']:,}")
            print(f"  CAC: ${data['cac']:,.2f}")
            print()

def main(path: Optional[str] = None):
    print("Marketing CAC Calculator")
    if path is None:
        channel_data = EXAMPLE_DATA
        print("Showing example data. Use --file <json> for your own numbers\n")
    else:
        try:
            channel_data = load_channel_data(path)
        except (OSError, ValueError) as e:
            source = 'stdin' if path == '-' else path
            sys.exit(f"Error: could not read channel data from {source}: {e}")

    results = calculate_channel_cac(channel_data)
    print_results(results)
    
    # CAC benchmarks
    print("\n" + "="*60)
    print("B2B SAAS BENCHMARKS (Series A)")
    print("="*60)
    print("LinkedIn Ads:   $150-$400")
    print("Google Search:  $80-$250")
    print("SEO/Organic:    $50-$150")
    print("Partnerships:   $100-$300")
    print("Blended Target: <$300")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Calculate blended and channel-specific CAC.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Input is a JSON list with one entry per channel:\n"
               '  [{"channel": "LinkedIn Ads", "spend": 15000, "customers": 10}]\n\n'
               "See assets/sample_channels.json for a file to copy.")
    parser.add_argument('--file', metavar='JSON',
                        help="channel data file, or - to read stdin "
                             "(default: built-in example data)")
    args = parser.parse_args()
    main(args.file)
