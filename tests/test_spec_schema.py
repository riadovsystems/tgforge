import datetime
import json

import msgspec
import pytest
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, decode, encode

INTEGER = Primitive(name="Integer")
STRING = Primitive(name="String")


def _sample() -> Spec:
    return Spec(
        version="9.2",
        release_date=datetime.date(2025, 8, 15),
        types=(
            TypeDef(
                name="Message",
                description="This object represents a message.",
                fields=(
                    Field(name="message_id", type=INTEGER, required=True, description="Unique message identifier."),
                    Field(
                        name="photo",
                        type=ArrayOf(item=TypeName(name="PhotoSize")),
                        required=False,
                        description="Message is a photo, available sizes of the photo.",
                    ),
                ),
            ),
            TypeDef(name="ForumTopicClosed", description="A service message about a forum topic closed."),
            TypeDef(
                name="ChatMember",
                description="This object contains information about one member of a chat.",
                members=("ChatMemberOwner", "ChatMemberMember"),
            ),
        ),
        methods=(
            Method(name="getMe", description="Returns basic information about the bot.", returns=TypeName(name="User")),
            Method(
                name="sendMessage",
                description="Use this method to send text messages.",
                parameters=(
                    Field(name="chat_id", type=OneOf(options=(INTEGER, STRING)), required=True, description="Target."),
                    Field(name="text", type=STRING, required=True, description="Text of the message."),
                ),
                returns=TypeName(name="Message"),
            ),
            Method(
                name="getUpdates",
                description="Receive incoming updates.",
                returns=ArrayOf(item=TypeName(name="Update")),
            ),
            Method(
                name="setWebhook",
                description="Specify a URL.",
                parameters=(
                    Field(
                        name="certificate",
                        type=TypeName(name="InputFile"),
                        required=False,
                        description="Public key certificate.",
                    ),
                ),
                returns=Primitive(name="True"),
            ),
        ),
    )


def test_round_trip() -> None:
    spec = _sample()
    assert decode(encode(spec)) == spec


def test_round_trip_is_byte_stable() -> None:
    data = encode(_sample())
    assert encode(decode(data)) == data
    assert data.endswith(b"}\n")
    assert not data.endswith(b"\n\n")


@pytest.mark.parametrize(
    "ref",
    [
        INTEGER,
        Primitive(name="True"),
        TypeName(name="InputFile"),
        ArrayOf(item=ArrayOf(item=TypeName(name="PhotoSize"))),
        OneOf(options=(TypeName(name="InputFile"), STRING)),
        ArrayOf(item=OneOf(options=(TypeName(name="InputMediaPhoto"), TypeName(name="InputMediaVideo")))),
    ],
)
def test_type_ref_round_trip(ref: object) -> None:
    spec = Spec(
        version="1.0",
        release_date=datetime.date(2020, 1, 1),
        methods=(Method(name="m", description="", returns=ref),),  # type: ignore[arg-type]
    )
    assert decode(encode(spec)).methods[0].returns == ref


def test_json_shape() -> None:
    raw = json.loads(encode(_sample()))
    assert raw["version"] == "9.2"
    assert raw["release_date"] == "2025-08-15"
    assert raw["methods"][1]["parameters"][0]["type"] == {
        "kind": "one_of",
        "options": [{"kind": "primitive", "name": "Integer"}, {"kind": "primitive", "name": "String"}],
    }
    assert raw["types"][0]["fields"][1]["type"] == {"kind": "array", "item": {"kind": "type", "name": "PhotoSize"}}
    assert raw["types"][2]["members"] == ["ChatMemberOwner", "ChatMemberMember"]


def test_rejects_unknown_fields() -> None:
    raw = json.loads(encode(_sample()))
    raw["types"][0]["extra"] = 1
    with pytest.raises(msgspec.ValidationError):
        decode(json.dumps(raw))


def test_rejects_unknown_primitive() -> None:
    raw = json.loads(encode(_sample()))
    raw["methods"][0]["returns"] = {"kind": "primitive", "name": "Double"}
    with pytest.raises(msgspec.ValidationError):
        decode(json.dumps(raw))


def test_structs_are_frozen() -> None:
    with pytest.raises(AttributeError):
        _sample().version = "0"  # type: ignore[misc]


def test_values_and_discriminator_default_when_absent() -> None:
    raw = json.loads(encode(_sample()))
    for type_def in raw["types"]:
        del type_def["discriminator"]
        for field in type_def["fields"]:
            del field["values"]
    spec = decode(json.dumps(raw))
    assert all(t.discriminator is None for t in spec.types)
    assert all(f.values == () for t in spec.types for f in t.fields)


def test_values_and_discriminator_round_trip() -> None:
    tagged = TypeDef(
        name="ChatMember",
        description="",
        members=("ChatMemberOwner",),
        discriminator="status",
    )
    owner = TypeDef(
        name="ChatMemberOwner",
        description="",
        fields=(Field(name="status", type=STRING, required=True, description="", values=("creator",)),),
    )
    spec = Spec(version="1.0", release_date=datetime.date(2020, 1, 1), types=(tagged, owner))
    assert decode(encode(spec)) == spec
    raw = json.loads(encode(spec))
    assert raw["types"][0]["discriminator"] == "status"
    assert raw["types"][1]["fields"][0]["values"] == ["creator"]
