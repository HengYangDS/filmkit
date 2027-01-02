"""Each edition declares its picture words and caption size in `content/<code>/picture.json`, and
its language declares the drawing library's picture values under `[picture]`: the sample declares
them for both its editions, and a third language added to a copy of the sample draws its own with
no engine code change."""

import json
import re
import shutil
from pathlib import Path

import derived_languages
import pytest

import filmkit.film as film
import filmkit.languages as languages
import filmkit.picture.rendering as picture_rendering
import filmkit.production as production
import filmkit.repository as repository
from filmkit.picture.errors import PictureError
from filmkit.production import Edition

SAMPLE = Path(__file__).resolve().parents[2] / "examples/sample-film"
WORDS = re.compile(r'word\("([^"]+)"\)')


def picture(code: str) -> dict:
    return json.loads((SAMPLE / f"content/{code}/picture.json").read_text(encoding="utf-8"))


def test_both_sample_editions_declare_the_same_picture_word_ids_each_with_its_text():
    zh, en = picture("zh"), picture("en")
    assert set(zh["words"]) == set(en["words"])
    assert zh["words"] != en["words"]
    held = [*zh["words"].values(), *en["words"].values()]
    assert all(isinstance(text, str) and text for text in held)
    assert all(held["caption_size"] > 0 for held in (zh, en))


def test_the_sample_picture_code_names_only_ids_both_editions_declare():
    code = "\n".join(
        path.read_text(encoding="utf-8") for path in sorted((SAMPLE / "picture/film").glob("*.js"))
    )
    named = set(WORDS.findall(code))
    assert named
    assert named <= set(picture("zh")["words"]) == set(picture("en")["words"])


def declare_xa(root: Path, monkeypatch) -> languages.Language:
    """Add the test language `xa` to the copy of the sample at `root`: its declaration in the
    engine's language registry, its `[editions.xa]` table and its folder `content/xa/` copied from
    Chinese with its own picture words, and no engine code changed."""
    source, replaced = derived_languages.DERIVED["xa"]
    data = {**derived_languages.declaration(source), **replaced}
    data["picture"] = {"illustrative": "展示", "chapter_size": 58}
    xa = languages.parse("xa", data)
    monkeypatch.setitem(languages.LANGUAGES, "xa", xa)
    shutil.copytree(root / "content/zh", root / "content/xa")
    shutil.copytree(root / "assets/audio/zh", root / "assets/audio/xa")
    words = json.loads((root / "content/xa/picture.json").read_text(encoding="utf-8"))
    words = {"words": {word_id: f"Xa {word_id}" for word_id in words["words"]}, "caption_size": 40}
    (root / "content/xa/picture.json").write_text(json.dumps(words, ensure_ascii=False))
    page = root / "content/index.html"
    text = page.read_text(encoding="utf-8")
    en_link = next(line for line in text.splitlines() if 'href="en/index.html"' in line)
    xa_link = en_link.replace('href="en/index.html" lang="en"', 'href="xa/index.html" lang="xa"')
    page.write_text(text.replace(f"{en_link}\n", f"{en_link}\n{xa_link}\n"), encoding="utf-8")
    declaration = root / film.DECLARATION
    declaration.write_text(
        declaration.read_text(encoding="utf-8")
        + '\n[editions.xa]\nsummary = "一部用测试语言 Xa 讲述的短片。"\nclarity_minimum_db = 18.0\n'
    )
    return xa


def test_a_third_language_draws_its_own_picture_words_with_no_engine_code_change(
    declared, monkeypatch
):
    xa = declare_xa(declared, monkeypatch)
    loaded = film.load(declared)
    assert tuple(loaded.editions) == ("zh", "en", "xa")
    monkeypatch.setattr(repository, "ROOT", declared)
    monkeypatch.setattr(production, "CODES", (*production.CODES, "xa"))
    values = picture_rendering.picture_values(Edition("xa"))
    film_picture = film.FILM.picture
    assert values == {
        "words": json.loads((declared / "content/xa/picture.json").read_text())["words"],
        "caption_size": 40,
        "illustrative": xa.picture.illustrative,
        "chapter_size": 58,
        "chapter_hold": film_picture.chapter_hold,
        "palette": dict(film_picture.palette),
        "faces": film_picture.faces.model_dump(),
        "camera": film_picture.camera.model_dump(mode="json"),
        "head_ink": film_picture.head_ink,
        "label": film_picture.label,
        "type": film_picture.type,
    }
    zh = picture_rendering.picture_values(Edition("zh"))
    assert (zh["words"], zh["caption_size"], zh["illustrative"]) == (
        picture("zh")["words"],
        36,
        "示意",
    )


@pytest.mark.parametrize(
    ("changes", "named"),
    [
        ({"caption_size": 0}, "positive whole caption_size"),
        ({"words": {"title": 1}}, "words object of word ids to texts"),
        ({"words": None}, "no picture values"),
    ],
)
def test_a_picture_file_that_is_not_picture_values_is_refused(
    declared, monkeypatch, changes, named
):
    monkeypatch.setattr(repository, "ROOT", declared)
    path = declared / "content/zh/picture.json"
    held = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**held, **changes}), encoding="utf-8")
    with pytest.raises(PictureError, match=f"content/zh/picture.json.*{named}"):
        picture_rendering.picture_values(Edition("zh"))
