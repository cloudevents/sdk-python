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

from datetime import datetime, timezone
from decimal import Decimal
from json import dumps, loads
from typing import Any
from uuid import UUID

import pytest

from cloudevents.core.base import BaseCloudEvent, CloudEventData, EventFactory
from cloudevents.core.bindings.http import (
    from_binary,
    from_structured,
    to_binary,
    to_structured,
)
from cloudevents.core.formats.json import JSONFormat
from cloudevents.core.v03.event import CloudEvent as CloudEventV03
from cloudevents.core.v1.event import CloudEvent


def test_write_cloud_event_to_json_with_attributes_only() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "datacontenttype": "application/json",
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data=None)
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject"}'.encode(
            "utf-8"
        )
    )


def test_write_cloud_event_to_json_with_data_as_json() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "datacontenttype": "application/json",
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data={"key": "value"})
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject", "data": {"key": "value"}}'.encode(
            "utf-8"
        )
    )


def test_write_cloud_event_to_json_with_data_as_bytes() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "datacontenttype": "application/json",
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data=b"test")
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject", "data_base64": "dGVzdA=="}'.encode(
            "utf-8"
        )
    )


def test_write_cloud_event_to_json_with_data_as_str_and_content_type_not_json() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "datacontenttype": "text/plain",
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data="test")
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "text/plain", "dataschema": "http://example.com/schema", "subject": "test_subject", "data": "test"}'.encode(
            "utf-8"
        )
    )


def test_write_cloud_event_to_json_with_no_content_type_set_and_data_as_str() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data="I'm just a string")
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "dataschema": "http://example.com/schema", "subject": "test_subject", "data": "I\'m just a string"}'.encode(
            "utf-8"
        )
    )


def test_write_cloud_event_to_json_with_no_content_type_set_and_data_as_json() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        "dataschema": "http://example.com/schema",
        "subject": "test_subject",
    }
    event = CloudEvent(attributes=attributes, data={"key": "value"})
    formatter = JSONFormat()
    result = formatter.write(event)

    assert (
        result
        == '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "dataschema": "http://example.com/schema", "subject": "test_subject", "data": {"key": "value"}}'.encode(
            "utf-8"
        )
    )


def test_read_cloud_event_from_json_with_attributes_only() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject"}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_id() == "123"
    assert result.get_source() == "source"
    assert result.get_type() == "type"
    assert result.get_specversion() == "1.0"
    assert result.get_time() == datetime(
        2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc
    )
    assert result.get_datacontenttype() == "application/json"
    assert result.get_dataschema() == "http://example.com/schema"
    assert result.get_subject() == "test_subject"
    assert result.get_data() is None


def test_read_cloud_event_from_json_with_bytes_as_data() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject", "data_base64": "dGVzdA=="}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_id() == "123"
    assert result.get_source() == "source"
    assert result.get_type() == "type"
    assert result.get_specversion() == "1.0"
    assert result.get_time() == datetime(
        2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc
    )
    assert result.get_datacontenttype() == "application/json"
    assert result.get_dataschema() == "http://example.com/schema"
    assert result.get_subject() == "test_subject"
    assert result.get_data() == b"test"


def test_read_cloud_event_from_json_with_json_as_data() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "time": "2023-10-25T17:09:19.736166Z", "datacontenttype": "application/json", "dataschema": "http://example.com/schema", "subject": "test_subject", "data": {"key": "value"}}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_id() == "123"
    assert result.get_source() == "source"
    assert result.get_type() == "type"
    assert result.get_specversion() == "1.0"
    assert result.get_time() == datetime(
        2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc
    )
    assert result.get_datacontenttype() == "application/json"
    assert result.get_dataschema() == "http://example.com/schema"
    assert result.get_subject() == "test_subject"
    assert result.get_data() == {"key": "value"}


def test_write_cloud_event_with_extension_attributes() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "customext1": "value1",
        "customext2": 123,
    }
    event = CloudEvent(attributes=attributes, data=None)
    formatter = JSONFormat()
    result = formatter.write(event)

    assert b'"customext1": "value1"' in result
    assert b'"customext2": 123' in result


