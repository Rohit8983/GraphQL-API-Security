"""Collect GraphiQL details."""
from lib.utils import request, curlify

def detect_graphiql(url, proxy, headers, debug):
    """Test for GraphiQL interface."""
    res = {
        'title': 'GraphiQL Interface',
        'description': 'GraphiQL Interface Detected',
        'severity': 'LOW',
        'color': 'yellow',
        'impact': 'Information Leakage',
        'result': False,
        'curl_verify': ''
    }

    try:
        response = request(url, proxy, headers)
        if response and response.status_code == 200:
            res['result'] = 'graphiql' in response.text.lower()
        if response:
            res['curl_verify'] = curlify(response)
        return res
    except:
        return res
