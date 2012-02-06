# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this file,
# You can obtain one at http://mozilla.org/MPL/2.0/.
""" Cornice default views.
"""

import re
import pprint
import StringIO

from pyramid.view import view_config
from pyramid.response import Response


_DEBUG_TMPL = """
<html>
 <head>
  <title>Debug information</title>
 </head>
 <body>
  <h1>Settings</h1>
  <pre>
   %(settings)s
  </pre>
  <h1>Request environ</h1>
  <pre>
   %(environ)s
  </pre>
  <h1>Additional information</h1>
  <pre>
  %(extra)s
  </pre>
 </body>
</html>"""


@view_config(route_name='mozsvc.heartbeat', renderer='string')
def heartbeat(request):
    """Simple health-checking heartbeat view.

    Monitoring services can check this hearbeat view to see if the server
    is up and running.
    """
    return 'OK'


@view_config(route_name='mozsvc.debug')
def debug(request, extra=""):
    """Simple debug view.

    This view dumps out useful information about the request, including config
    and environment information.  It should not be opened to the world, and
    so will only produce output if the setting "mozsvc.debug" is True.
    """
    if not request.registry.settings.get("mozsvc.debug", False):
        return "Debug output disabled.  Set mozsvc.debug=true to enable."

    sqluri = '(?P<scheme>mysql|sqlite)://(?P<login>.*?:.*)@(?P<url>.*)'
    sqluri = re.compile(sqluri)
    replacer = '\g<scheme>://****:****@\g<url>'

    # Utilty function for pretty-printing objects as a string.
    def dumpobj(obj):
        out = StringIO.StringIO()
        pprint.pprint(obj, out)
        out.seek(0)
        return out.read()

    # Sanitize the application settings so we don't print keys or passwords.
    settings = request.registry.settings.copy()
    for key, value in settings.iteritems():
        key_lower = key.lower()
        if 'password' in key_lower or 'key' in key_lower:
            settings[key] = '********'
        elif key_lower.endswith('sqluri'):
            new = sqluri.sub(replacer, value)
            if value != new:
                settings[key] = new

    data = {}
    data["settings"] = dumpobj(settings)
    data["environ"] = dumpobj(request.environ)
    data["extra"] = sqluri.sub(replacer, extra) if extra else "None"
    return Response(_DEBUG_TMPL % data, content_type="text/html")
