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

import base64
import re
from collections.abc import Callable, Mapping
from datetime import datetime
from json import JSONEncoder, dumps, loads
from typing import Any, Final, Pattern

from dateutil.parser import isoparse

from cloudevents.core.base import BaseCloudEvent, CloudEventData, EventFactory
from cloudevents.core.formats.base import Format
from cloudevents.core.spec import SPECVERSION_V0_3, SPECVERSION_V1_0


def _format_datetime(value: datetime) -> str:
    dt = value.isoformat()
    # 'Z' denotes a UTC offset of 00:00 see
    # https://www.rfc-editor.org/rfc/rfc3339#section-2
    if dt.endswith("+00:00"):
        return dt.removesuffix("+00:00") + "Z"
    return dt


class _JSONEncoderWithDatetime(JSONEncoder):
    """
    Custom JSON encoder to handle datetime objects in the format required by the CloudEvents spec.
    """

    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return _format_datetime(obj)

        return super().default(obj)


class JSONFormat(Format):
    CONTENT_TYPE: Final[str] = "application/cloudevents+json"
    DEFAULT_CONTENT_TYPE: Final[str] = "application/json"
    JSON_CONTENT_TYPE_PATTERN: Pattern[str] = re.compile(
        r"^(application|text)/([a-zA-Z0-9\-\.]+\+)?json(;.*)?$"
    )

    def __init__(
        self,
        *,
        dumps_func: Callable[[Any], str | bytes] | None = None,
        loads_func: Callable[[str], Any] | None = None,
        dumps_kwargs: Mapping[str, Any] | None = None,
    ) -> None:
        """
        Initialize a JSONFormat instance with optional custom serialization behavior.

        :param dumps_func: Custom JSON serializer callable returning ``str`` or ``bytes``.
                           Mutually exclusive with ``dumps_kwargs``.
        :param loads_func: Custom JSON deserializer callable accepting ``str``.
        :param dumps_kwargs: Additional keyword arguments forwarded to :func:`json.dumps`
                             (for example ``{"ensure_ascii": False}``). ``cls`` defaults to
                             the built-in RFC 3339 datetime encoder unless overridden.
        """
        if dumps_func is not None and dumps_kwargs is not None:
            raise ValueError("Cannot specify both 'dumps_func' and 'dumps_kwargs'.")

        self._dumps_func = dumps_func
        self._loads_func: Callable[[str], Any] = loads_func or loads
        self._dumps_kwargs: dict[str, Any] = dict(dumps_kwargs) if dumps_kwargs else {}
        self._dumps_kwargs.setdefault("cls", _JSONEncoderWithDatetime)

    def _serialize(self, obj: Any) -> bytes:
        if self._dumps_func is not None:
            serialized = self._dumps_func(obj)
            if isinstance(serialized, bytes):
                return serialized
            return serialized.encode("utf-8")
        return dumps(obj, **self._dumps_kwargs).encode("utf-8")

    def read(
        self,
        event_factory: EventFactory | None,
        data: str | bytes,
    ) -> BaseCloudEvent:
        """
        Read a CloudEvent from a JSON formatted byte string.

        Supports both v0.3 and v1.0 CloudEvents:
        - v0.3: Uses 'datacontentencoding' attribute with 'data' field
        - v1.0: Uses 'data_base64' field (no datacontentencoding)

        :param event_factory: A factory function to create CloudEvent instances.
                             If None, automatically detects version from 'specversion' field.
        :param data: The JSON formatted byte array.
        :return: The CloudEvent instance.
        """
        decoded_data: str
        if isinstance(data, bytes):
            decoded_data = data.decode("utf-8")
        else:
            decoded_data = data

        # JSON null attributes have the same meaning as omitted attributes.
        # Only filter the envelope; null values inside data are payload content.
        event_attributes = {
            key: value
            for key, value in self._loads_func(decoded_data).items()
            if value is not None
        }

        # Auto-detect version if factory not provided
        if event_factory is None:
            from cloudevents.core.bindings.common import get_event_factory_for_version

            specversion = event_attributes.get("specversion", SPECVERSION_V1_0)
            event_factory = get_event_factory_for_version(specversion)

        if "time" in event_attributes:
            event_attributes["time"] = isoparse(event_attributes["time"])

        # Handle data field based on version
        specversion = event_attributes.get("specversion", SPECVERSION_V1_0)
        event_data: CloudEventData = event_attributes.pop("data", None)

        # v0.3: Check for datacontentencoding attribute
        if (
            specversion == SPECVERSION_V0_3
            and "datacontentencoding" in event_attributes
        ):
            encoding = event_attributes.get("datacontentencoding", "").lower()
            if encoding == "base64" and isinstance(event_data, str):
                # Decode base64 encoded data in v0.3
                event_data = base64.b64decode(event_data)

        # v1.0: Check for data_base64 field (when data is None)
        if event_data is None:
            event_data_base64 = event_attributes.pop("data_base64", None)
            if event_data_base64 is not None:
                event_data = base64.b64decode(event_data_base64)

        return event_factory(event_attributes, event_data)

    def write(self, event: BaseCloudEvent) -> bytes:
        """
        Write a CloudEvent to a JSON formatted byte string.

        Supports both v0.3 and v1.0 CloudEvents:
        - v0.3: Uses 'datacontentencoding: base64' with base64-encoded 'data' field
        - v1.0: Uses 'data_base64' field (no datacontentencoding)

        :param event: The CloudEvent to write.
        :return: The CloudEvent as a JSON formatted byte array.
        """
        event_data = event.get_data()
        event_dict: dict[str, Any] = dict(event.get_attributes())
        if isinstance(event_dict.get("time"), datetime):
            event_dict["time"] = _format_datetime(event_dict["time"])
        specversion = event_dict.get("specversion", SPECVERSION_V1_0)

        if event_data is not None:
            if isinstance(event_data, (bytes, bytearray)):
                # Handle binary data based on version
                if specversion == SPECVERSION_V0_3:
                    # v0.3: Use datacontentencoding with base64-encoded data field
                    event_dict["datacontentencoding"] = "base64"
                    event_dict["data"] = base64.b64encode(event_data).decode("utf-8")
                else:
                    # v1.0: Use data_base64 field
                    event_dict["data_base64"] = base64.b64encode(event_data).decode(
                        "utf-8"
                    )
            else:
                datacontenttype = event_dict.get(
                    "datacontenttype", self.DEFAULT_CONTENT_TYPE
                )
                if re.match(JSONFormat.JSON_CONTENT_TYPE_PATTERN, datacontenttype):
                    event_dict["data"] = event_data
                else:
                    event_dict["data"] = str(event_data)

        return self._serialize(event_dict)

    def write_data(
        self,
        data: CloudEventData,
        datacontenttype: str | None,
    ) -> bytes:
        """
        Serialize just the data payload for HTTP binary mode.

        This method is used by HTTP binary content mode to serialize only the event
        data (not the attributes) into the HTTP body.

        :param data: Event data to serialize (any JSON value, bytes, or None)
        :param datacontenttype: Content type of the data
        :return: Serialized data as bytes
        """
        if data is None:
            return b""

        # If data is already bytes, return as-is
        if isinstance(data, (bytes, bytearray)):
            return bytes(data)

        # If data is a string, encode as UTF-8
        if isinstance(data, str):
            return data.encode("utf-8")

        # Any other value (dict, list, number, bool) is serialized as JSON
        content_type = datacontenttype or self.DEFAULT_CONTENT_TYPE
        if isinstance(data, dict) and re.match(
            JSONFormat.JSON_CONTENT_TYPE_PATTERN, content_type
        ):
            return self._serialize(data)

        # otherwise we still try to generate a json-decodable string
        # if not possible (e.g. UUID, Decimal, set), a string representing
        try:
            return self._serialize(data)
        except TypeError:
            pass

        # according to the spec, we return an encoded string per default
        # careful: the result is not json-decodable as the dict keys are single-quoted
        return str(data).encode("utf-8")

    def read_data(self, body: bytes, datacontenttype: str | None) -> CloudEventData:
        """
        Deserialize data payload from HTTP binary mode body.

        This method is used by HTTP binary content mode to deserialize the HTTP body
        into event data based on the content type.

        :param body: HTTP body as bytes
        :param datacontenttype: Content type of the data
        :return: Deserialized data (the parsed value for JSON, str for text, bytes for binary)
        """
        if not body or len(body) == 0:
            return None

        # If content type indicates JSON, try to parse as JSON
        content_type = datacontenttype or self.DEFAULT_CONTENT_TYPE
        if re.match(JSONFormat.JSON_CONTENT_TYPE_PATTERN, content_type):
            try:
                decoded = body.decode("utf-8")
                parsed: CloudEventData = self._loads_func(decoded)
                return parsed
            except (ValueError, UnicodeDecodeError):
                # If JSON parsing fails, fall through to other handling
                pass

        # Try to decode as UTF-8 string
        try:
            return body.decode("utf-8")
        except UnicodeDecodeError:
            # If UTF-8 decoding fails, return as bytes
            return body

    def get_content_type(self) -> str:
        """
        Get the Content-Type header value for structured mode.

        :return: Content type string for CloudEvents structured content mode
        """
        return self.CONTENT_TYPE
