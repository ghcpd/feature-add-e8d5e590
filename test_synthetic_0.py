"""Tests for Method field serialization contract.

Method fields should correctly call their serialize method without passing
unexpected keyword arguments that would break backward compatibility.
"""

from marshmallow import Schema, fields


class SimpleObj:
    def __init__(self, name, age):
        self.name = name
        self.age = age


class SchemaWithMethodField(Schema):
    name = fields.Str()
    computed = fields.Method("get_computed")

    def get_computed(self, obj):
        return obj.name.upper()


class SchemaWithMultipleMethodFields(Schema):
    label = fields.Method("make_label")
    description = fields.Method("make_description")

    def make_label(self, obj):
        return f"Label: {obj.name}"

    def make_description(self, obj):
        return f"{obj.name} is {obj.age} years old"


class SchemaWithMethodAndRegularFields(Schema):
    name = fields.Str()
    age = fields.Integer()
    is_adult = fields.Method("check_adult")

    def check_adult(self, obj):
        return obj.age >= 18


def test_method_field_serialize_basic():
    """A Method field should serialize by calling the named schema method
    with just the object being serialized."""
    schema = SchemaWithMethodField()
    obj = SimpleObj("alice", 30)
    result = schema.dump(obj)
    assert result["computed"] == "ALICE"


def test_method_field_serialize_multiple_fields():
    """Multiple Method fields on one schema should each call their
    respective methods without error."""
    schema = SchemaWithMultipleMethodFields()
    obj = SimpleObj("bob", 25)
    result = schema.dump(obj)
    assert result["label"] == "Label: bob"
    assert result["description"] == "bob is 25 years old"


def test_method_field_alongside_regular_fields():
    """A Method field should work correctly alongside regular fields
    and not interfere with their serialization."""
    schema = SchemaWithMethodAndRegularFields()
    obj = SimpleObj("carol", 17)
    result = schema.dump(obj)
    assert result["name"] == "carol"
    assert result["age"] == 17
    assert result["is_adult"] is False


def test_method_field_serialize_dict_input():
    """Method fields should work when the input object is a dict."""
    class DictSchema(Schema):
        value = fields.Method("get_value")

        def get_value(self, obj):
            return obj.get("x", 0) + obj.get("y", 0)

    schema = DictSchema()
    result = schema.dump({"x": 3, "y": 7})
    assert result["value"] == 10


def test_method_field_serialize_returns_none():
    """A Method serialize function that returns None should work fine."""
    class NoneSchema(Schema):
        maybe = fields.Method("get_maybe")

        def get_maybe(self, obj):
            return None

    result = NoneSchema().dump({"anything": True})
    assert result["maybe"] is None


def test_method_field_with_many():
    """Method fields should work correctly when many=True."""
    schema = SchemaWithMethodField(many=True)
    objs = [SimpleObj("x", 1), SimpleObj("y", 2)]
    result = schema.dump(objs)
    assert len(result) == 2
    assert result[0]["computed"] == "X"
    assert result[1]["computed"] == "Y"
