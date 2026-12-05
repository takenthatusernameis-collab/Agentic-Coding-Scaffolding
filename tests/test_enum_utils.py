"""Tests for enum_utils module."""

from enum_utils import (
    Enum,
    Flag,
    IntEnum,
    IntFlag,
    StrEnum,
    as_dict,
    as_list,
    auto,
    get_member,
    get_member_by_value,
    get_member_name,
    get_member_value,
    has_name,
    has_value,
    is_enum,
    is_enum_member,
    member,
    names,
    nonmember,
    unique,
    values,
    verify,
)


class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3


class Status(IntEnum):
    OK = 200
    NOT_FOUND = 404


class Permissions(Flag):
    READ = 1
    WRITE = 2
    EXEC = 4


@unique
class Priority(Enum):
    LOW = 1
    HIGH = 2


def test_is_enum_class():
    assert is_enum(Color) is True
    assert is_enum(Enum) is True


def test_is_enum_member():
    assert is_enum_member(Color.RED) is True
    assert is_enum_member(Color) is False


def test_get_member():
    assert get_member(Color, "RED") is Color.RED


def test_get_member_name():
    assert get_member_name(Color.GREEN) == "GREEN"


def test_get_member_value():
    assert get_member_value(Color.BLUE) == 3


def test_names():
    assert names(Color) == ["RED", "GREEN", "BLUE"]


def test_values():
    assert values(Color) == [1, 2, 3]


def test_as_dict():
    assert as_dict(Color) == {"RED": 1, "GREEN": 2, "BLUE": 3}


def test_as_list():
    assert as_list(Color) == [("RED", 1), ("GREEN", 2), ("BLUE", 3)]


def test_has_name():
    assert has_name(Color, "RED") is True
    assert has_name(Color, "YELLOW") is False


def test_has_value():
    assert has_value(Color, 2) is True
    assert has_value(Color, 99) is False


def test_has_value_propagates_value_comparison_errors():
    class ExplodingEq:
        def __eq__(self, other):
            raise RuntimeError("boom")

        def __hash__(self):
            return 0

    try:
        has_value(Color, ExplodingEq())
        assert False, "comparison errors should propagate"
    except RuntimeError:
        pass


def test_has_value_propagates_errors_from_member_comparisons():
    class BadEq:
        def __eq__(self, other):
            if other is self:
                return True
            raise RuntimeError("boom")

        def __hash__(self):
            return 7

    class WithBad(Enum):
        BAD = BadEq()
        GOOD = 2

    # Matching a member whose value compares equal to the query still works.
    assert has_value(WithBad, WithBad.BAD.value) is True
    # A comparison error raised while checking a member must not be swallowed
    # and reported as absence.
    try:
        has_value(WithBad, 2)
        assert False, "comparison errors should not be swallowed"
    except RuntimeError:
        pass


def test_has_name_rejects_non_member_attributes():
    assert has_name(Color, "RED") is True
    assert has_name(Color, "GREEN") is True
    assert has_name(Color, "__members__") is False
    assert has_name(Color, "mro") is False
    assert has_name(Color, "name") is False


def test_get_member_rejects_non_member_attributes():
    assert get_member(Color, "RED") is Color.RED
    try:
        get_member(Color, "__members__")
        assert False, "get_member should reject non-member attributes"
    except AttributeError:
        pass


def test_int_enum():
    assert isinstance(Status.OK, int)
    assert Status.OK + 1 == 201


def test_flag():
    assert Permissions.READ | Permissions.WRITE


def test_auto():
    class AutoEnum(Enum):
        FIRST = auto()
        SECOND = auto()

    assert AutoEnum.FIRST.value != AutoEnum.SECOND.value


def test_get_member_by_value():
    assert get_member_by_value(Color, 2) is Color.GREEN


def test_get_member_by_value_missing_raises():
    try:
        get_member_by_value(Color, 99)
        assert False
    except ValueError:
        pass


def test_get_member_by_value_type_error():
    try:
        get_member_by_value("not_enum", 1)
        assert False
    except TypeError:
        pass
    try:
        get_member("not_enum", "X")
        assert False
    except TypeError:
        pass


def test_get_member_name_type_error():
    try:
        get_member_name(Color)
        assert False
    except TypeError:
        pass


def test_names_type_error():
    try:
        names(Color.RED)
        assert False
    except TypeError:
        pass


def test_int_flag_export():
    assert issubclass(IntFlag, int)
    assert issubclass(IntFlag, Flag)

    class Access(IntFlag):
        READ = 1
        WRITE = 2

    assert Access.READ | Access.WRITE == 3


def test_str_enum_export():
    import enum as _enum

    assert issubclass(StrEnum, Enum)
    if hasattr(_enum, "StrEnum"):
        assert issubclass(StrEnum, str)

    class Level(StrEnum):
        LOW = "low"
        HIGH = "high"

    if hasattr(_enum, "StrEnum"):
        assert Level.LOW == "low"
    assert Level.LOW.value == "low"


def test_member_found():
    assert member(Color, "RED") is Color.RED
    assert member(Status, "OK") is Status.OK


def test_member_missing_returns_default():
    assert member(Color, "YELLOW") is None
    assert member(Color, "YELLOW", default=-1) == -1


def test_member_missing_returns_none_by_default():
    assert member(Color, "NOPE") is None


def test_member_type_error():
    try:
        member("not_enum", "RED")
        assert False
    except TypeError:
        pass
    try:
        member(Color, 1)
        assert False
    except TypeError:
        pass


def test_nonmember_true():
    assert nonmember(Color, "YELLOW") is True
    assert nonmember(Color, "NOPE") is True


def test_nonmember_false():
    assert nonmember(Color, "RED") is False
    assert nonmember(Status, "OK") is False


def test_nonmember_type_error():
    try:
        nonmember("not_enum", "RED")
        assert False
    except TypeError:
        pass
    try:
        nonmember(Color, 1)
        assert False
    except TypeError:
        pass


def test_verify_same_enum():
    assert verify(Color.RED, Color) is Color.RED
    assert verify(Status.OK, Status) is Status.OK


def test_verify_different_enum_raises():
    try:
        verify(Color.RED, Status)
        assert False
    except ValueError:
        pass


def test_verify_type_error():
    try:
        verify("not_member", Color)
        assert False
    except TypeError:
        pass
    try:
        verify(Color.RED, "not_enum")
        assert False
    except TypeError:
        pass
