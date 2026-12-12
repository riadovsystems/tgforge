# Types: Updating messages

The types that a method of the section "Updating messages" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `Poll`

Type (tgforge.types). This object contains information about a poll.

```python
class Poll
Poll(
    *,
    id: str,
    question: str,
    question_entities: list[MessageEntity] | None = None,
    options: list[PollOption],
    total_voter_count: int,
    is_closed: bool,
    is_anonymous: bool,
    type: Literal['regular', 'quiz'] | str,
    allows_multiple_answers: bool,
    allows_revoting: bool,
    members_only: bool,
    country_codes: list[str] | None = None,
    correct_option_ids: list[int] | None = None,
    explanation: str | None = None,
    explanation_entities: list[MessageEntity] | None = None,
    explanation_media: PollMedia | None = None,
    open_period: int | None = None,
    close_date: int | None = None,
    description: str | None = None,
    description_entities: list[MessageEntity] | None = None,
    media: PollMedia | None = None,
)
```

## `InputMedia`

Type (tgforge.types). This object represents the content of a media message to be sent.

```python
InputMedia = (
    InputMediaAnimation
    | InputMediaAudio
    | InputMediaDocument
    | InputMediaLivePhoto
    | InputMediaPhoto
    | InputMediaVideo
)
```

## `InputRichMessage`

Type (tgforge.types). Describes a rich message to be sent.

```python
class InputRichMessage
InputRichMessage(
    *,
    blocks: list[InputRichBlockParagraph | InputRichBlockSectionHeading | InputRichBlockPreformatted | InputRichBlockFooter | InputRichBlockDivider | InputRichBlockMathematicalExpression | InputRichBlockAnchor | InputRichBlockList | InputRichBlockBlockQuotation | InputRichBlockExpandableBlockQuotation | InputRichBlockPullQuotation | InputRichBlockCollage | InputRichBlockSlideshow | InputRichBlockTable | InputRichBlockDetails | InputRichBlockMap | InputRichBlockButtons | InputRichBlockAnimation | InputRichBlockAudio | InputRichBlockDocument | InputRichBlockPhoto | InputRichBlockVideo | InputRichBlockVoiceNote | InputRichBlockThinking] | None = None,
    html: str | None = None,
    markdown: str | None = None,
    media: list[InputRichMessageMedia] | None = None,
    is_rtl: bool | None = None,
    skip_entity_detection: bool | None = None,
)
```
