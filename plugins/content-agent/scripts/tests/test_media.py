"""The CTA box marker and the videos of a draft, and the section word cap that leaves them out."""
from contentlib import mdparse, media, sectioncheck
from contentlib import writing_standards as ws
from contentlib.formats import CheckSpec

LABEL = "**Learning Made Fun at the Academy!**"
DESCRIPTION = ("Watch how a short, playful class keeps young children curious, so a toddler who meets the Quran "
               "this way looks forward to the next lesson.")
VIDEO = "https://www.youtube.com/watch?v=yl8Fuv4Va2o"
SALES = " ".join(["word"] * 110)


def test_video_ids_from_every_url_form_in_reading_order():
    text = ("https://www.youtube.com/watch?v=yl8Fuv4Va2o\n\nhttps://youtu.be/ntcmLML1e8k\n\n"
            "https://youtube.com/watch?feature=share&v=voqr_CtOV8o\n\nhttps://www.youtube.com/shorts/UCBxQDJXFrk\n\n"
            "https://vimeo.com/12345\n\nhttps://youtu.be/ntcmLML1e8k")
    assert media.video_ids(text) == ["yl8Fuv4Va2o", "ntcmLML1e8k", "voqr_CtOV8o", "UCBxQDJXFrk", "vimeo:12345",
                                     "ntcmLML1e8k"]


def test_a_page_without_videos_has_no_ids():
    assert media.video_ids("See [our page](https://example.com/watch?v=abc).") == []


def test_box_lines_are_only_the_marker_alone():
    assert media.is_box(ws.CTA_BOX)
    assert media.is_box("  [CTA box]  ")
    assert not media.is_box("Book now [CTA box]")


def test_media_words_count_the_box_and_the_video_with_its_label_and_description():
    text = f"Sales text here.\n\n{ws.CTA_BOX}\n\n{LABEL}\n\n{DESCRIPTION}\n\n{VIDEO}\n"
    expected = mdparse.count_words(f"{ws.CTA_BOX}\n\n{LABEL}\n\n{DESCRIPTION}\n\n{VIDEO}")
    assert media.media_words(text) == expected
    assert mdparse.count_words(text) - media.media_words(text) == 3


def test_media_words_take_a_video_written_as_one_paragraph():
    text = f"Sales text here.\n\n{LABEL}\n{DESCRIPTION}\n{VIDEO}\n"
    assert mdparse.count_words(text) - media.media_words(text) == 3


def test_a_long_paragraph_before_a_video_is_content_not_its_description():
    long_paragraph = " ".join(["content"] * 70)
    text = f"{long_paragraph}\n\n{VIDEO}\n"
    assert mdparse.count_words(text) - media.media_words(text) == 70


def test_no_more_than_two_blocks_before_the_link_belong_to_the_video():
    text = f"First paragraph of the section.\n\n{LABEL}\n\n{DESCRIPTION}\n\n{VIDEO}\n"
    assert mdparse.count_words(text) - media.media_words(text) == 5


def test_a_heading_before_a_video_is_never_its_description():
    text = f"## Watch This\n\n{VIDEO}\n"
    assert mdparse.count_words(text) - media.media_words(text) == 2


def max_words(text: str, limit: int) -> str | None:
    draft = mdparse.parse_draft("---\ntitle: t\n---\n# t\n\n" + text)
    return sectioncheck.evaluate(CheckSpec("max_words", {"value": limit}), text, draft)


def test_the_word_cap_leaves_out_the_box_and_the_video():
    section = f"## Start Today\n{SALES}\n\n{ws.CTA_BOX}\n\n{LABEL}\n\n{DESCRIPTION}\n\n{VIDEO}\n"
    assert max_words(section, 120) is None


def test_the_word_cap_still_counts_the_sales_text():
    section = f"## Start Today\n{SALES} {' '.join(['more'] * 20)}\n\n{ws.CTA_BOX}\n\n{VIDEO}\n"
    assert "max_words: 132" in max_words(section, 120)


# ------------------------------------------------------------------ fixes from the branch review

def test_a_prose_paragraph_with_a_linked_video_is_still_counted():
    prose = " ".join(["word"] * 45) + " [here](https://www.youtube.com/watch?v=yl8Fuv4Va2o)."
    assert media.media_words(prose) == 0


def test_plain_sentences_before_a_bare_video_link_are_content_without_a_bold_label():
    text = f"Book a class today and see the difference.\n\nYour child will love it.\n\n{VIDEO}\n"
    assert mdparse.count_words(text) - media.media_words(text) == 13


def test_a_one_paragraph_video_needs_its_label_first():
    assert media.media_words(f"{DESCRIPTION}\n{VIDEO}\n") == 0
    labelled = f"{LABEL}\n{DESCRIPTION}\n{VIDEO}\n"
    assert media.media_words(labelled) == mdparse.count_words(labelled)


def test_box_lines_with_windows_line_endings_are_found_and_replaced():
    text = "Intro.\r\n\r\n[CTA box]\r\n\r\nMore.\r\n\r\n[CTA box]\r\n"
    assert media.count_boxes(text) == 2
    assert media.replace_boxes(text, "<div>Box</div>").count("<div>Box</div>") == 2


def test_every_vimeo_link_is_a_video():
    assert media.has_video("https://vimeo.com/channels/staffpicks/123")
    assert media.has_video("https://player.vimeo.com/video/123")
