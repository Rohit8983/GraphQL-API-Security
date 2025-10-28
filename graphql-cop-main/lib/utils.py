"""Helper utilities for GraphQL Cop."""
import os
import requests
import json
from simplejson import JSONDecodeError
from version import VERSION

# Disable SSL warnings
requests.packages.urllib3.disable_warnings()


def curlify(response):
    """Generate curl command from a response object."""
    if response is None or isinstance(response, bool) or isinstance(response, dict):
        return "No request data available"

    try:
        if not hasattr(response, 'request'):
            return "Invalid response object"

        req = response.request
        method = req.method
        uri = req.url

        # Build headers for curl
        headers = ["'{0}: {1}'".format(k, v) for k, v in req.headers.items()]
        headers = " -H ".join(headers)

        # Add body if available
        data = ""
        if req.body:
            try:
                data = "-d '{0}'".format(req.body.decode('utf-8'))
            except Exception:
                data = "-d '{0}'".format(req.body)

        # Final curl command
        command = "curl -X {method} -H {headers} {data} '{uri}'"
        return command.format(method=method, headers=headers, data=data, uri=uri)
    except Exception as e:
        return f"Failed to generate curl command: {str(e)}"


def get_error(resp):
    """Safely extract GraphQL error message."""
    try:
        return resp['errors'][0]['message']
    except Exception:
        return None


def graph_query(url, proxies, headers, operation='query', payload={}, batch=False):
    """Perform a GraphQL query request."""
    try:
        if batch:
            data = [{operation: payload} for _ in range(10)]
        else:
            data = {operation: payload, "operationName": "cop"}

        response = requests.post(
            url,
            headers=headers,
            verify=False,
            allow_redirects=True,
            timeout=60,
            proxies=proxies,
            json=data
        )

        if response.status_code != 200:
            return None

        return response
    except Exception as e:
        print(f"Query failed: {str(e)}")
        return None


def request(url, proxies, headers, params=None, data=None, verb='GET'):
    """Perform an HTTP request."""
    try:
        response = requests.request(
            verb,
            url=url,
            params=params,
            headers=headers,
            cookies=None,
            verify=False,
            allow_redirects=True,
            proxies=proxies,
            timeout=10,
            data=data
        )
        return response
    except requests.exceptions.ConnectionError as e:
        print(f"Connection Error: Could not connect to {url}")
        if "NameResolutionError" in str(e):
            print("Hint: Check if the domain is correct and accessible")
        return None
    except Exception as e:
        print(f"Request failed: {str(e)}")
        return None


def is_graphql(url, proxy, headers, debug_mode):
    """Check if the given endpoint supports GraphQL."""
    try:
        if debug_mode:
            print(f"Checking GraphQL endpoint: {url}")

        response = requests.post(
            url,
            json={"query": "query { __typename }"},
            headers=headers,
            proxies=proxy,
            verify=False,
            timeout=10
        )

        if debug_mode:
            print(f"Response status: {response.status_code}")

        try:
            json_response = response.json()
            is_valid = response.status_code == 200 and (
                'data' in json_response or 'errors' in json_response
            )
            return response if is_valid else None
        except JSONDecodeError:
            if debug_mode:
                print("Invalid JSON response")
            return None

    except requests.exceptions.ConnectionError as e:
        if debug_mode:
            print(f"Connection failed: {str(e)}")
            print("Hint: Ensure the endpoint is accessible")
        return None
    except Exception as e:
        if debug_mode:
            print(f"GraphQL check failed: {str(e)}")
        return None


def draw_art():
    """ASCII banner for startup."""
    return r"""
    ____                 _        ____            
   / ___|_ __ __ _ _ __ | |__    / ___|___  _ __  
  | |  _| '__/ _` | '_ \| '_ \  | |   / _ \| '_ \ 
  | |_| | | | (_| | |_) | | | | | |__| (_) | |_) |
   \____|_|  \__,_| .__/|_| |_|  \____\___/| .__/ 
                   |_|                    |_|      
    GraphQL Cop - Security Analyzer
    """


def read_custom_wordlist(location):
    """Read a custom wordlist of endpoints."""
    wordlists = set()
    if os.path.exists(location):
        with open(location, 'r') as f:
            for line in f.read().splitlines():
                if not line.startswith('/'):
                    line = '/' + line
                wordlists.add(line)
    else:
        print(f'Could not find wordlist file: {location}')
    return wordlists
