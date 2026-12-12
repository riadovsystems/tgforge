# Types: Telegram Passport

The types that a method of the section "Telegram Passport" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `PassportElementError`

Type (tgforge.types). This object represents an error in the Telegram Passport element which was submitted that should be resolved by the user.

```python
PassportElementError = (
    PassportElementErrorDataField
    | PassportElementErrorFrontSide
    | PassportElementErrorReverseSide
    | PassportElementErrorSelfie
    | PassportElementErrorFile
    | PassportElementErrorFiles
    | PassportElementErrorTranslationFile
    | PassportElementErrorTranslationFiles
    | PassportElementErrorUnspecified
)
```

## `PassportElementErrorDataField`

Type (tgforge.types). Represents an issue in one of the data fields that was provided by the user.

```python
class PassportElementErrorDataField
PassportElementErrorDataField(
    *,
    type: Literal['personal_details', 'passport', 'driver_license', 'identity_card', 'internal_passport', 'address'] | str,
    field_name: str,
    data_hash: str,
    message: str,
)
```

## `PassportElementErrorFrontSide`

Type (tgforge.types). Represents an issue with the front side of a document.

```python
class PassportElementErrorFrontSide
PassportElementErrorFrontSide(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport'] | str,
    file_hash: str,
    message: str,
)
```

## `PassportElementErrorReverseSide`

Type (tgforge.types). Represents an issue with the reverse side of a document.

```python
class PassportElementErrorReverseSide
PassportElementErrorReverseSide(*, type: Literal['driver_license', 'identity_card'] | str, file_hash: str, message: str)
```

## `PassportElementErrorSelfie`

Type (tgforge.types). Represents an issue with the selfie with a document.

```python
class PassportElementErrorSelfie
PassportElementErrorSelfie(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport'] | str,
    file_hash: str,
    message: str,
)
```

## `PassportElementErrorFile`

Type (tgforge.types). Represents an issue with a document scan.

```python
class PassportElementErrorFile
PassportElementErrorFile(
    *,
    type: Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hash: str,
    message: str,
)
```

## `PassportElementErrorFiles`

Type (tgforge.types). Represents an issue with a list of scans.

```python
class PassportElementErrorFiles
PassportElementErrorFiles(
    *,
    type: Literal['utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hashes: list[str],
    message: str,
)
```

## `PassportElementErrorTranslationFile`

Type (tgforge.types). Represents an issue with one of the files that constitute the translation of a document.

```python
class PassportElementErrorTranslationFile
PassportElementErrorTranslationFile(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hash: str,
    message: str,
)
```

## `PassportElementErrorTranslationFiles`

Type (tgforge.types). Represents an issue with the translated version of a document.

```python
class PassportElementErrorTranslationFiles
PassportElementErrorTranslationFiles(
    *,
    type: Literal['passport', 'driver_license', 'identity_card', 'internal_passport', 'utility_bill', 'bank_statement', 'rental_agreement', 'passport_registration', 'temporary_registration'] | str,
    file_hashes: list[str],
    message: str,
)
```

## `PassportElementErrorUnspecified`

Type (tgforge.types). Represents an issue in an unspecified place.

```python
class PassportElementErrorUnspecified
PassportElementErrorUnspecified(*, type: str, element_hash: str, message: str)
```