def test_read_cloud_event_with_extension_attributes() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "customext1": "value1", "customext2": 123}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_extension("customext1") == "value1"
    assert result.get_extension("customext2") == 123


def test_write_cloud_event_with_different_json_content_types() -> None:
    test_cases = [
        ("application/vnd.api+json", {"key": "value"}),
        ("text/json", {"key": "value"}),
        ("application/json; charset=utf-8", {"key": "value"}),
    ]

    for content_type, data in test_cases:
        attributes = {
            "id": "123",
            "source": "source",
            "type": "type",
            "specversion": "1.0",
            "datacontenttype": content_type,
        }
        event = CloudEvent(attributes=attributes, data=data)
        formatter = JSONFormat()
        result = formatter.write(event)

        assert b'"data": {"key": "value"}' in result


def test_read_cloud_event_with_string_data() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "data": "plain string data"}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_data() == "plain string data"


def test_write_cloud_event_with_utc_timezone_z_suffix() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
        "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
    }
    event = CloudEvent(attributes=attributes, data=None)
    formatter = JSONFormat()
    result = formatter.write(event)

    assert b'"time": "2023-10-25T17:09:19.736166Z"' in result


def test_write_cloud_event_with_unicode_data() -> None:
    attributes = {
        "id": "123",
        "source": "source",
        "type": "type",
        "specversion": "1.0",
    }
    event = CloudEvent(attributes=attributes, data="Hello 世界 🌍")
    formatter = JSONFormat()
    result = formatter.write(event)

    decoded = result.decode("utf-8")
    assert '"data": "Hello' in decoded
    assert "Hello" in decoded


def test_read_cloud_event_with_unicode_data() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0", "data": "Hello 世界 🌍"}'.encode(
        "utf-8"
    )
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_data() == "Hello 世界 🌍"


def test_read_cloud_event_from_string_input() -> None:
    data = '{"id": "123", "source": "source", "type": "type", "specversion": "1.0"}'
    formatter = JSONFormat()
    result = formatter.read(CloudEvent, data)

    assert result.get_id() == "123"
    assert result.get_source() == "source"


@pytest.mark.parametrize(
    "content_type", [None, "application/json", "application/octet-stream"]
)
def test_write_data_dict(content_type: str) -> None:
    formatter = JSONFormat()
    data = {"key": "value", "nested": {"a": 1}}
    result = formatter.write_data(data, datacontenttype=content_type)

    assert isinstance(result, bytes)
    assert loads(result) == data


@pytest.mark.parametrize(
    "content_type", [None, "application/json", "application/octet-stream"]
)
@pytest.mark.parametrize("data", [["a", {"b": None}], True, 1.5])
def test_write_data_non_dict_json_value(
    content_type: str | None, data: CloudEventData
) -> None:
    formatter = JSONFormat()
    result = formatter.write_data(data, datacontenttype=content_type)

    assert isinstance(result, bytes)
    assert loads(result) == data


@pytest.mark.parametrize(
    "content_type", [None, "application/json", "application/octet-stream"]
)
@pytest.mark.parametrize("data", [UUID(int=1), Decimal("1.5"), {"a"}])
def test_write_data_non_json_encodable_value(
    content_type: str | None, data: CloudEventData
) -> None:
    formatter = JSONFormat()
    result = formatter.write_data(data, datacontenttype=content_type)

    assert result == str(data).encode("utf-8")


@pytest.mark.parametrize("event_class", [CloudEvent, CloudEventV03])
@pytest.mark.parametrize("data", [["a", {"b": None}], True, 1, 1.5])
def test_non_dict_json_value_binary_round_trip(
    event_class: EventFactory, data: CloudEventData
) -> None:
    event = event_class(
        {
            "type": "com.example.test",
            "source": "/test",
            "datacontenttype": "application/json",
        },
        data,
    )

    message = to_binary(event, JSONFormat())
    parsed_data: CloudEventData = from_binary(
        message, JSONFormat(), event_class
    ).get_data()

    assert parsed_data == data


@pytest.mark.parametrize("content_type", [None, "application/json"])
def test_read_data_json_body(content_type: str) -> None:
    formatter = JSONFormat()
    body = b'{"key": "value"}'
    result = formatter.read_data(body, content_type)

    assert result == {"key": "value"}


