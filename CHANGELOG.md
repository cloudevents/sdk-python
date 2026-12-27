# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Added an opt-in `unescape_header_value` argument to `from_binary`, `from_http`,
  `from_binary_event` and `from_http_event` in the HTTP binding. It removes HTTP quoted-string
  syntax (RFC 9110) from `ce-` header values before percent-decoding. ([#333])

### Changed

- Updated project maintainers list. ([#293])
- Updated PyPI release workflow to skip publishing when a version tag already exists. ([#321])
- Clarified `HTTPMessage` mutability in documentation. ([#328])
- Updated CI GitHub Actions to latest SHA-pinned versions and migrated pinned Ubuntu runners to `ubuntu-26.04`. ([#329])
- Updated dev dependencies and pre-commit hook versions. ([#330])
- Widened the type of event data to include lists, numbers and booleans through the new
  `cloudevents.core.base.CloudEventData` alias. `BaseCloudEvent.get_data()` and
  `Format.read_data()` now return this wider type, so type-checked code that handles only
  `dict`, `str`, `bytes` and `None` might need to narrow the result. Custom event factories and
  `Format` implementations need to accept it. ([#312])

### Fixed

- Fixed Kafka binary mode unmarshalling to ignore unrelated binary header values. ([#308])
- Fixed JSON decoding to treat `null` attribute values as omitted per the CloudEvents specification. ([#309])
- Fixed binary content mode producing invalid JSON for list, boolean and other non-dict JSON data (e.g. `['a']` instead of `["a"]`). ([#312])
- Fixed JSON media type detection for mixed case and spaces or tabs before `;`. ([#341])
  Binary reads now return parsed JSON instead of a string. If you previously called `json.loads(event.get_data())`, use `event.get_data()` directly.
  Structured writes now emit JSON values instead of their string representations and raise `TypeError` for data that cannot be JSON-encoded.
- Fixed the `CloudEvent` constructor writing the generated `id`, `time` and `specversion` into
  the `attributes` dict passed by the caller. Events created from the same dict no longer share
  an `id` and `time`. Code that reads these values from that dict needs to use the event instead. ([#344])

## [2.2.0] — 2026-06-11

### Changed

- Updated dev and build-time dependencies. ([#294])

### Fixed

- Fixed an issue where setting a non-JSON datacontenttype (e.g.,
  application/octet-stream) with dict data produced non-JSON-decodable output; now
  best-effort json-encoding is applied regardless of datacontenttype. ([#291], [#297])
- Updated behavior when datacontenttype is unset: now treats events as application/json
  in line with spec recommendation. ([#291], [#297])

## [2.1.0] — 2026-05-26

### Added

- Added [RabbitMQ][rabbit-mq-spec] protocol binding for CloudEvents. ([#284])

[rabbit-mq-spec]: https://github.com/knative-extensions/eventing-rabbitmq/blob/main/cloudevents-protocol-spec/spec.md

## [2.0.0] — 2026-03-24

### Changed

- Released stable v2.0.0. See [migration](./MIGRATION.md) for details and migration
  guidelines. ([#279])

## [2.0.0-alpha6] — 2026-03-22

### Changed

- Updated tooling and workflows. ([#278])

### Fixed

- Fixed the v1 compatibility layer. ([#276])

## [2.0.0-alpha5] — 2026-03-22

### Changed

- Improved spec compatibility of attributes processing. ([#275])

## [2.0.0-alpha4] — 2026-03-14

### Changed

- CloudEvents v2 is ready to become the main version. ([#273])

## [1.12.1] — 2026-03-12

### Changed

- CloudEvents v1 moved to security fixes support stage.
  CloudEvents v2 is a rewrite with ongoing development. ([#271])

## [1.12.0] — 2025-06-02

### Changed

- Dropped Python3.8 support while it has reached EOL. ([#249])

## [1.11.1] — 2025-05-23

### Fixed
- Kafka `conversion` marshaller and unmarshaller typings ([#240])
- Improved public API type annotations and fixed unit test type errors ([#248])

## [1.11.0] — 2024-06-20

### Fixed
- Pydantic v2 `examples` keyword usage and improved typings handling ([#235])
- Kafka `to_binary` check for invalid `content-type` attribute ([#232])

### Changed

- Dropped Python3.7 from CI while its EOL. ([#236])

## [1.10.1] — 2023-10-30

### Fixed
- Fixed Pydantic v2 `to_json` (and `to_structured`) conversion ([#229])

## [1.10.0] — 2023-09-25
### Added
- Pydantic v2 support. ([#219])
- Pydantic v2 to v1 compatibility layer. ([#218])
- Governance docs per main CE discussions. ([#221])

## [1.9.0] — 2023-01-04
### Added
- Added typings to the codebase. ([#207])
- Added Python3.11 support. ([#209])

## [1.8.0] — 2022-12-08
### Changed
- Dropped support of Python 3.6 that has reached EOL almost a year ago.
  [v1.7.1](https://pypi.org/project/cloudevents/1.7.1/) is the last
  one to support Python 3.6 ([#208])

## [1.7.1] — 2022-11-21
### Fixed
- Fixed Pydantic extras dependency constraint (backport of v1.6.3, [#204])

### Changed
- Refined build and publishing process. Added SDist to the released package ([#202])

## [1.7.0] — 2022-11-17
### Added
- Added [Kafka](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/bindings/kafka-protocol-binding.md)
  support ([#197], thanks [David Martines](https://github.com/davidwmartines))

## [1.6.3] — 2022-11-21
### Fixed
- Fixed Pydantic extras dependency constraint ([#204])

## [1.6.2] — 2022-10-18
### Added
- Added `get_attributes` API to the `CloudEvent` API. The method returns a read-only
  view on the event attributes. ([#195])

## [1.6.1] — 2022-08-18
### Fixed
- Missing `to_json` import. ([#191])


## [1.6.0] — 2022-08-17
### Added
- A new `CloudEvent` optional `pydantic` model class is available in the
  `cloudevents.pydantic.event` module. The new model enables the integration of
   CloudEvents in your existing pydantic models or integration with pydantic
    dependent systems such as FastAPI. ([#182])

### Changed
- Deprecated `cloudevents.http.event_type` module,
    moved under `cloudevents.sdk.converters`.
- Deprecated `cloudevents.http.json_methods` module,
    moved under `cloudevents.http.conversion`.
- Deprecated `cloudevents.http.http_methods` module,
    moved under `cloudevents.http.conversion`.
- Deprecated `cloudevents.http.util` module.

### Fixed
- Multiple PEP issues, license headers, module-level exports. ([#188])


## [1.5.0] — 2022-08-06
### Added
- A new `CloudEvent` abstract class is available in the `cloudevents.abstract.event`
  module. The new abstraction simplifies creation of custom framework-specific
  implementations of `CloudEvents` wrappers ([#186])
### Fixed
- Malformed unicode buffer encoded in `base_64` json field no-longer fail CloudEvent
 class construction ([#184])

### Changed
- Default branch changed from `master` to `main` ([#180])


## [1.4.0] — 2022-07-14
### Added
- Added `.get` accessor for even properties ([#165])
- Added type information for all event member functions ([#173])

### Fixed
-  Fixed event `__eq__` operator raising `AttributeError` on non-CloudEvent values ([#172])

### Changed
- Code quality and styling tooling is unified and configs compatibility is ensured ([#167])
- CI configurations updated and added macOS and Windows tests ([#169])
- Copyright is unified with the other SDKs and updated/added where needed. ([#170])

### Removed
- `docs` folder and related unused tooling ([#168])


## [1.3.0] — 2022-07-09
### Added
- Python 3.9 support ([#144])
- Python 3.10 support ([#150])
- Automatic CLO checks ([#158], [#159], [#160])

### Fixed
- `ce-datacontenttype` is not longer generated for binary representation ([#138])
- Fixed typings issues ([#149])
- The package redistributive ability by inlining required `pypi-packaging.py` functions ([#151])

## [1.2.0] — 2020-08-20
### Added
- Added GenericException, DataMarshallingError and DataUnmarshallingError ([#120])

## [1.1.0] — 2020-08-18
### Changed
- Changed from_http to now expect headers argument before data ([#110])
- Renamed exception names ([#111])

### Fixed
- Fixed from_http bugs with data of type None, or not dict-like ([#119])

### Deprecated
- Renamed to_binary_http and to_structured_http. ([#108])

## [1.0.1] — 2020-08-14
### Added
- CloudEvent exceptions and event type checking in http module ([#96])
- CloudEvent equality override ([#98])

## [1.0.0] — 2020-08-11
### Added
- Update types and handle data_base64 structured ([#34])
- Added a user friendly CloudEvent class with data validation ([#36])
- CloudEvent structured cloudevent support ([#47])
- Separated http methods into cloudevents.http module ([#60])
- Implemented to_json and from_json in http module ([#72])

### Fixed
- Fixed top level extensions bug ([#71])

### Removed
- Removed support for Cloudevents V0.2 and V0.1 ([#43])

## [0.3.0] — 2020-07-11
### Added
- Added Cloudevents V0.3 and V1 implementations ([#22])
- Add helpful text to README ([#23])
- Add link to email in README ([#27])

### Fixed
- Fix small bug with extensions ([#25])

## [0.2.4] - 2019-06-07
### Fixed
- Fix typo in extensions ([#21])

## [0.2.3] - 2019-04-20
### Changed
- Update sample scripts ([#15])

### Fixed
- Move Sphinx dependency out of package depedency ([#17])

## [0.2.2] - 2019-01-16
### Added
- Adding web app tests ([#13])

### Fixed
- Add content-type for long-description. ([#11])

## [0.2.1] - 2019-01-16
### Changed
- Consolidating return types ([#7])
- Updates for binary encoding ([#9])
- 0.2 force improvements ([#10])

## [0.2.0] - 2018-12-08
### Changed
- Make SDK compliant wtih CloudEvents SDK spec ([#2])

## [0.0.1] - 2018-11-19
### Added
- Initial release

[Unreleased]: https://github.com/cloudevents/sdk-python/compare/2.2.0...HEAD
[2.2.0]: https://github.com/cloudevents/sdk-python/compare/2.1.0...2.2.0
[2.1.0]: https://github.com/cloudevents/sdk-python/compare/2.0.0...2.1.0
[2.0.0]: https://github.com/cloudevents/sdk-python/compare/2.0.0-alpha6...2.0.0
[2.0.0-alpha6]: https://github.com/cloudevents/sdk-python/compare/2.0.0-alpha5...2.0.0-alpha6
[2.0.0-alpha5]: https://github.com/cloudevents/sdk-python/compare/2.0.0-alpha4...2.0.0-alpha5
[2.0.0-alpha4]: https://github.com/cloudevents/sdk-python/compare/2.0.0-alpha3...2.0.0-alpha4
[1.12.1]: https://github.com/cloudevents/sdk-python/compare/1.12.0...088b46c
[1.12.0]: https://github.com/cloudevents/sdk-python/compare/1.11.1...1.12.0
[1.11.1]: https://github.com/cloudevents/sdk-python/compare/1.11.0...1.11.1
[1.11.0]: https://github.com/cloudevents/sdk-python/compare/1.10.1...1.11.0
[1.10.1]: https://github.com/cloudevents/sdk-python/compare/1.10.0...1.10.1
[1.10.0]: https://github.com/cloudevents/sdk-python/compare/1.9.0...1.10.0
[1.9.0]: https://github.com/cloudevents/sdk-python/compare/1.8.0...1.9.0
[1.8.0]: https://github.com/cloudevents/sdk-python/compare/1.7.0...1.8.0
[1.7.1]: https://github.com/cloudevents/sdk-python/compare/1.7.0...119264c
[1.7.0]: https://github.com/cloudevents/sdk-python/compare/1.6.0...1.7.0
[1.6.3]: https://github.com/cloudevents/sdk-python/compare/1.6.2...1.6.3
[1.6.2]: https://github.com/cloudevents/sdk-python/compare/1.6.1...1.6.2
[1.6.1]: https://github.com/cloudevents/sdk-python/compare/1.6.0...1.6.1
[1.6.0]: https://github.com/cloudevents/sdk-python/compare/1.5.0...1.6.0
[1.5.0]: https://github.com/cloudevents/sdk-python/compare/1.4.0...1.5.0
[1.4.0]: https://github.com/cloudevents/sdk-python/compare/1.3.0...1.4.0
[1.3.0]: https://github.com/cloudevents/sdk-python/compare/1.2.0...1.3.0
[1.2.0]: https://github.com/cloudevents/sdk-python/compare/1.1.0...1.2.0
[1.1.0]: https://github.com/cloudevents/sdk-python/compare/1.0.1...1.1.0
[1.0.1]: https://github.com/cloudevents/sdk-python/compare/1.0.0...1.0.1
[1.0.0]: https://github.com/cloudevents/sdk-python/compare/0.3.0...1.0.0
[0.3.0]: https://github.com/cloudevents/sdk-python/compare/0.2.4...0.3.0
[0.2.4]: https://github.com/cloudevents/sdk-python/compare/0.2.3...0.2.4
[0.2.3]: https://github.com/cloudevents/sdk-python/compare/0.2.2...0.2.3
[0.2.2]: https://github.com/cloudevents/sdk-python/compare/0.2.1...0.2.2
[0.2.1]: https://github.com/cloudevents/sdk-python/compare/0.2.0...0.2.1
[0.2.0]: https://github.com/cloudevents/sdk-python/compare/0.0.1...0.2.0
[0.0.1]: https://github.com/cloudevents/sdk-python/releases/tag/0.0.1

[#2]: https://github.com/cloudevents/sdk-python/pull/2
[#7]: https://github.com/cloudevents/sdk-python/pull/7
[#9]: https://github.com/cloudevents/sdk-python/pull/9
[#10]: https://github.com/cloudevents/sdk-python/pull/10
[#11]: https://github.com/cloudevents/sdk-python/pull/11
[#13]: https://github.com/cloudevents/sdk-python/pull/13
[#15]: https://github.com/cloudevents/sdk-python/pull/15
[#17]: https://github.com/cloudevents/sdk-python/pull/17
[#21]: https://github.com/cloudevents/sdk-python/pull/21
[#22]: https://github.com/cloudevents/sdk-python/pull/22
[#23]: https://github.com/cloudevents/sdk-python/pull/23
[#25]: https://github.com/cloudevents/sdk-python/pull/25
[#27]: https://github.com/cloudevents/sdk-python/pull/27
[#34]: https://github.com/cloudevents/sdk-python/pull/34
[#36]: https://github.com/cloudevents/sdk-python/pull/36
[#43]: https://github.com/cloudevents/sdk-python/pull/43
[#47]: https://github.com/cloudevents/sdk-python/pull/47
[#60]: https://github.com/cloudevents/sdk-python/pull/60
[#71]: https://github.com/cloudevents/sdk-python/pull/71
[#72]: https://github.com/cloudevents/sdk-python/pull/72
[#96]: https://github.com/cloudevents/sdk-python/pull/96
[#98]: https://github.com/cloudevents/sdk-python/pull/98
[#108]: https://github.com/cloudevents/sdk-python/pull/108
[#110]: https://github.com/cloudevents/sdk-python/pull/110
[#111]: https://github.com/cloudevents/sdk-python/pull/111
[#119]: https://github.com/cloudevents/sdk-python/pull/119
[#120]: https://github.com/cloudevents/sdk-python/pull/120
[#138]: https://github.com/cloudevents/sdk-python/pull/138
[#144]: https://github.com/cloudevents/sdk-python/pull/144
[#149]: https://github.com/cloudevents/sdk-python/pull/149
[#150]: https://github.com/cloudevents/sdk-python/pull/150
[#151]: https://github.com/cloudevents/sdk-python/pull/151
[#158]: https://github.com/cloudevents/sdk-python/pull/158
[#159]: https://github.com/cloudevents/sdk-python/pull/159
[#160]: https://github.com/cloudevents/sdk-python/pull/160
[#165]: https://github.com/cloudevents/sdk-python/pull/165
[#167]: https://github.com/cloudevents/sdk-python/pull/167
[#168]: https://github.com/cloudevents/sdk-python/pull/168
[#169]: https://github.com/cloudevents/sdk-python/pull/169
[#170]: https://github.com/cloudevents/sdk-python/pull/170
[#172]: https://github.com/cloudevents/sdk-python/pull/172
[#173]: https://github.com/cloudevents/sdk-python/pull/173
[#180]: https://github.com/cloudevents/sdk-python/pull/180
[#182]: https://github.com/cloudevents/sdk-python/pull/182
[#184]: https://github.com/cloudevents/sdk-python/pull/184
[#186]: https://github.com/cloudevents/sdk-python/pull/186
[#188]: https://github.com/cloudevents/sdk-python/pull/188
[#191]: https://github.com/cloudevents/sdk-python/pull/191
[#195]: https://github.com/cloudevents/sdk-python/pull/195
[#197]: https://github.com/cloudevents/sdk-python/pull/197
[#202]: https://github.com/cloudevents/sdk-python/pull/202
[#204]: https://github.com/cloudevents/sdk-python/pull/204
[#207]: https://github.com/cloudevents/sdk-python/pull/207
[#208]: https://github.com/cloudevents/sdk-python/pull/208
[#209]: https://github.com/cloudevents/sdk-python/pull/209
[#218]: https://github.com/cloudevents/sdk-python/pull/218
[#219]: https://github.com/cloudevents/sdk-python/pull/219
[#221]: https://github.com/cloudevents/sdk-python/pull/221
[#229]: https://github.com/cloudevents/sdk-python/pull/229
[#232]: https://github.com/cloudevents/sdk-python/pull/232
[#235]: https://github.com/cloudevents/sdk-python/pull/235
[#236]: https://github.com/cloudevents/sdk-python/pull/236
[#240]: https://github.com/cloudevents/sdk-python/pull/240
[#248]: https://github.com/cloudevents/sdk-python/pull/248
[#249]: https://github.com/cloudevents/sdk-python/pull/249
[#271]: https://github.com/cloudevents/sdk-python/pull/271
[#273]: https://github.com/cloudevents/sdk-python/pull/273
[#275]: https://github.com/cloudevents/sdk-python/pull/275
[#276]: https://github.com/cloudevents/sdk-python/pull/276
[#278]: https://github.com/cloudevents/sdk-python/pull/278
[#279]: https://github.com/cloudevents/sdk-python/pull/279
[#284]: https://github.com/cloudevents/sdk-python/pull/284
[#291]: https://github.com/cloudevents/sdk-python/issues/291
[#293]: https://github.com/cloudevents/sdk-python/pull/293
[#294]: https://github.com/cloudevents/sdk-python/pull/294
[#297]: https://github.com/cloudevents/sdk-python/pull/297
[#308]: https://github.com/cloudevents/sdk-python/pull/308
[#309]: https://github.com/cloudevents/sdk-python/pull/309
[#312]: https://github.com/cloudevents/sdk-python/pull/312
[#321]: https://github.com/cloudevents/sdk-python/pull/321
[#328]: https://github.com/cloudevents/sdk-python/pull/328
[#329]: https://github.com/cloudevents/sdk-python/pull/329
[#330]: https://github.com/cloudevents/sdk-python/pull/330
[#333]: https://github.com/cloudevents/sdk-python/pull/333
[#341]: https://github.com/cloudevents/sdk-python/pull/341
[#344]: https://github.com/cloudevents/sdk-python/pull/344
