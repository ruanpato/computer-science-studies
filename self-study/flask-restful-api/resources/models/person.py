import re  # noqa: F401 - regex, for the validation still to be written

from ..helpers.person_helper import HelperPerson  # noqa: F401 - for the validation still to be written


class Person:
    # @Function: createPerson
    # @Argumens: dict{
    #               name: (string),
    #               title: (string), [maybe don't have this field]
    #               email: (string),
    #               date: (string),
    #            }
    # @Returns: 1 if successfully insert, if data is invalid 0
    # @Description: This function verify if data is valid, and if's try insert in database
    def createPerson(self, person):
        pass
        # Code to validate fields.