@pytest.mark.parametrize("factory", [None, CloudEvent])
@pytest.mark.parametrize(
    "attribute", ["time", "subject", "dataschema", "datacontenttype", "extension"]
)
def test_read_null_attributes_as_absent(
    factory: EventFactory | None, attribute: str
) -> None:
    attributes: dict[str, Any] = {
        "id": "123",
        "source": "/example",
        "type": "example.created",
        "specversion": "1.0",
    }
    attributes[attribute] = None
    attributes["data"] = {"nested": None, "value": False, "count": 0}
    event = JSONFormat().read(factory, dumps(attributes))
    if attribute == "time":
        # Missing time is defaulted by CloudEvent, just as with an omitted JSON member.
        assert isinstance(event.get_attributes()["time"], datetime)
    else:
        assert attribute not in event.get_attributes()
    assert event.get_data() == {"nested": None, "value": False, "count": 0}


def test_read_null_attributes_are_not_passed_to_custom_factory() -> None:
    received: dict[str, Any] = {}

    def factory(attributes: dict[str, Any], data: Any) -> BaseCloudEvent:
        received.update(attributes)
        return CloudEvent(attributes, data)

    event = JSONFormat().read(
        factory,
        '{"id":"123","source":"/example","type":"test","specversion":"1.0","time":null,"subject":null,"extension":null,"data":null}',
    )
    assert "time" not in received
    assert "subject" not in received
    assert "extension" not in received
    assert event.get_data() is None


def test_write_and_write_data_with_ensure_ascii_false() -> None:
    user_kwargs = {"ensure_ascii": False}
    formatter = JSONFormat(dumps_kwargs=user_kwargs)
    assert "cls" not in user_kwargs

    event = CloudEvent(
        attributes={
            "id": "123",
            "source": "/source",
            "type": "com.example.unicode",
            "specversion": "1.0",
            "subject": "café",
            "time": datetime(2023, 10, 25, 17, 9, 19, 736166, tzinfo=timezone.utc),
        },
        data={"name": "Øü"},
    )

    structured = formatter.write(event).decode("utf-8")
    assert '"name": "Øü"' in structured
    assert '"subject": "café"' in structured
    assert '"time": "2023-10-25T17:09:19.736166Z"' in structured
    assert "\\u00d8" not in structured

    binary_body = formatter.write_data({"name": "Øü"}, "application/json").decode(
        "utf-8"
    )
    assert '"name": "Øü"' in binary_body
    assert "\\u00d8" not in binary_body

    msg = to_structured(event, formatter)
    assert "Øü".encode("utf-8") in msg.body
    round_tripped = from_structured(msg, formatter, CloudEvent)
    assert round_tripped.get_data() == {"name": "Øü"}
    assert round_tripped.get_subject() == "café"


def test_custom_dumps_and_loads_funcs() -> None:
    calls: list[str] = []

    def custom_dumps(obj: Any) -> bytes:
        calls.append("dumps")
        return dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def custom_loads(raw: str) -> Any:
        calls.append("loads")
        return loads(raw)

    formatter = JSONFormat(dumps_func=custom_dumps, loads_func=custom_loads)
    event = CloudEvent(
        attributes={
            "id": "1",
            "source": "/s",
            "type": "t",
            "specversion": "1.0",
        },
        data={"city": "München"},
    )
    raw = formatter.write(event)
    assert b'"city":"M\xc3\xbcnchen"' in raw
    parsed = formatter.read(CloudEvent, raw)
    assert parsed.get_data() == {"city": "München"}
    assert calls == ["dumps", "loads"]

    calls.clear()
    binary_data = formatter.write_data({"city": "München"}, "application/json")
    assert binary_data == '{"city":"München"}'.encode("utf-8")
    assert formatter.read_data(binary_data, "application/json") == {"city": "München"}
    assert calls == ["dumps", "loads"]


def test_json_format_rejects_both_dumps_func_and_dumps_kwargs() -> None:
    with pytest.raises(ValueError, match="Cannot specify both"):
        JSONFormat(dumps_func=dumps, dumps_kwargs={"ensure_ascii": False})
