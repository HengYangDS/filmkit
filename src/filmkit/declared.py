"""The declared tables' base and a pinned file, which the film's declaration, the concept
contract and the languages' declarations read (design decision 4 of cut-a-films-font-subsets),
the name of a thought that the film's tables name, and the words in which a declared file of
another form is refused."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

# A text of one or more characters, as a declared form states a name, a term or a spoken form.
Words = Annotated[str, StringConstraints(min_length=1)]
# A thought by its segment and its number from 1, as "05.4".
ThoughtName = Annotated[str, StringConstraints(pattern=r"^[^.\s]+\.[1-9][0-9]*$")]


class Declared(BaseModel):
    """A declared table: every field is stated and known, and none changes after loading."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# What a refusal says of a value that is no object, in the words of the JSON a film writes, where
# Pydantic's would name the engine's class.
NO_OBJECT = dict.fromkeys(("model_type", "dict_type"), "Input should be an object")


def named_fields(error: ValidationError) -> str:
    """Each field of a validation error as a refusal names it: the keys and indices that lead to
    it, joined by dots, or `the file` for the whole value, and its error, a value that is no object
    said to be none (`NO_OBJECT`); all of them in one line (design decision 2 of
    name-each-pronunciation-fault-once)."""
    return "; ".join(
        f"{'.'.join(str(step) for step in item['loc']) or 'the file'}: "
        f"{NO_OBJECT.get(item['type'], item['msg'])}"
        for item in error.errors()
    )


class Pin(Declared):
    """A file pinned by its `https` address, its size in bytes and its SHA-256, which the supply
    places in the tool cache and checks (`filmkit.supply`)."""

    url: Annotated[str, StringConstraints(pattern=r"^https://\S+$")]
    bytes: Annotated[int, Field(gt=0)]
    sha256: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
