#  Copyright 2018-Present The CloudEvents Authors
#
#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.

import re
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Final

from cloudevents.core.base import BaseCloudEvent, CloudEventData
from cloudevents.core.exceptions import (
    BaseCloudEventException,
    CloudEventValidationError,
    CustomExtensionAttributeError,
    InvalidAttributeTypeError,
    InvalidAttributeValueError,
    MissingRequiredAttributeError,
)
from cloudevents.core.spec import SPECVERSION_V0_3

REQUIRED_ATTRIBUTES: Final[list[str]] = ["id", "source", "type", "specversion"]
OPTIONAL_ATTRIBUTES: Final[list[str]] = [
    "datacontenttype",
    "datacontentencoding",
    "schemaurl",
    "subject",
    "time",
]


class CloudEvent(BaseCloudEvent):
    """
    CloudEvents v0.3 implementation.

    This class represents a CloudEvent conforming to the v0.3 specification.
    See https://github.com/cloudevents/spec/blob/v0.3/spec.md for details.
    """

    def __init__(
        self,
        attributes: dict[str, Any],
        data: CloudEventData = None,
    ) -> None:
        """
        :param attributes: The attributes of the CloudEvent instance.
            If not provided, ``specversion`` defaults to ``"0.3"``,
            ``id`` to a UUID4, and ``time`` to the current UTC timestamp.
        :param data: The payload of the CloudEvent instance.
        :raises CloudEventValidationError: If any of the required attributes
            are missing or have invalid values.
        """
        # Copy so that the generated defaults don't end up in the caller's dict.
        attributes = dict(attributes)
        if "specversion" not in attributes:
            attributes["specversion"] = SPECVERSION_V0_3
        if "id" not in attributes:
            attributes["id"] = str(uuid.uuid4())
        if "time" not in attributes:
            attributes["time"] = datetime.now(timezone.utc)

        self._validate_attribute(attributes=attributes)
        self._attributes: dict[str, Any] = attributes
        self._data: CloudEventData = data

    @staticmethod
    def _validate_attribute(attributes: dict[str, Any]) -> None:
        """
        Validates the attributes of the CloudEvent as per the CloudEvents v0.3 specification.

        See https://github.com/cloudevents/spec/blob/v0.3/spec.md#required-attributes
        """
        errors: dict[str, list[BaseCloudEventException]] = defaultdict(list)
        errors.update(CloudEvent._validate_required_attributes(attributes=attributes))
        errors.update(CloudEvent._validate_optional_attributes(attributes=attributes))
        errors.update(CloudEvent._validate_extension_attributes(attributes=attributes))
        if errors:
            raise CloudEventValidationError(errors=errors)

    @staticmethod
    def _validate_required_attributes(
        attributes: dict[str, Any],
    ) -> dict[str, list[BaseCloudEventException]]:
        """
        Validates the types of the required attributes.

        :param attributes: The attributes of the CloudEvent instance.
        :return: A dictionary of validation error messages.
        """
        errors: dict[str, list[BaseCloudEventException]] = defaultdict(list)

        if "id" not in attributes:
            errors["id"].append(MissingRequiredAttributeError(attribute_name="id"))
        if not attributes.get("id"):
            errors["id"].append(
                InvalidAttributeValueError(
                    attribute_name="id", msg="Attribute 'id' must not be None or empty"
                )
            )
        if not isinstance(attributes.get("id"), str):
            errors["id"].append(
                InvalidAttributeTypeError(attribute_name="id", expected_type=str)
            )

        if "source" not in attributes:
            errors["source"].append(
                MissingRequiredAttributeError(attribute_name="source")
            )
        if not attributes.get("source"):
            errors["source"].append(
                InvalidAttributeValueError(
                    attribute_name="source",
                    msg="Attribute 'source' must not be None or empty",
                )
            )
        if not isinstance(attributes.get("source"), str):
            errors["source"].append(
                InvalidAttributeTypeError(attribute_name="source", expected_type=str)
            )

        if "type" not in attributes:
            errors["type"].append(MissingRequiredAttributeError(attribute_name="type"))
        if not attributes.get("type"):
            errors["type"].append(
                InvalidAttributeValueError(
                    attribute_name="type",
                    msg="Attribute 'type' must not be None or empty",
                )
            )
        if not isinstance(attributes.get("type"), str):
            errors["type"].append(
                InvalidAttributeTypeError(attribute_name="type", expected_type=str)
            )

        if "specversion" not in attributes:
            errors["specversion"].append(
                MissingRequiredAttributeError(attribute_name="specversion")
            )
        if not isinstance(attributes.get("specversion"), str):
            errors["specversion"].append(
                InvalidAttributeTypeError(
                    attribute_name="specversion", expected_type=str
                )
            )
        if attributes.get("specversion") != SPECVERSION_V0_3:
            errors["specversion"].append(
                InvalidAttributeValueError(
                    attribute_name="specversion",
                    msg=f"Attribute 'specversion' must be '{SPECVERSION_V0_3}'",
                )
            )
        return errors

    @staticmethod
    def _validate_optional_attributes(
        attributes: dict[str, Any],
    ) -> dict[str, list[BaseCloudEventException]]:
        """
        Validates the types and values of the optional attributes.

        :param attributes: The attributes of the CloudEvent instance.
        :return: A dictionary of validation error messages.
        """
        errors: dict[str, list[BaseCloudEventException]] = defaultdict(list)

        if "time" in attributes:
            if not isinstance(attributes["time"], datetime):
                errors["time"].append(
                    InvalidAttributeTypeError(
                        attribute_name="time", expected_type=datetime
                    )
                )
            if hasattr(attributes["time"], "tzinfo") and not attributes["time"].tzinfo:
                errors["time"].append(
                    InvalidAttributeValueError(
                        attribute_name="time",
                        msg="Attribute 'time' must be timezone aware",
                    )
                )
        if "subject" in attributes:
            if not isinstance(attributes["subject"], str):
                errors["subject"].append(
                    InvalidAttributeTypeError(
                        attribute_name="subject", expected_type=str
                    )
                )
            if not attributes["subject"]:
                errors["subject"].append(
                    InvalidAttributeValueError(
                        attribute_name="subject",
                        msg="Attribute 'subject' must not be empty",
                    )
                )
        if "datacontenttype" in attributes:
            if not isinstance(attributes["datacontenttype"], str):
                errors["datacontenttype"].append(
                    InvalidAttributeTypeError(
                        attribute_name="datacontenttype", expected_type=str
                    )
                )
            if not attributes["datacontenttype"]:
                errors["datacontenttype"].append(
                    InvalidAttributeValueError(
                        attribute_name="datacontenttype",
                        msg="Attribute 'datacontenttype' must not be empty",
                    )
                )
        if "datacontentencoding" in attributes:
            if not isinstance(attributes["datacontentencoding"], str):
                errors["datacontentencoding"].append(
                    InvalidAttributeTypeError(
                        attribute_name="datacontentencoding", expected_type=str
                    )
                )
            if not attributes["datacontentencoding"]:
                errors["datacontentencoding"].append(
                    InvalidAttributeValueError(
                        attribute_name="datacontentencoding",
                        msg="Attribute 'datacontentencoding' must not be empty",
                    )
                )
        if "schemaurl" in attributes:
            if not isinstance(attributes["schemaurl"], str):
                errors["schemaurl"].append(
                    InvalidAttributeTypeError(
                        attribute_name="schemaurl", expected_type=str
                    )
                )
            if not attributes["schemaurl"]:
                errors["schemaurl"].append(
                    InvalidAttributeValueError(
                        attribute_name="schemaurl",
                        msg="Attribute 'schemaurl' must not be empty",
                    )
                )
        return errors

    @staticmethod
    def _validate_extension_attributes(
        attributes: dict[str, Any],
    ) -> dict[str, list[BaseCloudEventException]]:
        """
        Validates the extension attributes.

        :param attributes: The attributes of the CloudEvent instance.
        :return: A dictionary of validation error messages.
        """
        errors: dict[str, list[BaseCloudEventException]] = defaultdict(list)
        extension_attributes = [
            key
            for key in attributes.keys()
            if key not in REQUIRED_ATTRIBUTES and key not in OPTIONAL_ATTRIBUTES
        ]
        for extension_attribute in extension_attributes:
            if extension_attribute == "data":
                errors[extension_attribute].append(
                    CustomExtensionAttributeError(
                        attribute_name=extension_attribute,
                        msg="Extension attribute 'data' is reserved and must not be used",
                    )
                )
            if not (1 <= len(extension_attribute)):
                errors[extension_attribute].append(
                    CustomExtensionAttributeError(
                        attribute_name=extension_attribute,
                        msg=f"Extension attribute name must be at least 1 character long but was '{extension_attribute}'",
                    )
                )
            if not re.match(r"^[a-z0-9]+$", extension_attribute):
                errors[extension_attribute].append(
                    CustomExtensionAttributeError(
                        attribute_name=extension_attribute,
                        msg=f"Extension attribute '{extension_attribute}' should only contain lowercase letters and numbers",
                    )
                )
        return errors

    def get_id(self) -> str:
        return self._attributes["id"]  # type: ignore

    def get_source(self) -> str:
        return self._attributes["source"]  # type: ignore

    def get_type(self) -> str:
        return self._attributes["type"]  # type: ignore

    def get_specversion(self) -> str:
        return self._attributes["specversion"]  # type: ignore

    def get_datacontenttype(self) -> str | None:
        return self._attributes.get("datacontenttype")

    def get_dataschema(self) -> str | None:
        """
        Get the dataschema attribute.

        Note: In v0.3, this is called 'schemaurl'. This method provides
        compatibility with the BaseCloudEvent interface.
        """
        return self._attributes.get("schemaurl")

    def get_subject(self) -> str | None:
        return self._attributes.get("subject")

    def get_time(self) -> datetime | None:
        return self._attributes.get("time")

    def get_extension(self, extension_name: str) -> Any:
        return self._attributes.get(extension_name)

    def get_data(self) -> CloudEventData:
        return self._data

    def get_attributes(self) -> dict[str, Any]:
        """Return a shallow copy of the event attributes."""
        return self._attributes.copy()

    # v0.3 specific methods

    def get_datacontentencoding(self) -> str | None:
        """
        Get the datacontentencoding attribute (v0.3 only).

        This attribute was removed in v1.0.
        """
        return self._attributes.get("datacontentencoding")

    def get_schemaurl(self) -> str | None:
        """
        Get the schemaurl attribute (v0.3 only).

        This attribute was renamed to 'dataschema' in v1.0.
        """
        return self._attributes.get("schemaurl")
