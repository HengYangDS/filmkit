"""The declared tables' base and a pinned file, which the film's declaration, the concept
contract and the languages' declarations read (design decision 4 of cut-a-films-font-subsets),
and the words in which a declared file of another form is refused."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError


class Declared(BaseModel):
    """A declared table: every field is stated and known, and none changes after loading."""

    model_config = ConfigDict(extra="forbid", frozen=True)


def named_fields(error: ValidationError) -> str:
    """Each field of a validation error as a refusal names it: the keys and indices that lead to
    it, joined by dots, or `the file` for the whole value, and its error; all of them in one line
    (design decision 2 of name-each-pronunciation-fault-once)."""
    return "; ".join(
        f"{'.'.join(str(step) for step in item['loc']) or 'the file'}: {item['msg']}"
        for item in error.errors()
    )


class Pin(Declared):
    """A file pinned by its `https` address, its size in bytes and its SHA-256, which the supply
    places in the tool cache and checks (`filmkit.supply`)."""

    url: Annotated[str, StringConstraints(pattern=r"^https://\S+$")]
    bytes: Annotated[int, Field(gt=0)]
    sha256: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
