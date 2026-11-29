"""The declared tables' base and a pinned file, which the film's declaration, the concept
contract and the languages' declarations read (design decision 4 of cut-a-films-font-subsets)."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class Declared(BaseModel):
    """A declared table: every field is stated and known, and none changes after loading."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class Pin(Declared):
    """A file pinned by its `https` address, its size in bytes and its SHA-256, which the supply
    places in the tool cache and checks (`filmkit.supply`)."""

    url: Annotated[str, StringConstraints(pattern=r"^https://\S+$")]
    bytes: Annotated[int, Field(gt=0)]
    sha256: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
