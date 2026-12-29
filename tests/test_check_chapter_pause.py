"""`filmkit check` refuses a film whose designed chapter pause cannot afford its card.

The pause the check names comes from the film's declared chapter_hold and the card's beat."""

import json

import filmkit.check as check
import filmkit.repository as repository
from filmkit.production import Edition


def edit_chapter_pause(copied, code, pause):
    path = copied / Edition(code).script
    script = json.loads(path.read_text(encoding="utf-8"))
    script["voice_performance"]["designed_pauses"]["chapter"] = pause
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_a_chapter_pause_under_the_least_pause_is_refused_naming_hold_and_least(copied):
    edit_chapter_pause(copied, "en", 1.8)
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["chapter-pause"] == [
        "en: the designed chapter pause is 1.8 s, shorter than the 1.95 s a chapter_hold of 0.6 s"
        " needs"
    ]


def test_an_edition_of_one_chapter_has_no_chapter_pause_to_hold():
    one = {"chapters": {"only": {}}, "voice_performance": {"designed_pauses": {"chapter": 0.5}}}
    many = {
        "chapters": {"a": {}, "b": {}},
        "voice_performance": {"designed_pauses": {"chapter": 0.5}},
    }
    assert check.chapter_pauses({"en": one}) == []
    assert check.chapter_pauses({"en": many}) == [
        "en: the designed chapter pause is 0.5 s, shorter than the 1.95 s a chapter_hold of 0.6 s"
        " needs"
    ]
