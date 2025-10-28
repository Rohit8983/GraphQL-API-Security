#!/usr/bin/env python3
"""
GraphQL Cop - Security Analyzer for GraphQL endpoints.
Clean version for Windows (no Unicode emoji issues) with reliable UTF-8 JSON saving.
"""

import sys
import requests
from json import loads, dumps, dump
from optparse import OptionParser
from version import VERSION
from config import HEADERS
from urllib.parse import urlparse
from termcolor import colored

# --- Import Test Modules ---
from lib.tests.info_field_suggestions import field_suggestions
from lib.tests.info_introspect import introspection
from lib.tests.info_graphiql import detect_graphiql
from lib.tests.info_get_method_support import get_method_support
from lib.tests.dos_alias_overloading import alias_overloading
from lib.tests.dos_batch import batch_query
from lib.tests.dos_field_duplication import field_duplication
from lib.tests.dos_directive_overloading import directive_overloading
from lib.tests.info_trace_mode import trace_mode
from lib.tests.dos_circular_introspection import circular_query_introspection
from lib.tests.info_get_based_mutation import get_based_mutation
from lib.tests.info_post_based_csrf import post_based_csrf
from lib.tests.info_unhandled_error import unhandled_error_detection
from lib.utils import is_graphql, draw_art, read_custom_wordlist


# ---------------------------------------------------------------
# CLI Parser Setup
# ---------------------------------------------------------------
parser = OptionParser(usage='%prog -t http://example.com -o json')
parser.add_option('-t', '--target', dest='url', help='Target URL with GraphQL path. If no path is given, common GraphQL paths will be checked.')
parser.add_option('-H', '--header', dest='header', action='append', help='Append custom header(s) in JSON format, e.g. {"Authorization": "Bearer token"}')
parser.add_option('-o', '--output', dest='format', help='Output format (json)', default=False)
parser.add_option('-f', '--force', dest='forced_scan', action='store_true', help='Force scan even if GraphQL is not auto-detected', default=False)
parser.add_option('-d', '--debug', dest='debug_mode', action='store_true', help='Enable debug logging', default=False)
parser.add_option('-x', '--proxy', dest='proxy', default=None, help='Proxy URL (http://user:pass@host:port)')
parser.add_option('-w', '--wordlist', dest='wordlist', default=False, help='Path to custom endpoint wordlist')
parser.add_option('--version', '-v', dest='version', action='store_true', default=False, help='Show version and exit.')
parser.add_option('--tor', '-T', dest='tor', action='store_true', default=False, help='Route requests through Tor (requires local Tor SOCKS proxy).')

options, args = parser.parse_args()


# ---------------------------------------------------------------
# Helper Function
# ---------------------------------------------------------------
def save_json_results(data, filename="results.json"):
    """Save scan results cleanly in UTF-8 JSON format (Windows safe)."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            dump(data, f, indent=4, ensure_ascii=False)
        print(f"[OK] Results saved successfully to {filename}")
    except Exception as e:
        print(f"[ERROR] Failed to save results: {e}")


# ---------------------------------------------------------------
# Version / Input Validation
# ---------------------------------------------------------------
if options.version:
    print('version:', VERSION)
    sys.exit(0)

if not options.url:
    print(draw_art())
    parser.print_help()
    sys.exit(1)

# ---------------------------------------------------------------
# Proxy Setup
# ---------------------------------------------------------------
if options.proxy:
    proxy = {'http': options.proxy, 'https': options.proxy}
elif options.tor:
    import socks, socket
    socks.setdefaultproxy(socks.PROXY_TYPE_SOCKS5, '127.0.0.1', 9050)
    socket.socket = socks.socksocket
    proxy = {}
else:
    proxy = {}

# ---------------------------------------------------------------
# Header Parsing
# ---------------------------------------------------------------
if options.header:
    try:
        for l in options.header:
            extra_headers = loads(l)
            HEADERS.update(extra_headers)
    except Exception:
        print("Cannot cast headers. Ensure the format '{\"key\": \"value\"}'.")

# ---------------------------------------------------------------
# URL Validation
# ---------------------------------------------------------------
if not urlparse(options.url).scheme:
    print("URL missing scheme (http:// or https://).")
    sys.exit(1)
else:
    url = options.url

# ---------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------
if options.wordlist:
    endpoints = read_custom_wordlist(options.wordlist)
else:
    endpoints = ['/graphiql', '/playground', '/console', '/graphql']

paths = []
parsed = urlparse(url)
if parsed.path and parsed.path != '/':
    paths.append(url)
else:
    for endpoint in endpoints:
        paths.append(parsed.scheme + '://' + parsed.netloc + endpoint)

# ---------------------------------------------------------------
# Tests
# ---------------------------------------------------------------
tests = [
    field_suggestions, introspection, detect_graphiql,
    get_method_support, alias_overloading, batch_query,
    field_duplication, trace_mode, directive_overloading,
    circular_query_introspection, get_based_mutation,
    post_based_csrf, unhandled_error_detection
]

json_output = []

# ---------------------------------------------------------------
# Run Tests
# ---------------------------------------------------------------
for path in paths:
    if not is_graphql(path, proxy, HEADERS, options.debug_mode):
        if not options.forced_scan:
            print(path, 'does not seem to be running GraphQL. (Use -f to force scan)')
            continue
        else:
            print('Running a forced scan against the endpoint...')
    for test in tests:
        json_output.append(test(path, proxy, HEADERS, options.debug_mode))

# ---------------------------------------------------------------
# Sort Results
# ---------------------------------------------------------------
json_output = sorted(json_output, key=lambda d: d['title'])

# ---------------------------------------------------------------
# Output Handling
# ---------------------------------------------------------------
if options.format == 'json':
    save_json_results(json_output)  # Save directly as JSON
else:
    for i in json_output:
        if i['result']:
            print('[{}] {} - {} ({})'.format(
                colored(i['severity'], i['color'], attrs=['bold']),
                colored(i['title'], 'white', attrs=['bold']),
                i['description'],
                i['impact']
            ))
