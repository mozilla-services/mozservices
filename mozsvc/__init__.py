# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this file,
# You can obtain one at http://mozilla.org/MPL/2.0/.


def includeme(config):
    """Include the mozsvc defaults into a Pyramid application config.

    This function allows you to include the following default behaviours
    into your Pyramid application config:

        * add a /__heartbeat__ route and default view implementation
        * add a /__debug__ route and default view implementation

    """
    config.add_route('mozsvc.heartbeat', '/__heartbeat__')
    config.add_route('mozsvc.debug', '/__debug__')
    config.scan('mozsvc.views')
