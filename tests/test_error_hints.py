"""Errors that say what to do (DEC-127): the named errors of the answers bots meet most, and the messages of the
hand-written ``TypeError`` / ``ValueError`` / ``AttributeError`` that name the argument and the fix."""

from __future__ import annotations

import asyncio
import json
import re
import traceback
from collections.abc import Callable
from typing import Any

import httpx
import msgspec
import pytest
from codegen.docs import _plain  # pyright: ignore[reportPrivateUsage]
from codegen.errors_catalogue import match_named, read_catalogue
from codegen.overrides import load as load_overrides
from conftest import ROOT, TOKEN

import tgforge.errors as e
from tgforge import AsyncBot, Bot, InputFile
from tgforge.filters import Owner, build_checks
from tgforge.testing import AsyncMockBot, MockBot
from tgforge.types import (
    EphemeralMessageParameters,
    InlineQueryResultArticle,
    InlineQueryResultsButton,
    InputInvoiceMessageContent,
    InputProfilePhotoStatic,
    InputRichMessage,
    InputTextMessageContent,
    ReactionTypeEmoji,
    ReplyParameters,
)
from tgforge.utils.keyboards import button

# (error_code, a description as the Bot API server sends it, the class it raises)
NEW_ERRORS = [
    (400, "Bad Request: PEER_ID_INVALID", "PeerIdInvalid"),
    (400, "Bad Request: message thread not found", "MessageThreadNotFound"),
    (400, "Bad Request: not enough rights to send text messages to the chat", "NotEnoughRightsToSend"),
    (400, "Bad Request: not enough rights to send photos to the chat", "NotEnoughRightsToSend"),
    (400, "Bad Request: have no write access to the chat", "NoWriteAccess"),
    (400, "Bad Request: CHAT_ADMIN_REQUIRED", "ChatAdminRequired"),
    (400, "Bad Request: user is an administrator of the chat", "UserIsAdministrator"),
    (400, "Bad Request: method is available only in supergroups", "MethodForSupergroupsOnly"),
    (400, "Bad Request: BUTTON_URL_INVALID", "ButtonUrlInvalid"),
    (400, "Bad Request: inline keyboard button URL 'example' is invalid: Wrong HTTP URL", "ButtonUrlInvalid"),
    (400, "Bad Request: MESSAGE_ID_INVALID", "MessageIdInvalid"),
    (400, "Bad Request: messages can't be forwarded", "MessageCantBeForwarded"),
    (400, "Bad Request: message has protected content and can't be forwarded", "MessageCantBeForwarded"),
    (400, "Bad Request: there is no text in the message to edit", "NoTextToEdit"),
    (400, "Bad Request: message caption is too long", "CaptionIsTooLong"),
    (400, "Bad Request: file is too big", "FileIsTooBig"),
    (400, "Bad Request: failed to get HTTP URL content", "FailedToGetUrlContent"),
    (403, "Forbidden: the bot can't send messages to the bot", "CantSendToBots"),
]

# The exact texts of the server sources (DEC-127): tdlib/telegram-bot-api Client.cpp and tdlib/td.
SOURCE_TEXTS = [
    (400, "Not enough rights to send text messages to the chat", "NotEnoughRightsToSend"),  # MessageContent.cpp:6918
    (400, "user is an administrator of the chat", "UserIsAdministrator"),  # Client.cpp:132
    (400, "Messages can't be forwarded", "MessageCantBeForwarded"),  # Client.cpp:7409
    (400, "Message has protected content and can't be forwarded", "MessageCantBeForwarded"),  # MessagesManager:24558
    (400, "There is no text in the message to edit", "NoTextToEdit"),  # MessagesManager.cpp:23444
    (400, "Bad Request: file is too big", "FileIsTooBig"),  # Client.cpp:9922, 17821
    (400, "Failed to get HTTP URL content", "FailedToGetUrlContent"),  # Client.cpp:117
    (400, "Bad Request: message thread not found", "MessageThreadNotFound"),  # Client.cpp:9493
    (400, "Bad Request: method is available only in supergroups", "MethodForSupergroupsOnly"),  # Client.cpp:16919
    (400, "Message caption is too long", "CaptionIsTooLong"),  # MessageQueryManager.cpp:4942
    (400, "Have no write access to the chat", "NoWriteAccess"),  # DialogManager.cpp:1424, 1567
    (400, "Inline keyboard button URL must be encoded in UTF-8", "ButtonUrlInvalid"),  # InlineKeyboardButton.cpp:259
    (403, "The bot can't send messages to the bot", "CantSendToBots"),  # MessageQueryManager.cpp:4950
    (400, "Message is too long", "MessageIsTooLong"),  # MessageQueryManager.cpp:4940: not the caption error
]


@pytest.mark.parametrize(("code", "description", "expected"), SOURCE_TEXTS, ids=lambda value: str(value)[:40])
def test_server_source_text_picks_its_class(code: int, description: str, expected: str) -> None:
    assert e.error_class(code, description).__name__ == expected


@pytest.mark.parametrize(("code", "description", "expected"), NEW_ERRORS, ids=lambda value: str(value)[:40])
def test_new_named_error_is_picked_from_its_description(code: int, description: str, expected: str) -> None:
    error = e.error_for(code, description)
    cls = getattr(e, expected)
    assert type(error) is cls
    assert isinstance(error, e.ERROR_CLASSES[code])
    assert str(error) == f"{description} (error_code {code}). {cls.hint}"
    assert str(error).endswith(cls.hint)


def test_the_general_rights_error_still_catches_other_rights() -> None:
    assert type(e.error_for(400, "Bad Request: not enough rights to restrict/unrestrict chat member")) is (
        e.NotEnoughRights
    )


# The 46 classes named by hand before the error catalogue (DEC-020, DEC-127): names and bases are public API (DEC-185).
HAND_NAMED = {
    "TelegramError": "Exception",
    "BadRequest": "TelegramError",
    "Unauthorized": "TelegramError",
    "Forbidden": "TelegramError",
    "NotFound": "TelegramError",
    "Conflict": "TelegramError",
    "TooManyRequests": "TelegramError",
    "ServerError": "TelegramError",
    **dict.fromkeys(
        [
            "ChatNotFound",
            "UserNotFound",
            "ChatMigrated",
            "MessageNotModified",
            "MessageToEditNotFound",
            "MessageCantBeEdited",
            "MessageToDeleteNotFound",
            "MessageCantBeDeleted",
            "ReplyMessageNotFound",
            "MessageTextIsEmpty",
            "MessageIsTooLong",
            "CantParseEntities",
            "QueryIsTooOld",
            "WrongFileIdentifier",
            "ButtonDataInvalid",
            "NotEnoughRights",
            "PeerIdInvalid",
            "MessageThreadNotFound",
            "NotEnoughRightsToSend",
            "NoWriteAccess",
            "ChatAdminRequired",
            "UserIsAdministrator",
            "MethodForSupergroupsOnly",
            "ButtonUrlInvalid",
            "MessageIdInvalid",
            "MessageCantBeForwarded",
            "NoTextToEdit",
            "CaptionIsTooLong",
            "FileIsTooBig",
            "FailedToGetUrlContent",
        ],
        "BadRequest",
    ),
    **dict.fromkeys(
        ["BotBlocked", "BotKicked", "BotNotMember", "CantInitiateConversation", "UserDeactivated", "CantSendToBots"],
        "Forbidden",
    ),
    "TerminatedByOtherGetUpdates": "Conflict",
    "WebhookActive": "Conflict",
}
OVERRIDES = load_overrides(ROOT / "spec" / "overrides.yaml")
CATALOGUE = read_catalogue((ROOT / "spec" / "bot_api_errors.json").read_bytes())
HAND_ROWS = [
    (error.name, error.error_code, p)
    for error in OVERRIDES.errors
    if not error.entry
    for p in (error.description, *error.also_descriptions)
]
COVERED = {entry: name for name, found in match_named(CATALOGUE, HAND_ROWS).items() for entry in found}
HAND_ORDER = sorted(HAND_ROWS, key=lambda row: (row[1], -len(row[2]), row[2]))  # DEC-020's lookup order
CATALOGUE_TEXTS = [(entry, text) for entry in CATALOGUE for text in entry.texts]


def test_the_46_hand_named_errors_are_unchanged() -> None:
    assert len(HAND_NAMED) == 46
    for name, base in HAND_NAMED.items():
        cls = getattr(e, name)
        assert cls.__name__ == name
        assert cls.__bases__[0].__name__ == base
    hand = {error.name: error for error in OVERRIDES.errors if not error.entry}
    assert set(hand) == set(HAND_NAMED) - {
        "TelegramError",
        "BadRequest",
        "Unauthorized",
        "Forbidden",
        "NotFound",
        "Conflict",
        "TooManyRequests",
        "ServerError",
    }
    for name, error in hand.items():
        assert getattr(e, name).hint == error.hint
        for pattern in (error.description, *error.also_descriptions):
            assert (error.error_code, pattern, getattr(e, name)) in e.NAMED_ERRORS


def test_a_hand_named_error_keeps_every_text_it_matched() -> None:
    # MessageIdInvalid ("message_id_invalid") keeps REPLY_MESSAGE_ID_INVALID: its hint fits, and a class of its own
    # would change what the hand-named class catches (DEC-185)
    assert type(e.error_for(400, "Bad Request: REPLY_MESSAGE_ID_INVALID")) is e.MessageIdInvalid
    assert {entry.pattern for entry, name in COVERED.items() if name == "MessageIdInvalid"} == {
        "message_id_invalid",
        "reply_message_id_invalid",
    }


@pytest.mark.parametrize(("entry", "text"), CATALOGUE_TEXTS, ids=[text[:60] for _, text in CATALOGUE_TEXTS])
def test_error_for_on_every_source_text(entry: Any, text: str) -> None:
    error = e.error_for(entry.error_code, text)
    assert isinstance(error, e.ERROR_CLASSES[entry.error_code])
    assert error.description == text
    hand = next((n for n, c, p in HAND_ORDER if c == entry.error_code and p in text.lower()), None)
    if hand is not None:  # a text a hand-named error matched keeps it, whatever has a hint since
        assert type(error).__name__ == hand
    named_from_catalogue = [cls for c, p, cls in e.NAMED_ERRORS if c == entry.error_code and p == entry.pattern]
    if named_from_catalogue:  # an entry with a class of its own raises it for every text
        assert type(error) is named_from_catalogue[0]
    assert str(error).endswith(type(error).hint)


# The hinted catalogue entries, batch by batch (DEC-185): the class names are public API, kept forever.
HINT_BATCHES = {
    "1a": [  # messages: sending and formatting (entities, parse modes, link previews, send options, reply parameters)
        "BotsCantSendScheduledMessages",
        "CantForceVideoProcessing",
        "CantScheduleMessagesInChannelDirectMessagesChats",
        "CantSchedulePaidMessages",
        "CantScheduledTillOnlineMessagesInChatWithSelf",
        "CantSendMessageWithoutContent",
        "CantSendScheduledLiveLocationMessages",
        "CantSendScheduledSelfDestructingMessages",
        "CantUseMessageEffectsInChat",
        "CantUseMessageEffectsInMethod",
        "EntityBeginningAtUtf16Offset",
        "EntityBeginsAfterEndOfTextAtUtf16Offset",
        "EntityBeginsInMiddleOfUtf16SymbolAtByteOffset",
        "EntityBoundsInvalid",
        "InputMessageContentMustBeNonEmpty",
        "InvalidMediaTimestampSpecified",
        "InvalidMessageContentSelfDestructTimeSpecified",
        "InvalidMessageRepeatPeriodSpecified",
        "InvalidPriceForPaidMessageSpecified",
        "InvalidPriceForPaidMessagesSpecified",
        "InvalidSendDateSpecified",
        "LinkPreviewUrlMustBeEncodedInUtf8",
        "MessageEntityPreCodeLanguageMustBeEncodedInUtf8",
        "MessageEntityTextUrlUrlMustBeEncodedInUtf8",
        "MessageTooLong",
        "MessageWasNotSent",
        "MessagesCanBeScheduledTillOnlineOnlyInPrivateChats",
        "ParseModeMustBeNonEmpty",
        "QuoteTextInvalid",
        "ReceiveEntityWithIncorrectLength",
        "ReceiveEntityWithIncorrectOffset",
        "RepeatedScheduledMessagesArentSupported",
        "ReplyMarkupInvalid",
        "ReplyMarkupIsTooLong",
        "ReplyToMonoforumPeerInvalid",
        "ScheduleTooMuch",
        "SendAsPeerInvalid",
        "SendDateIsTooFarInFuture",
        "TextMustBeEncodedInUtf8",
        "TextMustBeNonEmpty",
        "UnallowedMessageContentSpecified",
        # the parse-mode errors, nested under CantParseEntities (DEC-187)
        "CantFindEndOf",
        "CantFindEndOfEntityStartingAtByteOffset",
        "CantFindEndOfUrlAtByteOffset",
        "CantFindEndTagCorrespondingToStartTag",
        "EmptyAttributeNameInTag",
        "EntityMustContainTgEmojiOrTgTimeUrl",
        "InvalidCustomEmojiIdentifierSpecified",
        "InvalidTgEmojiOrTgTimeUrlSpecified",
        "IsReservedAndMustBeEscapedWithPreceding",
        "TagSpanMustHaveClassTgSpoilerAtByteOffset",
        "TextContainsInvalidUnicodeCharactersAfterDecoding",
        "UnclosedEndTagAtByteOffset",
        "UnclosedStartTag",
        "UnclosedStartTagAtByteOffset",
        "UnexpectedEndOfNameTokenAtByteOffset",
        "UnexpectedEndTagAtByteOffset",
        "UnmatchedEndTagAtByteOffset",
        "UnsupportedStartTag",
    ],
    "1b": [  # messages: editing, deleting, forwarding and copying (message lookups, unpinning, local messages)
        "CantAddLocalMessageWithSpecifiedContent",
        "CantAddLocalMessageWithoutContent",
        "CantCopyMessage",
        "CantCopyMessageContent",
        "CantEditMessageWithoutNewContent",
        "CantFindMessageToCopy",
        "CantForwardMessagesToSpecificMessageThread",
        "CantForwardScheduledMessages",
        "CantUnpinAllMessages",
        "CantUseForwardedMessage",
        "DataInvalid",
        "InputMessageContentTypeMustBeInputMessageTextOr",
        "InvalidMessageIdentifier",
        "InvalidMessageSpecified",
        "MessageCantBeUsedInMethod",
        "MessageIdentifiersMustBeInStrictlyIncreasingOrder",
        "MessageIdsEmpty",
        "MessageIsTooOldToBeReSentAutomatically",
        "MessageNotFound",
        "MessageToCopyNotFound",
        "MessageToDeleteReactionsNotFound",
        "MessageToForwardNotFound",
        "MessageToReactNotFound",
        "MessageToUnpinNotFound",
        "MessageWasNotForwarded",
        "MsgIdInvalid",
        "ThereAreNoMessagesToForward",
        "ThereIsNoCaptionInMessageToEdit",
        "TooManyMessagesToForward",
    ],
    "1c": [  # messages: polls, checklists, reactions and senders, drafts, suggested posts, rich messages
        "AnchorNameMustBeEncodedInUtf8",
        "BlockIsNotAllowed",
        "ButtonMustBeNonEmpty",
        "CantSendSuggestedPostsWithMethod",
        "ChecklistMustBeNonEmpty",
        "ChecklistMustHaveAtLeast1Task",
        "ChecklistMustHaveAtMost",
        "ChecklistTaskIdentifierMustBePositive",
        "ChecklistTaskMustBeNonEmpty",
        "ChecklistTaskTextLengthMustNotExceed",
        "ChecklistTitleLengthMustNotExceed",
        "CorrectQuizOptionListMustBeIncreasing",
        "CorrectQuizOptionListMustBeNonEmpty",
        "CustomEmojiAlternativeTextMustBeEncodedInUtf8",
        "InvalidCountryCodeSpecified",
        "InvalidPostSendDateSpecified",
        "InvalidRandomId",
        "InvalidReactionTypeSpecified",
        "InvalidReactionsSpecified",
        "InvalidRichMessageFileIdentifierSpecified",
        "InvalidUserIdentifierSpecified",
        "MathematicalExpressionMustBeEncodedInUtf8",
        "MediaMustBeNonEmpty",
        "MessageAutoDeleteTimeCantBeNegative",
        "MessageIsNotPoll",
        "MessagePollNotFound",
        "MessageSenderMustBeNonEmpty",
        "MessageWithPollToStopNotFound",
        "PollCantBeStopped",
        "PollCantHaveMoreThan",
        "PollHasAlreadyBeenClosed",
        "PollMustHaveAtLeastOneAnswerOption",
        "PollOptionMustBeNonEmpty",
        "PollOptionsLengthMustNotExceed",
        "PollQuestionLengthMustNotExceed",
        "PollTypeMustBeNonEmpty",
        "ReferenceNameMustBeEncodedInUtf8",
        "RichTextEmailAddressMustBeEncodedInUtf8",
        "RichTextMustBeEncodedInUtf8",
        "RichTextPhoneNumberMustBeEncodedInUtf8",
        "RichTextUrlMustBeEncodedInUtf8",
        "SaveDraftFailed",
        "StateHashMustBeEncodedInUtf8",
        "StateHashMustBeNonEmpty",
        "SuggestedPostNotFound",
        "SuggestedPostsCanBeSentOnlyToChannelDirectMessages",
        "ThereIsNoChecklistInMessageToEdit",
        "TooManyCountriesSpecified",
        "TopicClosed",
        "TopicHasNoDrafts",
        "UnallowedMediaSpecified",
        "UnknownChatIdentifierSpecified",
        "UnknownUserIdentifierSpecified",
        "UseDraftMessageContentInputRichMessageInsteadOf",
        "WrongPhoneNumberSpecified",
        "WrongPollDataSpecified",
        "WrongPollMessageSpecified",
    ],
    "1d": [  # messages: a text of a conditional between two literals, which the extractor read from 2026-12-17
        "MessageCantBeCopied",
    ],
    "2a": [  # media and files: uploads (InputFile, file:// paths), files by URL, sizes and formats
        "AnimationMustBeNonEmpty",
        "AudioMustBeNonEmpty",
        "AudioPerformerMustBeEncodedInUtf8",
        "AudioTitleMustBeEncodedInUtf8",
        "CantFindRealFilePath",
        "CantGetStatAboutFile",
        "CantUploadAudioFileEmptyFile",
        "CantUploadAudioFileWrongFileType",
        "CantUseInputFileId",
        "CantUseInputFileRemote",
        "CantUseWebFileAsAudio",
        "CantUseWebPhotoAsProfilePhoto",
        "DimensionsOfPhotoAreTooBig",
        "DocumentMustBeNonEmpty",
        "FailedToUploadFile",
        "FailedToUploadMessageContent",
        "FileMustBeNonEmpty",
        "FileMustBeRegularFile",
        "FileMustHaveNonEmptyPath",
        "FileOfSize",
        "FilePart1Missing",
        "FilePartInvalid",
        "FilePartLengthInvalid",
        "FileSizeHasChanged",
        "FileWasModified",
        "GenerationHasAlreadyBeenFinished",
        "HeightOfPhotoIsTooBig",
        "InputFileIsNotSpecified",
        "InvalidFileHttpUrlSpecified",
        "InvalidLocalPrefixSize",
        "MediaCaptionTooLong",
        "MediaEmpty",
        "MessageSendFailed",
        "NeedFullLocalOrGenerate",
        "NewFilesCantBeUploadedUsingMethod",
        "PhotoExtInvalid",
        "PhotoHasUnsupportedExtension",
        "PhotoMustBeNonEmpty",
        "SendingOfInternalDatabaseFilesIsForbidden",
        "SizeOfPhotoIsTooBig",
        "UnknownGenerationId",
        "UrlMustBeInUtf8",
        "UserRestrictedReceivingOfVideoNoteMessages",
        "UserRestrictedReceivingOfVoiceNoteMessages",
        "VideoMustBeNonEmpty",
        "VideoNoteMustBeNonEmpty",
        "VoiceNoteMustBeNonEmpty",
        "WidthOfPhotoIsTooBig",
        "WrongFileType",
        "WrongHttpUrlSpecified",
        "WrongVideoNoteLength",
    ],
    "2b": [  # media and files: file_id and get_file, file identifiers and references, chat and profile photos
        "CantChangeChatPhoto",
        "CantChangePrivateChatPhoto",
        "CantDownloadOrGenerateFile",
        "CantFindPhoto",
        "CantMergeFiles",
        "CantMergeFilesDifferentEncryptionKeys",
        "CantMergeFilesFirstIdentifierIsInvalid",
        "CantMergeFilesSecondIdentifierIsInvalid",
        "CantUseEncryptedFile",
        "CantUseFileOfType",
        "CantUseInputChatPhotoPrevious",
        "DownloadLimitMustBeNonNegative",
        "DownloadOffsetMustBeNonNegative",
        "FailedToFindAnimation",
        "FailedToReuploadFile",
        "FailedToReuploadTheFile",
        "FileDownloadHasFailedOrWasCanceled",
        "FileIdInvalid",
        "FileIdNotSpecified",
        "FileNotFound",
        "FileSourceIsNotFound",
        "FirstFileIdIsInvalid",
        "InvalidFileId",
        "InvalidProfilePhotoIdentifierSpecified",
        "InvalidRemoteFileIdentifier",
        "LimitMustBeNonNegative",
        "LocationInvalid",
        "MtprotoClusterInvalid",
        "NewProfilePhotoMustBeNonEmpty",
        "NoLocation",
        "PhotoCantBeDeleted",
        "PriorityMustBeBetween1And32",
        "RemoteFileIdentifierMustBeNonEmpty",
        "UnexpectedConversionType",
        "UnknownProfilePhotoIdSpecified",
        "UnknownProfilePhotoIdentifierSpecified",
        "WrongFileIdOrFileIsTemporarilyUnavailable",
        "WrongMainFrameTimestampSpecified",
        "WrongRemoteFileIdentifierSpecified",
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeIt",
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong",
    ],
    "2c": [  # media and files: albums, paid media, thumbnails, audio covers, locations, venues, contacts, dice, polls
        "CantBeMixedWithOtherMediaTypes",
        "CantChangeMediaTypeInAlbum",
        "CantEditLiveLocationInScheduledMessage",
        "CantEnableSelfDestructionForMedia",
        "CantReplaceVideoStartTimestamp",
        "CantUseMediaOfSpecifiedTypeInAlbum",
        "ContactMustBeNonEmpty",
        "DiceEmojiMustBeEncodedInUtf8",
        "ExtendedMediaCantBeAddedToInvoice",
        "ExtendedMediaInvalid",
        "FailedToUploadThumbnailWithoutLocalLocation",
        "FirstNameMustBeEncodedInUtf8",
        "InputFileIdIsNotSupportedForThumbnails",
        "InputFileRemoteIsNotSupportedForThumbnails",
        "InputThumbnailNotSpecified",
        "InvalidLiveLocationSpecified",
        "InvalidLocationSpecified",
        "InvalidPollMediaContentSpecified",
        "InvalidPollOptionMediaContentSpecified",
        "LastNameMustBeEncodedInUtf8",
        "LiveLocationMustBeNonEmpty",
        "MessageContentTypeCantBeUsedInAlbum",
        "MessageMediaCantBeEdited",
        "PaidMediaTypeMustBeNonEmpty",
        "ParameterShowCaptionAboveMediaMustBeSameForAll",
        "PerformerMustBeEncodedInUtf8",
        "PhoneNumberMustBeEncodedInUtf8",
        "PollOptionLinkMustBeNonEmpty",
        "ThereIsNoLiveLocationInMessageToEdit",
        "TitleMustBeEncodedInUtf8",
        "TitleOrPerformerMustBeNonEmpty",
        "TooManyMessagesToSendAsAlbum",
        "VCardMustBeEncodedInUtf8",
        "VenueAddressMustBeEncodedInUtf8",
        "VenueIdentifierMustBeEncodedInUtf8",
        "VenueMustBeNonEmpty",
        "VenueProviderMustBeEncodedInUtf8",
        "VenueTitleMustBeEncodedInUtf8",
        "VenueTypeMustBeEncodedInUtf8",
        "WrongLiveLocationHeadingSpecified",
        "WrongLiveLocationPeriodSpecified",
        "WrongLiveLocationProximityAlertRadiusSpecified",
        "WrongVenueLocationSpecified",
    ],
    "3a": [  # chats and members: chat identifiers and lookup (migrated, deleted, inaccessible chats), users, lists
        "AdministratorListIsInaccessible",
        "BasicGroupNotFound",
        "CantAccessChat",
        "CantAccessChatToCopyMessageFrom",
        "CantAccessChatToForwardMessagesFrom",
        "CantAccessUser",
        "ChannelInvalid",
        "ChannelMonoforumUnsupported",
        "ChannelPrivate",
        "ChannelPublicGroupNa",
        "ChatIdIsEmpty",
        "ChatInfoNotFound",
        "ChatIsDeactivated",
        "ChatIsNotAccessible",
        "ChatIsNotInChatList",
        "ChatListNotFound",
        "ChatToCopyMessageFromNotFound",
        "ChatToForwardMessagesFromNotFound",
        "ChatToForwardMessagesToNotFound",
        "FrozenParticipantMissing",
        "GroupChatWasDeleted",
        "GroupNotFound",
        "HaveNoAccessToChat",
        "HaveNoAccessToUser",
        "InvalidBasicGroupIdentifier",
        "InvalidChatIdentifierSpecified",
        "InvalidMessageIdentifierSpecified",
        "InvalidSupergroupIdentifier",
        "InvalidUserIdentifier",
        "LimitMustBePositive",
        "MemberListIsInaccessible",
        "MemberNotFound",
        "MessageHasWrongType",
        "MessageSenderIsNotAccessible",
        "NotEnoughRightsToChangeUserEmojiStatus",
        "NotInChat",
        "ParameterLimitMustBeNonNegative",
        "ParameterLimitMustBePositive",
        "ParameterOffsetMustBeNonNegative",
        "ReactionSenderNotFound",
        "SenderChatIdIsEmpty",
        "SenderChatIdIsNotValidInteger",
        "SupergroupNotFound",
        "UserBotInvalid",
        "UserDeleted",
        "UserIsBot",
        "UserIsDeleted",
        "UserIsInaccessible",
        "UserIsNotBot",
        "UserNotParticipant",
        "UserPermissionDenied",
        "WrongMessageIdentifier",
        "WrongScheduledMessageIdentifier",
    ],
    "3b": [  # chats: chat settings, pins, forum topics and direct messages topics
        "AggressiveAntiSpamChecksCanBeEnabledInSupergroups",
        "AggressiveAntiSpamChecksCantBeEnabledInBroadcast",
        "BasicGroupIsTooSmall",
        "CantAccessTopic",
        "CantChangeChannelChatPermissions",
        "CantChangePrivateChatAvailableReactions",
        "CantChangePrivateChatDescription",
        "CantChangePrivateChatPermissions",
        "CantChangePrivateChatTitle",
        "CantUpdatePinnedMessage",
        "ChannelDirectMessagesTopicMustBeSpecified",
        "ChatCantHaveWelcomeMessages",
        "ChatDescriptionIsNotModified",
        "ChatDoesntHaveThreads",
        "ChatDoesntHaveTopics",
        "ChatIsNotAForum",
        "ChatIsNotAdministeredChannelDirectMessagesChat",
        "ChatIsNotSavedMessagesChat",
        "ChatIsNotSupergroupForum",
        "ChatNotModified",
        "GroupMembersAreHiddenByDefaultInChannels",
        "InvalidForumTopicIdentifierSpecified",
        "InvalidIconColorSpecified",
        "InvalidMessageThreadIdentifierSpecified",
        "InvalidProfileTabSpecifiedForChat",
        "InvalidResultReceived",
        "InvalidTopicIdentifierSpecified",
        "MessageAutoDeleteTimeInChatCantBeChanged",
        "MessageCantBePinned",
        "MessageToPinNotFound",
        "MessagesCantBeExplicitlySentToSavedMessagesTopic",
        "MessagesCantBePinnedOnlyForSelfInChat",
        "NameMustBeNonEmpty",
        "NewPermissionsMustBeNonEmpty",
        "ProfileTabMustBeNonEmpty",
        "ScheduledMessageCantBePinned",
        "ServiceMessagesCantBePinned",
        "SupergroupIsTooSmall",
        "TheChatIsNotAForum",
        "TitleMustBeNonEmpty",
        "ToggleDialogPinFailed",
        "TopicNotFound",
        "TopicNotModified",
        "WrongDirectMessagesTopicIdentifierSpecified",
    ],
    "3c": [  # members: administrators, owners, custom titles; what a chat type can't take; local messages
        "AtLeastOneChatTypeMustBeAllowed",
        "CantAddAnotherOwnerToChat",
        "CantAddChatsAsChatMembers",
        "CantAddLocalMessageToChat",
        "CantChangeOwnerInBasicGroupChats",
        "CantDeleteChat",
        "CantDeleteChatHistoryWithoutRemovingChat",
        "CantEditChatAdministrators",
        "CantEditChatOwner",
        "CantPromoteChatsToChatAdministrators",
        "CantPromoteMembersInChat",
        "CantPromoteOrDemoteSelf",
        "CantPromoteSelf",
        "CantRemoveChatOwner",
        "ChannelPostCantHaveUserAsSender",
        "ChatActionsCantBeSentToChannelDirectMessagesChats",
        "ChatForwardsRestricted",
        "ChatGuestSendForbidden",
        "ChatHistoryCantBeDeleted",
        "ChatMemberStatusCantBeChangedInPrivateChats",
        "ChatMemberTagCantBeChangedInPrivateChats",
        "ChatsCantBeMembersOfBasicGroups",
        "ChecklistsCantBeSentToChannelChats",
        "ChecklistsCantBeSentToChannelDirectMessagesChats",
        "CustomTitleChangeForbidden",
        "CustomTitleEmojiNotAllowed",
        "CustomTitleInvalid",
        "GroupSendFailed",
        "InvalidMessageContentType",
        "MessageMustHaveSender",
        "MessagesCanSelfDestructOnlyInPrivateChats",
        "NeedAdministratorRightsInChannelChat",
        "NeedOwnerRightsInGroupChat",
        "NonAnonymousPollsCantBeSentToChannelChats",
        "PollVotersCanBeRestrictedOnlyInChannelChats",
        "PollsCantBeSentToChannelDirectMessagesChats",
        "PollsCantBeSentToPrivateChat",
        "SenderChatMustBeSupergroupOrChannel",
        "ThereAreNoMessagesToSend",
        "WrongSenderUser",
    ],
    "3d": [  # members: bans and restrictions, leaving and joining, invite links, join requests
        "CantBanChatsInBasicGroups",
        "CantBanMembersInPrivateChats",
        "CantForwardNegativeNumberOfMessages",
        "CantInviteMembersToPrivateChat",
        "CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead",
        "CantLeavePrivateChats",
        "CantRestrictChat",
        "CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat",
        "CantRestrictSelf",
        "CantRestrictUsersInBasicGroupChats",
        "CantReturnToKickedFromChat",
        "CantUnrestrictSelf",
        "ChatCantBeJoinedExplicitlySendMessageInstead",
        "ChatCantHaveJoinRequests",
        "InvalidSubscriptionPricingSpecified",
        "InviteLinkMustBeNonEmpty",
        "InviteRequestDeclined",
        "InviteRequestSent",
        "JoinGuardTimeout",
        "MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval",
        "OtherChatsCanOnlyBeBannedOrUnbanned",
        "UserIsBannedFromChat",
        "UserPrivacyRestricted",
    ],
    "5": [  # payments and Stars: invoices, prices, tips, shipping, paid media, Stars balances
        "AddressMustBeNonEmpty",
        "BotIsntOwned",
        "CityMustBeEncodedInUtf8",
        "CountryCodeMustBeEncodedInUtf8",
        "InvalidAmountOfGramCentsSpecified",
        "InvalidMaxTipAmountOfCurrencySpecified",
        "InvalidMediaPriceSpecified",
        "InvalidNumberOfPaidMediaSpecified",
        "InvalidPaidMediaFileSpecified",
        "InvoiceBotStartParameterMustBeEncodedInUtf8",
        "InvoiceCurrencyMustBeEncodedInUtf8",
        "InvoiceDescriptionMustBeEncodedInUtf8",
        "InvoiceMustBeNonEmpty",
        "InvoicePhotoUrlMustBeEncodedInUtf8",
        "InvoiceProviderDataMustBeEncodedInUtf8",
        "InvoiceProviderTokenMustBeEncodedInUtf8",
        "InvoiceTermsOfServiceUrlMustBeEncodedInUtf8",
        "InvoiceTitleMustBeEncodedInUtf8",
        "PaidMediaCanBeSentOnlyInChannelChats",
        "PaidMediaMustBeNonEmpty",
        "PostalCodeMustBeEncodedInUtf8",
        "PricePartLabelMustBeEncodedInUtf8",
        "PricePartMustBeNonEmpty",
        "ShippingOptionIdentifierMustBeEncodedInUtf8",
        "ShippingOptionMustBeNonEmpty",
        "ShippingOptionTitleMustBeEncodedInUtf8",
        "StateMustBeEncodedInUtf8",
        "StreetLineMustBeEncodedInUtf8",
        "SuggestedTipAmountCantBeBiggerThanMaxTipAmount",
        "SuggestedTipAmountMustBePositive",
        "ThereCanBeAtMost4SuggestedTipAmounts",
        "ThereMustBeAtLeastOnePricePart",
        "ThereMustBeAtLeastOneShippingOption",
        "TooBigAmountOfCurrencySpecified",
        "TotalPriceIsTooBig",
        "TotalPriceMustBePositive",
        "UnallowedChatSpecified",
        "WrongCountryCodeSpecified",
        "WrongInvoiceInformationSpecified",
    ],
    "6": [  # stickers: sticker sets, sticker files and formats, emoji, sticker photos
        "AnimatedStickersCantBeUploadedByUrl",
        "AtLeast1StickerMustBeSpecified",
        "BackgroundMustBeNonNull",
        "CantSendEmojiStickersInMessages",
        "CantSetSupergroupStickerSet",
        "CantUploadStickerFileEmptyFile",
        "CantUploadStickerFileWrongFileType",
        "CantUseWebFileToCreateSticker",
        "ChatStickerSetCanBeSetOnlyForSupergroups",
        "CustomEmojiNotFound",
        "EmojisMustBeEncodedInUtf8",
        "FailedToFindSticker",
        "InputStickerMustBeNonEmpty",
        "InvalidNumberOfColorsSpecified",
        "InvalidStickerEmojis",
        "InvalidStickerSetNameIsSpecified",
        "KeywordsMustBeEncodedInUtf8",
        "MessageIsNotAnimatedEmojiMessage",
        "MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji",
        "MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker",
        "OldStickerMustBeNonEmpty",
        "OnlyCustomEmojiStickersSupportRepainting",
        "StickerFormatMustBeNonEmpty",
        "StickerMustBeNonEmpty",
        "StickerMustNotBeNull",
        "StickerSetNameIsAlreadyOccupied",
        "StickerSetNameIsEmpty",
        "StickerSetNameMustBeNonEmpty",
        "StickerSetNotFound",
        "StickerSetTitleMustBeNonEmpty",
        "StickersetInvalid",
        "TooBigOffsetSpecified",
        "TooManyCustomEmojiIdentifiersSpecified",
        "TrendingStickerSetsWereUpdated",
        "TypeMustBeNonNull",
        "VideoStickersCantBeUploadedByUrl",
        "WrongStickerFileSpecified",
        "WrongStickerPositionSpecified",
    ],
    "7a": [  # inline mode: inline query results, their button, inline messages, prepared messages, widgets
        "ButtonTypeMustBeNonEmpty",
        "CantSendEncryptedFile",
        "CantSendWebFile",
        "CantUseEmptyStartParameter",
        "FieldFirstNameMustBeNonEmpty",
        "FieldPhoneNumberMustContainValidPhoneNumber",
        "InlineKeyboardButtonTypeMustBeNonEmpty",
        "InlineMessageMustBeNonEmpty",
        "InlineQueryButtonWebApp",
        "InlineQueryResultMustBeNonEmpty",
        "InvalidCacheTimeSpecified",
        "InvalidInlineMessageContentSpecified",
        "InvalidInlineMessageIdentifierSpecified",
        "InvalidMessageContentSpecified",
        "InvalidWidgetIdentifierSpecified",
        "InvalidWidgetSizeSpecified",
        "LinkToUserCantBeUsedInWebAppButton",
        "LocationMustBeNonEmpty",
        "MessageWithWidgetToEditNotFound",
        "SentMessageContentMustBeExplicitlySpecified",
        "StringsMustBeEncodedInUtf8",
        "TooLongStartParameterSpecified",
        "TooManyInlineQueryResultsSpecified",
        "UnallowedCharactersInStartParameterAreUsed",
        "UnallowedDocumentMimeType",
        "UnallowedInlineMessageContentType",
        "UnallowedVideoMimeType",
        "WidgetChatDataMustBeEncodedInUtf8",
        "WidgetHtmlCodeMustBeEncodedInUtf8",
        "WidgetHtmlCodeMustBeNonEmpty",
        "WidgetPublicDataMustBeEncodedInUtf8",
        "WrongAnimationMimeTypeSpecified",
        "WrongStickerFileIdSpecified",
    ],
    "7b": [  # callback queries, inline and reply keyboard buttons, rich message button rows, Web Apps
        "BotAppInvalid",
        "BusinessMessagesCantBeSentAsEphemeralRepliesTo",
        "ButtonInChannelChat",
        "ButtonRowMustBeNonEmpty",
        "CantForceQuizModeAndRegularPollSimultaneously",
        "CantUseCallbackWithPasswordInlineButton",
        "ChatsCanBeRequestedInPrivateChatsOnly",
        "InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8",
        "InlineKeyboardButtonError",
        "InlineKeyboardButtonForwardTextMustBeEncodedInUtf8",
        "InlineKeyboardButtonLogin",
        "InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8",
        "InlineKeyboardButtonSwitchInlineQueryMustBeEncoded",
        "InlineKeyboardButtonTextMustBeEncodedInUtf8",
        "InlineKeyboardButtonTextMustBeNonEmpty",
        "InlineKeyboardButtonWebApp",
        "InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8",
        "InlineKeyboardExpected",
        "InvalidBotUserIdSpecified",
        "KeyboardButtonTextMustBeEncodedInUtf8",
        "KeyboardButtonTextMustBeNonEmpty",
        "KeyboardButtonWebApp",
        "LinkToUserCantBeUsedInLoginUrlButtons",
        "LinkToUserCantBeUsedInWebAppUrlButtons",
        "LocationCanBeRequestedInPrivateChatsOnly",
        "ManagedBotsCanBeRequestedInPrivateChatsOnly",
        "PhoneNumberCanBeRequestedInPrivateChatsOnly",
        "PollCanBeRequestedInPrivateChatsOnly",
        "TargetChatMustBeNonEmpty",
        "UnsupportedTargetChatSpecified",
        "UsersCanBeRequestedInPrivateChatsOnly",
        "WebAppButtonsCanBeUsedInPrivateChatsOnly",
    ],
    "8": [  # business accounts and business messages, gifts, stories
        "BoostsRequired",
        "BusinessConnectionNotFound",
        "CantAccessStory",
        "CantAccessStoryToRepost",
        "CantForwardMessagesAsBusiness",
        "CantSendWidgetsAsBusiness",
        "CantUseStory",
        "CantUseWebFile",
        "CantUseWebPhotoAsStory",
        "ChatMustBePrivateChat",
        "ConnectionIedntifierMustBeNonEmpty",
        "FailedToEditStory",
        "FailedToRepostStory",
        "FormSubmitDuplicate",
        "GiftNotFound",
        "HaveNoAccessToGiftReceiver",
        "HaveNoAccessToNewGiftOwner",
        "HaveNotEnoughTelegramStars",
        "InputStoryContentMustBeNonEmpty",
        "InvalidAmountOfTelegramStarsSpecified",
        "InvalidAmountOfTelegramStarsToTransferSpecified",
        "InvalidAudioFileIdentifierSpecified",
        "InvalidGiftIdentifierSpecified",
        "InvalidStoryActivePeriodSpecified",
        "InvalidStoryAlbumIdentifierSpecified",
        "InvalidStoryIdentifierSpecified",
        "InvalidStoryToRepostSpecified",
        "InvalidVideoDurationSpecified",
        "MessageHasNoFile",
        "MessagesMustNotBeSentToSelf",
        "PremiumAccountRequired",
        "StoriesTooMuch",
        "StoryCantBeDeleted",
        "StoryCantBeEdited",
        "StoryCantBeReposted",
        "StoryIsNotSentYet",
        "StoryIsTooOld",
        "StoryMustBeOutgoing",
        "StoryNotFound",
        "StoryNotModified",
        "StoryToRepostNotFound",
        "StoryUploadHasBeenAlreadyCompleted",
        "StoryViewersArentAvailable",
        "TooManyMessagesIdentifiersSpecified",
        "TriedToSendTooManyStoriesAboveDailyLimit",
        "UsernameIsInvalid",
        "WrongCoverTimestampSpecified",
        "WrongMessageIdentifierSpecified",
        "WrongStoryFileSpecified",
        "WrongStoryIdentifierSpecified",
        "WrongTransferPriceSpecified",
        "WrongUpgradePriceSpecified",
    ],
    "9a": [  # bot settings, commands, menu button, webhooks, getUpdates
        "BotCantBeEdited",
        "BotMustBeOwned",
        "BotMustHaveMainMiniApp",
        "BotSettingMustBeNonEmpty",
        "CallbackQueryModeMustBeNonEmpty",
        "CantAccessVerifiedEntity",
        "CantChangeCommandsInChannelChats",
        "CantUseSpecifiedScopeInPrivateChats",
        "CantUseWebPhotoAsPreview",
        "CertificateSizeIsTooBig",
        "CommandDescriptionLengthMustNotExceed",
        "CommandDescriptionMustBeEncodedInUtf8",
        "CommandDescriptionMustBeNonEmpty",
        "CommandLengthMustNotExceed",
        "CommandMustBeEncodedInUtf8",
        "CommandMustBeNonEmpty",
        "InvalidBotUserIdentifierSpecified",
        "InvalidLanguageCodeSpecified",
        "InvalidShareDenominatorSpecified",
        "InvalidWebhookUrlSpecified",
        "MenuButtonTextMustBeEncodedInUtf8",
        "MenuButtonTextMustBeNonEmpty",
        "MenuButtonUrlMustBeEncodedInUtf8",
        "MenuButtonWebAppError",
        "MethodNotFound",
        "RightsNotModified",
        "SecretTokenContainsIllegalCharacters",
        "SecretTokenIsTooLong",
        "TerminatedBySetWebhookRequest",
        "WrongMediaToEditSpecified",
    ],
    "9b": [  # games, rich message blocks, dates, member tags, raw MTProto codes, the rest
        "BlockMustBeNonEmpty",
        "BotNotFound",
        "CantDeleteHistoryOf",
        "CantUseAction",
        "CommunityNotFound",
        "FrozenMethodInvalid",
        "GameScoreCantBeSet",
        "GameShortNameMustBeEncodedInUtf8",
        "GameShortNameMustBeNonEmpty",
        "GamesCantBeSentToChannelDirectMessagesChats",
        "InvalidCommunityIdentifier",
        "InvalidDateFormatUsed",
        "InvalidDateSpecified",
        "InvalidListItemTypeSpecified",
        "InvalidMapPropertiesSpecified",
        "InvalidSectionHeadingSizeSpecified",
        "InvalidTableCellColspanSpecified",
        "InvalidTableCellRowspanSpecified",
        "LanguageMustBeEncodedInUtf8",
        "ListItemMustBeNonEmpty",
        "ListMustBeEitherOrderedOrUnordered",
        "ListMustBeNonEmpty",
        "MessageToGetGameHighScoresNotFound",
        "MessageToSetGameScoreNotFound",
        "MsgWaitFailed",
        "MsgWaitTimeout",
        "PersistentTimestampInvalid",
        "ResultIsFalse",
        "TableCellMustBeNonEmpty",
        "TagChangeForbidden",
        "TagEmojiNotAllowed",
        "TagInvalid",
        "ToggleDialogMarkFailed",
        "ToggleDialogTranslationsFailed",
        "WrongGameShortNameSpecified",
        "WrongTypeOfWebPageContent",
    ],
    "10a": [  # request parsing: JSON objects and arrays that can't be parsed
        "CantParseAcceptedGiftTypesJsonObject",
        "CantParseAddedUserIdsJsonObject",
        "CantParseBotCommandScopeJsonObject",
        "CantParseChatAdministratorRightsJsonObject",
        "CantParseCommandsJsonObject",
        "CantParseCorrectOptionIdentifiersJsonObject",
        "CantParseCountryCodesJsonObject",
        "CantParseCustomEmojiIdentifiersJsonObject",
        "CantParseEmojiListJsonArray",
        "CantParseEphemeralMessageParametersJsonObject",
        "CantParseErrorsJsonObject",
        "CantParseInlineQueryResultsButtonJsonObject",
        "CantParseInputChecklistJsonObject",
        "CantParseInputMediaJsonObject",
        "CantParseInputPaidMediaJsonObject",
        "CantParseInputPollMediaJsonObject",
        "CantParseJsonEncodedInlineQueryResults",
        "CantParseJsonEncodedWebViewQueryResults",
        "CantParseKeyboardButtonJsonObject",
        "CantParseKeywordsJsonObject",
        "CantParseLinkPreviewOptionsJsonObject",
        "CantParseMaskPositionJsonObject",
        "CantParseMediaJsonObject",
        "CantParseMenuButtonJsonObject",
        "CantParseOptionsJsonObject",
        "CantParsePaidMediaJsonObject",
        "CantParsePermissionsJsonObject",
        "CantParsePhotoJsonObject",
        "CantParsePricesJsonObject",
        "CantParseReactionTypesJsonObject",
        "CantParseReplyKeyboardMarkupJsonObject",
        "CantParseReplyParametersJsonObject",
        "CantParseRichMessageJsonObject",
        "CantParseShippingOptionsJsonObject",
        "CantParseStickerJsonObject",
        "CantParseStickersJsonObject",
        "CantParseStoryAreasJsonObject",
        "CantParseStoryContentJsonObject",
        "CantParseSuggestedPostParametersJsonObject",
        "CantParseSuggestedTipAmountsJsonObject",
        "FailedToParseInputPollMedia",
    ],
    "10b": [  # request parsing: an item of an array or an object that is not valid (DEC-187, DEC-189)
        "CantParseBotCommand",
        "CantParseBotCommandScope",
        "CantParseChatAdministratorRights",
        "CantParseChatPermissions",
        "CantParseEmojiList",
        "CantParseInlineKeyboardButton",
        "CantParseInlineQueryResult",
        "CantParseInlineQueryResultsButton",
        "CantParseInputChecklist",
        "CantParseInputMedia",
        "CantParseInputPaidMedia",
        "CantParseInputPollOption",
        "CantParseInputRichBlock",
        "CantParseInputRichMessageMedia",
        "CantParseInputSticker",
        "CantParseInputStoryArea",
        "CantParseLabeledPrice",
        "CantParseMaskPosition",
        "CantParseMenuButton",
        "CantParseMessageEntity",
        "CantParsePassportElementError",
        "CantParsePreparedKeyboardButton",
        "CantParseReactionType",
        "CantParseReplyKeyboardButton",
        "CantParseShippingOption",
        "CantParseSticker",
        "CantParseSuggestedTipAmount",
        "FailedToParsePollOptionMedia",
        "InvalidUserIdSpecified",
        "LoginUrlBotUsernameIsInvalid",
        "StickerNotFound",
    ],
    "10c": [  # request parsing: mistyped parameters, an object, a list, a number or a str of another type
        "BotCommandScopeMustBeObject",
        "ChatAdministratorRightsMustBeObject",
        "ChatIdentifierMustBeValidInteger",
        "CorrectOptionIdentifierMustBeOfTypeNumber",
        "CustomEmojiIdentifierMustBeOfTypeString",
        "EmojiMustBeString",
        "ExpectedInputPollOptionToBeObject",
        "ExpectedObject",
        "FieldKeywordsMustBeArray",
        "FieldQuoteRichTextsMustBeArray",
        "FieldQuoteRichTextsMustNotContainNull",
        "HashMustBeString",
        "InlineButtonMustBeObject",
        "InlineKeyboardButtonMustBeObject",
        "InlineQueryResultMustBeObject",
        "InlineQueryResultsButtonMustBeObject",
        "InputStickerMustBeObject",
        "KeyboardButtonMustBeStringOrObject",
        "KeywordMustBeString",
        "LabeledPriceMustBeObject",
        "MaskPositionMustBeObject",
        "MenuButtonMustBeObject",
        "MessageIdentifierMustBeNumber",
        "ObjectExpectedAsAcceptedGiftTypes",
        "ObjectExpectedAsEphemeralMessageParameters",
        "ObjectExpectedAsInputRichBlockListItem",
        "ObjectExpectedAsInputRichMessageBlock",
        "ObjectExpectedAsLinkPreviewOptions",
        "ObjectExpectedAsPermissions",
        "ObjectExpectedAsProfilePhoto",
        "ObjectExpectedAsReplyMarkup",
        "ObjectExpectedAsReplyParameters",
        "ObjectExpectedAsRichMessage",
        "ObjectExpectedAsStoryContent",
        "ObjectExpectedAsSuggestedPostParameters",
        "ObjectExpectedAsSuggestedPostPrice",
        "RichBlockCaptionMustBeObject",
        "RichBlockTableCellMustBeObject",
        "ShippingOptionMustBeObject",
        "SuggestedTipAmountMustBeOfTypeNumberOrString",
        "UserIdentifierMustBeNumber",
    ],
    "10d": [  # request parsing: missing, empty and invalid values
        "AcceptedGiftTypesArentSpecified",
        "ChatIdentifierIsEmpty",
        "EmojiListMustBeNonEmpty",
        "EmptyChatIdSpecified",
        "InputMessageContentIsNotSpecified",
        "InvalidBackgroundColorSpecified",
        "InvalidChatIdSpecified",
        "InvalidCorrectOptionIdentifierSpecified",
        "InvalidDateTimeFormatSpecified",
        "InvalidHorizontalAlignmentSpecified",
        "InvalidProfilePhotoTypeSpecified",
        "InvalidQueryResultSpecified",
        "InvalidReceiverUserIdSpecified",
        "InvalidRichTextSpecified",
        "InvalidStickerFormatSpecified",
        "InvalidStoryAreaTypeSpecified",
        "InvalidStoryContentTypeSpecified",
        "InvalidSuggestedPostPriceCurrencySpecified",
        "InvalidVerticalAlignmentSpecified",
        "IsUnsupportedForInlineQueryResult",
        "LabeledPriceLabelMustBeNonEmpty",
        "LatitudeIsEmpty",
        "LongitudeIsEmpty",
        "MenuButtonHasUnsupportedType",
        "MessageIdentifierIsNotSpecified",
        "MessageIdentifiersAreNotSpecified",
        "ParameterCurrencyIsRequired",
        "ParameterCustomEmojiIdsIsRequired",
        "ParameterDescriptionIsRequired",
        "ParameterErrorMessageIsRequired",
        "ParameterFirstNameIsRequired",
        "ParameterFromChatIdIsRequired",
        "ParameterGameShortNameIsRequired",
        "ParameterHtmlIsRequired",
        "ParameterMethodIsRequired",
        "ParameterPayloadIsRequired",
        "ParameterPhoneNumberIsRequired",
        "ParameterPricesIsRequired",
        "ParameterShippingOptionsIsRequired",
        "ParameterTelegramPaymentChargeIdIsRequired",
        "ParameterTitleIsRequired",
        "ParameterWebAppUrlIsRequired",
        "PhotoIsntSpecified",
        "ResultIsntSpecified",
        "RichMessageMustBeNonEmpty",
        "ShippingOptionIdentifierMustBeNonEmpty",
        "ShippingOptionTitleMustBeNonEmpty",
        "StickerIsNotSpecified",
        "StoryContentIsntSpecified",
        "UnexpectedMediaType",
        "UnsupportedCallbackQueryModeSpecified",
        "UnsupportedParseMode",
        "UnsupportedPollTypeSpecified",
        "UnsupportedRichTextType",
        "UnsupportedStickerTypeSpecified",
        "UnsupportedTypeSpecified",
        "UserIdentifiersAreNotSpecified",
    ],
    "10e": [  # request parsing: the rest (uploads, encodings, field combinations, limits, chat types)
        "AnimatedStickerMustBeUploadedAsInputFile",
        "BotUsernameMustBeEmptyForLoginUrlButtonsInRich",
        "ExpectedUnicodeEmoji",
        "FieldReceiverUserIdOrCallbackQueryIdMustBe",
        "HashIsntValidBase64EncodedString",
        "InlineQueryResultsButtonMustHaveExactlyOneOptional",
        "InputInvoiceMessageContentPayloadMustBeEncodedIn",
        "MethodIsAvailableOnlyInGroupsAndSupergroups",
        "MethodIsAvailableOnlyInSupergroupAndChannelChats",
        "OnlyOwnerCanEditTheirCustomTitle",
        "PayloadMustBeEncodedInUtf8",
        "PhotoMustBeUploadedAsFile",
        "PhotoMustBeUploadedAsInputFile",
        "StoryPhotoMustBeUploadedAsFile",
        "StoryVideoMustBeUploadedAsFile",
        "SuggestedPostPriceMustBeDivisibleBy10000000",
        "TerminatedByOtherSetWebhook",
        "TextButtonsAreNotAllowedInInlineKeyboard",
        "TextIsTooLong",
        "ThereAreNoAdministratorsInPrivateChat",
        "ThereIsNoAnimationInRequest",
        "ThereIsNoAudioInRequest",
        "ThereIsNoDocumentInRequest",
        "ThereIsNoLivePhotoInRequest",
        "ThereIsNoPhotoInRequest",
        "ThereIsNoStickerFileInRequest",
        "ThereIsNoStickerInRequest",
        "ThereIsNoVideoInRequest",
        "ThereIsNoVideoNoteInRequest",
        "ThereIsNoVoiceInRequest",
        "TooManyEmojiSpecified",
        "TooManyItemsSpecified",
        "TooManyMessageIdentifiersSpecified",
        "TooManyUserIdentifiersSpecified",
        "UserIsNotAdministrator",
        "VideoStickerMustBeUploadedAsInputFile",
        "WrongParameterActionInRequest",
        "WrongPointSpecifiedInMaskPosition",
        "WrongSourceSpecified",
        "WrongTelegramPassportElementTypeSpecified",
    ],
    "10f": [  # request parsing: a list that is no JSON array, a number that is no integer
        "CantParseMaxTipAmountAsNumber",
        "CantParseMessageIdentifierAsNumber",
        "CantParseSuggestedTipAmountAsNumber",
        "CantParseUserIdentifierAsNumber",
        "ExpectedArrayOfBotCommand",
        "ExpectedArrayOfCorrectOptionIdentifiers",
        "ExpectedArrayOfCustomEmojiIdentifiers",
        "ExpectedArrayOfInlineKeyboardButton",
        "ExpectedArrayOfInlineQueryResult",
        "ExpectedArrayOfInputChecklistTask",
        "ExpectedArrayOfInputMedia",
        "ExpectedArrayOfInputPaidMedia",
        "ExpectedArrayOfInputPollOption",
        "ExpectedArrayOfInputRichBlock",
        "ExpectedArrayOfInputRichBlockListItem",
        "ExpectedArrayOfInputRichMessageMedia",
        "ExpectedArrayOfInputSticker",
        "ExpectedArrayOfInputStoryArea",
        "ExpectedArrayOfKeyboardButton",
        "ExpectedArrayOfLabeledPrice",
        "ExpectedArrayOfMessageIdentifiers",
        "ExpectedArrayOfPageBlockTableCell",
        "ExpectedArrayOfPassportElementError",
        "ExpectedArrayOfReactionType",
        "ExpectedArrayOfRichMessageButton",
        "ExpectedArrayOfShippingOption",
        "ExpectedArrayOfString",
        "ExpectedArrayOfSuggestedTipAmount",
        "ExpectedArrayOfUserIdentifiers",
    ],
    "10g": [  # request parsing: the field names the extractor read from Client.h's defaults or a caller's parameter
        "CantParseMessageIdsJsonObject",
        "ParameterChecklistIsRequired",
        "ParameterExtendedMediaIsRequired",
        "ParameterMediaIsRequired",
        "ParameterPaidMediaIsRequired",
    ],
}
CATALOGUE_HINTS = {error.name: error for error in OVERRIDES.errors if error.entry and not error.inside}
# hinted entries with no class of their own: sent only inside another wrapper's text (DEC-192)
INSIDE_HINTS = {error.entry: error for error in OVERRIDES.errors if error.inside}
ENTRIES = {(entry.error_code, entry.pattern): entry for entry in CATALOGUE}
BATCH_ROWS = [(batch, name) for batch, names in HINT_BATCHES.items() for name in names]
# Generic advice that tells the developer nothing about this error: a hint never consists of it.
STOCK_PHRASES = (
    "check the parameters",
    "check your request",
    "see the documentation",
    "read the docs",
    "try again later",
    "something went wrong",
    "an error occurred",
    "invalid request",
    "bad request",
    "unknown error",
)


def test_every_catalogue_hint_is_in_a_batch() -> None:
    assert sorted(CATALOGUE_HINTS) == sorted(name for _, name in BATCH_ROWS)
    assert len(HINT_BATCHES["1a"]) == len(set(HINT_BATCHES["1a"])) == 59
    assert len(HINT_BATCHES["1b"]) == len(set(HINT_BATCHES["1b"])) == 29
    assert len(HINT_BATCHES["1c"]) == len(set(HINT_BATCHES["1c"])) == 57
    assert HINT_BATCHES["1d"] == ["MessageCantBeCopied"]
    assert len(HINT_BATCHES["2a"]) == len(set(HINT_BATCHES["2a"])) == 51
    assert len(HINT_BATCHES["2b"]) == len(set(HINT_BATCHES["2b"])) == 41
    assert len(HINT_BATCHES["2c"]) == len(set(HINT_BATCHES["2c"])) == 43
    assert len(HINT_BATCHES["3a"]) == len(set(HINT_BATCHES["3a"])) == 53
    assert len(HINT_BATCHES["3b"]) == len(set(HINT_BATCHES["3b"])) == 44
    assert len(HINT_BATCHES["3c"]) == len(set(HINT_BATCHES["3c"])) == 40
    assert len(HINT_BATCHES["3d"]) == len(set(HINT_BATCHES["3d"])) == 23
    assert len(HINT_BATCHES["5"]) == len(set(HINT_BATCHES["5"])) == 39
    assert len(HINT_BATCHES["6"]) == len(set(HINT_BATCHES["6"])) == 38
    assert len(HINT_BATCHES["7a"]) == len(set(HINT_BATCHES["7a"])) == 33
    assert len(HINT_BATCHES["7b"]) == len(set(HINT_BATCHES["7b"])) == 32
    assert len(HINT_BATCHES["8"]) == len(set(HINT_BATCHES["8"])) == 52
    assert len(HINT_BATCHES["9a"]) == len(set(HINT_BATCHES["9a"])) == 30
    assert len(HINT_BATCHES["9b"]) == len(set(HINT_BATCHES["9b"])) == 36
    assert len(HINT_BATCHES["10a"]) == len(set(HINT_BATCHES["10a"])) == 41
    assert len(HINT_BATCHES["10b"]) == len(set(HINT_BATCHES["10b"])) == 31
    assert len(HINT_BATCHES["10c"]) == len(set(HINT_BATCHES["10c"])) == 41
    assert len(HINT_BATCHES["10d"]) == len(set(HINT_BATCHES["10d"])) == 57
    assert len(HINT_BATCHES["10e"]) == len(set(HINT_BATCHES["10e"])) == 40
    assert len(HINT_BATCHES["10f"]) == len(set(HINT_BATCHES["10f"])) == 29
    assert len(HINT_BATCHES["10g"]) == len(set(HINT_BATCHES["10g"])) == 5
    assert {entry: hint.inside for entry, hint in INSIDE_HINTS.items()} == {  # and 5 of batch 10b without a class
        "can't parse inputchecklisttask": "CantParseInputChecklist",
        "can't parse inputrichblocklistitem": "CantParseInputRichBlock",
        "can't parse pageblocktablecell": "CantParseInputRichBlock",
        "can't parse richmessagebutton": "CantParseInputRichBlock",
        "can't parse shipping option prices": "CantParseShippingOption",
    }


@pytest.mark.parametrize(("batch", "name"), BATCH_ROWS, ids=[f"{batch}-{name}" for batch, name in BATCH_ROWS])
def test_a_hinted_entry_raises_its_class_on_every_source_text(batch: str, name: str) -> None:
    hint = CATALOGUE_HINTS[name]
    entry = ENTRIES[(hint.error_code, hint.entry)]
    stage = batch.rstrip("abcdefgh")
    if stage == "1":
        assert entry.area == "messages"
    if stage == "2":
        assert entry.area == "media and files"
    if stage == "3":
        assert entry.area in ("chats and members", "forum topics")
    if stage == "5":
        assert entry.area == "payments and stars"
    if stage == "6":
        assert entry.area == "stickers"
    if stage == "7":
        assert entry.area == "inline, callbacks and web apps"
    if stage == "8":
        assert entry.area == "business, gifts and stories"
    if stage == "9":
        assert entry.area == "bot settings, webhooks and misc"
    if stage == "10":
        # batch 10b nests an entry of another area a bot gets only inside its wrapper; "invalid user_id specified" is
        # of request parsing since get_user_id's source counts (batch 10g)
        assert entry.area == "request parsing" or name == "StickerNotFound"
    cls = getattr(e, name)
    assert cls.hint == hint.hint
    assert cls.__bases__ == (getattr(e, hint.parent) if hint.parent else e.ERROR_CLASSES[hint.error_code],)
    # a wrapper from the catalogue matches its pattern followed by ": " (DEC-189)
    rows = {pattern for code, pattern, named in e.NAMED_ERRORS if code == hint.error_code and named is cls}
    assert hint.entry in rows or f"{hint.entry}: " in rows
    for text in entry.texts:
        error = e.error_for(entry.error_code, text)
        assert type(error) is cls
        assert str(error) == f"{text} (error_code {entry.error_code}). {hint.hint}"


NESTED = [name for _, name in BATCH_ROWS if CATALOGUE_HINTS[name].parent == "CantParseEntities"]


@pytest.mark.parametrize("name", NESTED)
def test_a_parse_mode_error_is_raised_inside_cant_parse_entities(name: str) -> None:
    """td's parser texts reach a bot as "Can't parse entities: <text>" (SynchronousRequests.cpp:203, DEC-187)."""
    hint = CATALOGUE_HINTS[name]
    assert hint.parent == "CantParseEntities"
    cls = getattr(e, name)
    for text in ENTRIES[(hint.error_code, hint.entry)].texts:
        inner = text.removeprefix("Bad Request: ")
        description = f"Bad Request: can't parse entities: {inner[0].upper()}{inner[1:]}"
        error = e.error_for(400, description)
        assert type(error) is cls
        assert isinstance(error, e.CantParseEntities)
        assert str(error) == f"{description} (error_code 400). {hint.hint}"


def test_an_unknown_parse_mode_error_stays_cant_parse_entities() -> None:
    assert len(NESTED) == 19
    for description in (
        "Bad Request: can't parse entities: something unknown",
        "Bad Request: can't parse entities: Wrong Markdown version specified",
        "Bad Request: can't parse entities: Invalid price for paid messages specified",  # a class not nested under it
    ):
        assert type(e.error_for(400, description)) is e.CantParseEntities


def test_a_file_url_error_is_a_wrapper_of_the_url_parser_texts() -> None:
    """td's FileManager sends a str that is no file_id and fails to parse as a URL as "Invalid file HTTP URL specified:
    <parser text>" (DEC-187): the wrapper takes the text, whatever the parser said, and the longer patterns of other
    classes inside it never win."""
    for inner in ("Wrong port number specified in the URL", "URL host is empty", "URL must be in UTF-8"):
        error = e.error_for(400, f"Bad Request: invalid file HTTP URL specified: {inner}")
        assert type(error) is e.InvalidFileHttpUrlSpecified
    # but a text a class by hand caught stays its own (DEC-185, DEC-189)
    too_long = e.error_for(400, "Bad Request: invalid file HTTP URL specified: message is too long")
    assert type(too_long) is e.MessageIsTooLong
    assert type(e.error_for(400, "Bad Request: URL must be in UTF-8")) is e.UrlMustBeInUtf8


def test_a_file_id_error_is_a_wrapper_of_the_base64_texts() -> None:
    """td's FileManager sends a str that is no valid base64url as "Wrong remote file identifier specified: <decoder
    text>" (DEC-187); its two texts that start so are nested under it, so one except catches every bad file_id."""
    for inner in ("Wrong string length", "Wrong character in the string", "URL must be in UTF-8"):
        error = e.error_for(400, f"Bad Request: wrong remote file identifier specified: {inner}")
        assert type(error) is e.WrongRemoteFileIdentifierSpecified
    nested = [name for _, name in BATCH_ROWS if CATALOGUE_HINTS[name].parent == "WrongRemoteFileIdentifierSpecified"]
    assert nested == [
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeIt",
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong",
    ]
    for name in nested:
        cls = getattr(e, name)
        assert issubclass(cls, e.WrongRemoteFileIdentifierSpecified)
        # its own pattern is its one row: the wrapper's prefix is not repeated
        assert [pattern for _, pattern, c in e.NAMED_ERRORS if c is cls] == [CATALOGUE_HINTS[name].entry]


def test_a_new_profile_photo_has_its_own_class() -> None:
    """ "New profile photo must be non-empty" was taken by the shorter PhotoMustBeNonEmpty until batch 2b."""
    error = e.error_for(400, "Bad Request: new profile photo must be non-empty")
    assert type(error) is e.NewProfilePhotoMustBeNonEmpty
    assert not isinstance(error, e.PhotoMustBeNonEmpty)
    assert type(e.error_for(400, "Bad Request: photo must be non-empty")) is e.PhotoMustBeNonEmpty


def test_the_member_list_limit_has_its_own_class() -> None:
    """ "Parameter limit must be non-negative" was taken by the shorter LimitMustBeNonNegative until batch 3a, both
    unreleased (DEC-185)."""
    error = e.error_for(400, "Bad Request: parameter limit must be non-negative")
    assert type(error) is e.ParameterLimitMustBeNonNegative
    assert not isinstance(error, e.LimitMustBeNonNegative)
    assert type(e.error_for(400, "Bad Request: limit must be non-negative")) is e.LimitMustBeNonNegative
    assert type(e.error_for(400, "Bad Request: sender_chat_id is empty")) is e.SenderChatIdIsEmpty
    assert type(e.error_for(400, "Bad Request: chat is not in the chat list")) is e.ChatIsNotInChatList


def test_the_shorter_topic_and_chat_texts_keep_their_own_classes() -> None:
    """The longer texts of batch 3b win over the shorter ones they contain; the shipping option text, taken by
    TitleMustBeNonEmpty until batch 10d, has its own class nested under CantParseShippingOption, both unreleased
    (DEC-185); batches 6 and 9b gave the sticker set and game texts their own classes."""
    assert type(e.error_for(400, "Bad Request: the chat is not a forum")) is e.TheChatIsNotAForum
    assert type(e.error_for(400, "Bad Request: chat is not a forum")) is e.ChatIsNotAForum
    assert type(e.error_for(400, "Bad Request: scheduled message can't be pinned")) is e.ScheduledMessageCantBePinned
    assert type(e.error_for(400, "Bad Request: message can't be pinned")) is e.MessageCantBePinned
    assert type(e.error_for(400, "Bad Request: message to pin not found")) is e.MessageToPinNotFound
    assert type(e.error_for(400, "Bad Request: message to unpin not found")) is e.MessageToUnpinNotFound
    assert type(e.error_for(400, "Bad Request: CHAT_NOT_MODIFIED")) is e.ChatNotModified
    assert type(e.error_for(400, "Bad Request: chat description is not modified")) is e.ChatDescriptionIsNotModified
    assert type(e.error_for(400, "Bad Request: sticker set name must be non-empty")) is e.StickerSetNameMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: game short name must be non-empty")) is e.GameShortNameMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: sticker set title must be non-empty")) is e.StickerSetTitleMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: name must be non-empty")) is e.NameMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: title must be non-empty")) is e.TitleMustBeNonEmpty
    shipping = e.error_for(400, "Bad Request: shippingOption title must be non-empty")
    assert type(shipping) is e.ShippingOptionTitleMustBeNonEmpty
    assert not isinstance(shipping, e.TitleMustBeNonEmpty)
    wrapped = e.error_for(400, "Bad Request: Can't parse ShippingOption: ShippingOption title must be non-empty")
    assert type(wrapped) is e.ShippingOptionTitleMustBeNonEmpty
    assert isinstance(wrapped, e.CantParseShippingOption)


def test_the_docs_table_shows_a_hint_as_written() -> None:
    """A hint quoting HTML or Markdown ("<b>", "*", "[x](y)") is no markup in the errors table of the docs (DEC-187)."""
    assert _plain('close <b> & "\\", not *x* or [x](y) | `z`') == (
        'close &lt;b&gt; &amp; "\\\\", not \\*x\\* or [x]\\(y) \\| \\`z\\`'
    )
    table = (ROOT / "docs" / "pages" / "handling-updates.md").read_text(encoding="utf-8")
    assert "send_&lt;media&gt; with a caption" in table  # MessageIsTooLong, a hand-named error
    # The hints of the catalogue are in the errors reference (DEC-188), made safe by its own rendering.
    reference = (ROOT / "docs" / "site" / "reference" / "errors.md").read_text(encoding="utf-8")
    assert "use only b, strong, i, em, u, ins, s, strike, del, span" in reference
    assert 'escape other "&lt;" as &amp;lt;.' in reference


def test_the_docs_errors_section_stays_under_the_cap_with_every_entry_hinted() -> None:
    """The errors table lists the hand-named errors only, one line pointing to the reference for the others, so the
    `## Errors` section stays under DEC-177's cap however many entries get a hint (DEC-188); every entry has its hint
    (DEC-196), so the section as generated is the one checked."""
    from codegen.docs import DOCUMENTS, fill
    from codegen.llms import CAP, _cut, _size  # pyright: ignore[reportPrivateUsage]

    hand = sorted(error.name for error in OVERRIDES.errors if not error.entry)
    for document in ("src/tgforge/AGENTS.md", "docs/pages/handling-updates.md"):
        assert document in DOCUMENTS
        text = fill((ROOT / document).read_text(encoding="utf-8"), document)
        assert not any(f"| `{name}` |" in text for name in CATALOGUE_HINTS)
        assert sorted(re.findall(r"^\| `(\w+)` \| `\w+` \(\d+\) \|", text, flags=re.MULTILINE)) == hand
        assert f"The other {len(CATALOGUE_HINTS)} named errors" in text
        assert "(https://tgforge.riadov.app/reference/errors/)" in text
        section = next(piece for piece in _cut(text) if "<!-- generated: errors -->" in piece)
        assert _size(section) <= CAP


# The UTF-8 errors of fields a bot sends. Not sent by a bot: StateHashMustBeEncodedInUtf8 (content no Bot API method
# builds), VenueProviderMustBeEncodedInUtf8 (set by the Bot API server), TitleMustBeEncodedInUtf8 and
# PerformerMustBeEncodedInUtf8 (tdlib's audio covers, made for user accounts only),
# InvoiceTermsOfServiceUrlMustBeEncodedInUtf8 (sent empty by the Bot API server) and the address fields (a user's order
# info and Telegram Passport data only).
NOT_SENT_UTF8 = {
    "StateHashMustBeEncodedInUtf8",
    "VenueProviderMustBeEncodedInUtf8",
    "TitleMustBeEncodedInUtf8",
    "PerformerMustBeEncodedInUtf8",
    "InvoiceTermsOfServiceUrlMustBeEncodedInUtf8",
    "CountryCodeMustBeEncodedInUtf8",
    "StateMustBeEncodedInUtf8",
    "CityMustBeEncodedInUtf8",
    "StreetLineMustBeEncodedInUtf8",
    "PostalCodeMustBeEncodedInUtf8",
}
UTF8_HINTS = [
    name
    for name, hint in CATALOGUE_HINTS.items()
    if hint.entry.endswith("must be encoded in utf-8") and name not in NOT_SENT_UTF8
]


@pytest.mark.parametrize("photo", [None, InputFile(b"x", filename="x.jpg")], ids=["json", "multipart"])
def test_a_str_that_is_not_utf8_never_reaches_the_server(photo: InputFile | None) -> None:
    """The "… must be encoded in UTF-8" hints say tgforge sends only valid UTF-8: a lone surrogate fails locally with
    ``UnicodeEncodeError``, in a JSON body and in a form field, before any request."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        with pytest.raises(UnicodeEncodeError):
            if photo is None:
                bot.send_message(1, "a\udc80b", parse_mode="HTML")
            else:
                bot.send_photo(1, photo, caption="a\udc80b", parse_mode="HTML")
    assert requests == []
    assert len(UTF8_HINTS) == 54
    for name in UTF8_HINTS:
        assert "UnicodeEncodeError" in CATALOGUE_HINTS[name].hint, name
        assert "surrogate" not in CATALOGUE_HINTS[name].hint, name


def test_hints_are_unique_and_specific() -> None:
    hints = [error.hint for error in OVERRIDES.errors]
    assert len(hints) == len(set(hints))
    for hint in hints:
        lower = hint.lower()
        assert not any(lower.strip(" .") == phrase or lower.startswith(phrase) for phrase in STOCK_PHRASES), hint
        assert hint.endswith((".", ")")), hint
        assert len(hint.split()) >= 10, hint


@pytest.mark.parametrize("mock_class", [MockBot, AsyncMockBot])
def test_mock_bot_raises_a_new_error_with_its_hint(mock_class: type[MockBot] | type[AsyncMockBot]) -> None:
    bot = mock_class()
    bot.set_error("send_message", e.CantSendToBots)
    with pytest.raises(e.CantSendToBots, match=re.escape(e.CantSendToBots.hint)) as caught:
        result = bot.send_message(42, "Hi")
        if asyncio.iscoroutine(result):
            asyncio.run(result)
    assert caught.value.error_code == 403


def _async_handler_on_bot() -> None:
    async def start(message: Any) -> None: ...

    Bot(TOKEN).on_message()(start)


def _plain_handler_on_async_bot() -> None:
    def start(message: Any) -> None: ...

    AsyncBot(TOKEN).on_message()(start)


def _unknown_content() -> None:
    Bot(TOKEN).on_message(content="photos")  # pyright: ignore[reportArgumentType]


def _unknown_filter() -> None:
    # The generated decorators take only their own filters; build_checks guards the internal paths (a Router).
    build_checks(Owner("Bot", False, _not_called, _not_called), "message", {"command": "start"})


def _not_called(*args: object) -> frozenset[str]:
    raise AssertionError


def _long_data_filter() -> None:
    Bot(TOKEN).on_callback_query(data="x" * 65)


def _long_button_data() -> None:
    button("Buy", data="x" * 65)


def _split_markdown() -> None:
    MockBot().send_message(42, "*hi*", parse_mode="MarkdownV2", split=True)


def _camel_case_method() -> None:
    Bot(TOKEN).sendMessage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


def _shortcut_typo() -> None:
    Bot(TOKEN).reply  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


def _async_camel_case_method() -> None:
    AsyncMockBot().answerCallbackQuery  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


MISTAKES: list[tuple[Callable[[], None], type[Exception], str]] = [
    (_async_handler_on_bot, TypeError, "make it a plain def or use AsyncBot"),
    (_plain_handler_on_async_bot, TypeError, "make it an async def or use Bot"),
    (_unknown_content, ValueError, "did you mean content='photo'?"),
    (_unknown_filter, TypeError, "did you mean commands=?"),
    (_long_data_filter, ValueError, "give buttons short data"),
    (_long_button_data, ValueError, "put a short key into data="),
    (_split_markdown, ValueError, "use parse_mode='HTML'"),
    (_camel_case_method, AttributeError, "did you mean bot.send_message?"),
    (_shortcut_typo, AttributeError, "did you mean bot.reply_to?"),
    (_async_camel_case_method, AttributeError, "did you mean bot.answer_callback_query?"),
]


@pytest.mark.parametrize(("mistake", "kind", "fix"), MISTAKES, ids=[row[0].__name__.strip("_") for row in MISTAKES])
def test_common_mistake_names_the_fix(mistake: Callable[[], None], kind: type[Exception], fix: str) -> None:
    with pytest.raises(kind) as caught:
        mistake()
    assert fix in str(caught.value)


def test_unknown_filter_lists_the_filters_it_takes() -> None:
    with pytest.raises(TypeError, match=r"\(its filters: chat_type=, .*func=, throttle=\)$") as caught:
        _unknown_filter()
    assert str(caught.value).startswith("on_message takes no filter command=;")


def test_missing_attribute_without_a_close_name() -> None:
    bot = Bot(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot.xyzzy_quux_plugh  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert str(caught.value) == "'Bot' object has no attribute 'xyzzy_quux_plugh'"


def test_missing_private_attribute_gets_no_guess() -> None:
    bot = Bot(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot._send_mesage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert str(caught.value) == "'Bot' object has no attribute '_send_mesage'"
    assert not hasattr(bot, "__deepcopy__")
    assert getattr(bot, "sendMessage", None) is None


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot, MockBot, AsyncMockBot])
def test_dir_is_unchanged(bot_class: type[Any]) -> None:
    bot = bot_class(TOKEN)
    assert dir(bot) == sorted(object.__dir__(bot))
    public = {name for name in dir(bot) if not name.startswith("_")}
    assert "send_message" in public
    assert "reply_to" in public
    assert not any(re.search("[A-Z]", name) for name in public)
    # existing members are found as before, not through __getattr__
    assert bot.send_message.__name__ == "send_message"


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot, MockBot, AsyncMockBot])
def test_did_you_mean_is_shown_once(bot_class: type[Any]) -> None:
    """tgforge's hint stays in the message and Python 3.12+'s own one is not added to a printed traceback (DEC-171)."""
    bot = bot_class(TOKEN)
    with pytest.raises(AttributeError) as caught:
        bot.send_mesage  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]
    assert "send_message" in str(caught.value)
    printed = "".join(traceback.format_exception(caught.value))
    assert printed.count("send_message") == 1
    assert "Did you mean" not in printed


def test_a_name_with_no_close_member_gets_the_plain_message() -> None:
    with pytest.raises(AttributeError, match=r"^'Bot' object has no attribute 'zzzzzz'$"):
        Bot(TOKEN).zzzzzz  # noqa: B018  # pyright: ignore[reportAttributeAccessIssue]


def test_the_sticker_texts_keep_their_own_classes() -> None:
    """Batch 6: the longer sticker texts win over the shorter ones they contain ("sticker must be non-empty", "wrong
    file type"), and "sticker not found", reached by a bot only inside "Can't parse sticker: …" / "Can't parse
    InputSticker: …", is left to batch 10b with those wrappers (it nests it under CantParseSticker)."""
    assert type(e.error_for(400, "Bad Request: sticker must be non-empty")) is e.StickerMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: old sticker must be non-empty")) is e.OldStickerMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: input sticker must be non-empty")) is e.InputStickerMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: wrong file type")) is e.WrongFileType
    wrong_type = e.error_for(400, "Bad Request: can't upload sticker file: wrong file type")
    assert type(wrong_type) is e.CantUploadStickerFileWrongFileType
    # batch 10b: nested under one wrapper, the other keeps its text (DEC-187: one parent)
    assert type(e.error_for(400, "Bad Request: sticker not found")) is e.StickerNotFound
    assert type(e.error_for(400, "Bad Request: can't parse sticker: sticker not found")) is e.StickerNotFound
    create = e.error_for(400, "Bad Request: can't parse InputSticker: sticker not found")
    assert type(create) is e.CantParseInputSticker


def test_the_inline_mode_texts_keep_their_own_classes() -> None:
    """Batch 7a: "inline keyboard button type must be non-empty" is hinted with the shorter "button type must be
    non-empty" it contains, so neither class narrows the other later; "inline query button Web App …" takes the URL
    check's reason after it; "location must be non-empty" leaves the longer live location text its own class."""
    assert type(e.error_for(400, "Bad Request: button type must be non-empty")) is e.ButtonTypeMustBeNonEmpty
    inline_type = e.error_for(400, "Bad Request: inline keyboard button type must be non-empty")
    assert type(inline_type) is e.InlineKeyboardButtonTypeMustBeNonEmpty
    web_app = (
        "Bad Request: inline query button Web App URL 'http://example.com' is invalid: Only HTTPS links are allowed"
    )
    assert type(e.error_for(400, web_app)) is e.InlineQueryButtonWebApp
    assert type(e.error_for(400, "Bad Request: location must be non-empty")) is e.LocationMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: live location must be non-empty")) is e.LiveLocationMustBeNonEmpty
    edit = e.error_for(400, "Bad Request: message with widget to edit not found")
    assert type(edit) is e.MessageWithWidgetToEditNotFound
    assert not isinstance(edit, e.MessageToEditNotFound)


def test_the_keyboard_button_texts_keep_their_own_classes() -> None:
    """Batch 7b: the keyboard texts all contain a shorter one of the batch ("inline keyboard button …", "keyboard
    button Web App …", "keyboard button text must be non-empty"); each raises its own class, and an inline button's
    invalid url, sent as "Inline keyboard button URL …", still raises the hand-named ButtonUrlInvalid."""
    url = "Bad Request: Inline keyboard button URL 'example' is invalid: Wrong HTTP URL"
    assert type(e.error_for(400, url)) is e.ButtonUrlInvalid
    login = (
        "Bad Request: Inline keyboard button login URL 'http://example.com' is invalid: Only HTTPS links are allowed"
    )
    assert type(e.error_for(400, login)) is e.InlineKeyboardButtonLogin
    inline_web_app = "Bad Request: Inline keyboard button Web App URL 'example' is invalid: Wrong HTTP URL"
    assert type(e.error_for(400, inline_web_app)) is e.InlineKeyboardButtonWebApp
    web_app = "Bad Request: Keyboard button Web App URL 'example' is invalid: Wrong HTTP URL"
    assert type(e.error_for(400, web_app)) is e.KeyboardButtonWebApp
    inline_text = e.error_for(400, "Bad Request: Inline keyboard button text must be non-empty")
    assert type(inline_text) is e.InlineKeyboardButtonTextMustBeNonEmpty
    assert (
        type(e.error_for(400, "Bad Request: Keyboard button text must be non-empty"))
        is e.KeyboardButtonTextMustBeNonEmpty
    )
    channel = (
        "Bad Request: Can't use switch_inline_query_current_chat button in a channel chat, because users will not be "
        "able to use the button without knowing bot's username"
    )
    assert type(e.error_for(400, channel)) is e.ButtonInChannelChat
    # batch 10b nested it under the scope's wrapper; a plain class since every user_id method sends it bare (DEC-195)
    scope = e.error_for(400, "Bad Request: Can't parse BotCommandScope: Invalid user_id specified")
    assert type(scope) is e.CantParseBotCommandScope
    assert not issubclass(e.InvalidUserIdSpecified, e.CantParseBotCommandScope)


def test_the_business_and_story_texts_keep_their_own_classes() -> None:
    """Batch 8: "wrong message identifier specified" (business messages, game high scores) raises its own class, no
    longer the shorter "wrong message identifier" of batch 3a; the story and gift texts that contain another one of the
    batch ("invalid amount of Telegram Stars …", "story … not found", "can't access the story …") raise their own.
    Batch 10b nests the login URL text under CantParseInlineKeyboardButton: UsernameIsInvalid no longer takes it."""
    specified = e.error_for(400, "Bad Request: Wrong message identifier specified")
    assert type(specified) is e.WrongMessageIdentifierSpecified
    assert not isinstance(specified, e.WrongMessageIdentifier)
    assert type(e.error_for(400, "Bad Request: Wrong message identifier")) is e.WrongMessageIdentifier
    stars = e.error_for(400, "Bad Request: Invalid amount of Telegram Stars to transfer specified")
    assert type(stars) is e.InvalidAmountOfTelegramStarsToTransferSpecified
    assert type(e.error_for(400, "Bad Request: Story to repost not found")) is e.StoryToRepostNotFound
    assert type(e.error_for(400, "Bad Request: Story not found")) is e.StoryNotFound
    repost = e.error_for(400, "Bad Request: Can't access the story to repost")
    assert type(repost) is e.CantAccessStoryToRepost
    assert type(e.error_for(400, "Bad Request: Can't access the story")) is e.CantAccessStory
    login = "Bad Request: Can't parse InlineKeyboardButton: LoginUrl bot username is invalid"
    assert type(e.error_for(400, login)) is e.LoginUrlBotUsernameIsInvalid
    assert type(e.error_for(400, "Bad Request: Username is invalid")) is e.UsernameIsInvalid


def test_the_bot_settings_texts_keep_their_own_classes() -> None:
    """Batch 9a: the menu button texts raise their own classes, no longer the shorter "text must be encoded in UTF-8" /
    "text must be non-empty" of batch 1a, both unreleased (DEC-185); those texts keep theirs, and the command texts
    that differ by "description" raise their own."""
    utf8 = e.error_for(400, "Bad Request: Menu button text must be encoded in UTF-8")
    assert type(utf8) is e.MenuButtonTextMustBeEncodedInUtf8
    assert not isinstance(utf8, e.TextMustBeEncodedInUtf8)
    empty = e.error_for(400, "Bad Request: Menu button text must be non-empty")
    assert type(empty) is e.MenuButtonTextMustBeNonEmpty
    assert not isinstance(empty, e.TextMustBeNonEmpty)
    assert type(e.error_for(400, "Bad Request: Text must be encoded in UTF-8")) is e.TextMustBeEncodedInUtf8
    assert type(e.error_for(400, "Bad Request: Text must be non-empty")) is e.TextMustBeNonEmpty
    web_app = "Bad Request: Menu button Web App URL 'http://example.com' is invalid: Only HTTPS links are allowed"
    assert type(e.error_for(400, web_app)) is e.MenuButtonWebAppError
    assert type(e.error_for(400, "Bad Request: Command must be non-empty")) is e.CommandMustBeNonEmpty
    description = e.error_for(400, "Bad Request: Command description must be non-empty")
    assert type(description) is e.CommandDescriptionMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: Command length must not exceed 32")) is e.CommandLengthMustNotExceed
    conflict = e.error_for(409, "Conflict: terminated by setWebhook request")
    assert type(conflict) is e.TerminatedBySetWebhookRequest
    assert not isinstance(conflict, e.TerminatedByOtherGetUpdates)


def test_the_game_and_rich_block_texts_keep_their_own_classes() -> None:
    """Batch 9b: "game short name must be non-empty" raises its own class, no longer the shorter "name must be
    non-empty" of batch 3b, both unreleased (DEC-185); the date format of a <tg-time> tag is nested under
    CantParseEntities (DEC-187); the wrapped "emoji list must be non-empty" texts raise their wrapper since batch 10b,
    no longer "list must be non-empty", and since batch 10d the class nested under "Can't parse emoji list", before
    any release."""
    game = e.error_for(400, "Bad Request: Game short name must be non-empty")
    assert type(game) is e.GameShortNameMustBeNonEmpty
    assert not isinstance(game, e.NameMustBeNonEmpty)
    assert type(e.error_for(400, "Bad Request: Name must be non-empty")) is e.NameMustBeNonEmpty
    date_format = e.error_for(400, "Bad Request: Can't parse entities: Invalid date format used")
    assert type(date_format) is e.InvalidDateFormatUsed
    assert isinstance(date_format, e.CantParseEntities)
    assert type(e.error_for(400, "Bad Request: Invalid date specified")) is e.InvalidDateSpecified
    assert type(e.error_for(400, "Bad Request: List must be non-empty")) is e.ListMustBeNonEmpty
    assert type(e.error_for(400, "Bad Request: Checklist must be non-empty")) is not e.ListMustBeNonEmpty
    list_item = e.error_for(400, "Bad Request: List item must be non-empty")
    assert type(list_item) is e.ListItemMustBeNonEmpty
    emoji = e.error_for(400, "Bad Request: Can't parse emoji list: emoji list must be non-empty")
    assert type(emoji) is e.EmojiListMustBeNonEmpty
    assert isinstance(emoji, e.CantParseEmojiList)
    assert not isinstance(emoji, e.ListMustBeNonEmpty)
    tag = e.error_for(400, "Bad Request: TAG_INVALID")
    assert type(tag) is e.TagInvalid
    assert not isinstance(tag, e.CustomTitleInvalid)


def test_the_json_parameter_texts_keep_their_own_classes() -> None:
    """Batch 10a: the two texts that wrap a reason are wrappers (DEC-187), so a reason inside them never raises another
    class; "failed to parse poll option media" reaches a bot only inside "Can't parse InputPollOption: …" and waits for
    batch 10b, which nests it under that wrapper."""
    results = e.error_for(400, "Bad Request: Can't parse JSON encoded inline query results: Unexpected symbol 'x'")
    assert type(results) is e.CantParseJsonEncodedInlineQueryResults
    web_view = e.error_for(400, "Bad Request: Can't parse JSON encoded web view query results Unexpected string end")
    assert type(web_view) is e.CantParseJsonEncodedWebViewQueryResults
    poll_media = e.error_for(400, 'Bad Request: Failed to parse InputPollMedia: Field "type" must be non-empty')
    assert type(poll_media) is e.FailedToParseInputPollMedia
    poll_json = e.error_for(400, "Bad Request: Can't parse InputPollMedia JSON object")
    assert type(poll_json) is e.CantParseInputPollMediaJsonObject
    sticker = e.error_for(400, "Bad Request: Can't parse sticker JSON object")
    assert type(sticker) is e.CantParseStickerJsonObject
    assert type(e.error_for(400, "Bad Request: Can't parse stickers JSON object")) is e.CantParseStickersJsonObject
    option = "Bad Request: Can't parse InputPollOption: Failed to parse poll option media: media not found"
    assert type(e.error_for(400, option)) is e.FailedToParsePollOptionMedia
    # review round 1: a bare custom emoji id (all digits) parses as a JSON number and gets the other text
    assert "Expected an Array of custom emoji identifiers" in e.CantParseCustomEmojiIdentifiersJsonObject.hint
    assert "is missing" in e.CantParseEmojiListJsonArray.hint  # no empty check before json_decode (Client.cpp:17633)
    message_ids = e.error_for(400, "Bad Request: Can't parse message_ids JSON object")
    assert type(message_ids) is e.CantParseMessageIdsJsonObject  # the field name is Client.h's default (batch 10g)


def test_the_default_and_passed_through_field_names_have_their_own_classes() -> None:
    """Batch 10g: the texts whose field name is a default argument of Client.h ("Can't parse message_ids JSON object",
    get_user_id's "Invalid user_id specified") or passed on from a caller's parameter ('Parameter "media" is
    required') read a method's own parameter, so they are plain classes (DEC-195); "Invalid user_id specified" is no
    longer nested under CantParseBotCommandScope, whose text still wins when it wraps it (DEC-187)."""
    for text, cls in (
        ("Can't parse message_ids JSON object", e.CantParseMessageIdsJsonObject),
        ('Parameter "checklist" is required', e.ParameterChecklistIsRequired),
        ('Parameter "media" is required', e.ParameterMediaIsRequired),
        ('Parameter "paid_media" is required', e.ParameterPaidMediaIsRequired),
        ('Parameter "extended_media" is required', e.ParameterExtendedMediaIsRequired),
        ("Invalid user_id specified", e.InvalidUserIdSpecified),
    ):
        error = e.error_for(400, f"Bad Request: {text}")
        assert type(error) is cls, text
        assert cls.__bases__ == (e.BadRequest,), text
    assert {CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10g"]} == {""}
    assert not CATALOGUE_HINTS["InvalidUserIdSpecified"].parent
    assert "ban_chat_member" in e.InvalidUserIdSpecified.hint
    assert "raises CantParseBotCommandScope" in e.InvalidUserIdSpecified.hint
    assert "InvalidUserIdSpecified" not in e.CantParseBotCommandScope.hint
    for name in ("ParameterPaidMediaIsRequired", "ParameterExtendedMediaIsRequired"):
        assert getattr(e, name).hint.startswith("The Bot API server never returns this")


def _form_field(request: httpx.Request, name: str) -> bytes | None:
    match = re.search(rb'name="' + name.encode() + rb'"\r\n\r\n(.*?)\r\n--', request.content, re.S)
    return match.group(1) if match else None


@pytest.mark.parametrize("photo", [None, InputFile(b"x", filename="x.jpg")], ids=["json", "multipart"])
def test_a_json_parameter_is_json_from_a_type_and_a_str_as_it_is(photo: InputFile | None) -> None:
    """The batch 10a hints say tgforge encodes its types as valid JSON but sends a str as it is (so only a str that is
    no JSON text gets "Can't parse … JSON object"), and that an InputFile passed as sticker itself is a file part,
    leaving the sticker parameter empty."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        files = {} if photo is None else {"photo": photo}
        method = "sendMessage" if photo is None else "sendPhoto"
        bot.call(method, chat_id=1, text="a", reply_parameters=ReplyParameters(message_id=5), **files)
        bot.call(method, chat_id=1, text="a", reply_parameters="5,", **files)
        bot.call("addStickerToSet", user_id=1, name="s", sticker=InputFile(b"x", filename="x.webp"))
    typed, raw, sticker = requests
    if photo is None:
        assert msgspec.json.decode(typed.content)["reply_parameters"] == {"message_id": 5}
        assert msgspec.json.decode(raw.content)["reply_parameters"] == "5,"  # the server reads the str's content
    else:
        assert _form_field(typed, "reply_parameters") == b'{"message_id":5}'
        assert _form_field(raw, "reply_parameters") == b"5,"
    assert b'name="sticker"; filename="x.webp"' in sticker.content
    assert b'name="sticker"\r\n' not in sticker.content


def test_the_request_item_texts_keep_their_own_classes() -> None:
    """Batch 10b: the 32 "Can't parse <X>: …" wrappers match their text and ": " (DEC-189), so the "… JSON object"
    texts of batch 10a that start with the same words keep their classes; an item wrapper inside another wrapper's text
    raises the outer one (DEC-191); a text a class by hand caught inside one keeps that class."""
    for text, cls in (
        ("Can't parse sticker JSON object", e.CantParseStickerJsonObject),
        ("Can't parse stickers JSON object", e.CantParseStickersJsonObject),
        ("Can't parse BotCommandScope JSON object", e.CantParseBotCommandScopeJsonObject),
        ("Can't parse keyboard button JSON object", e.CantParseKeyboardButtonJsonObject),
        # batch 10d gives the format a plain class (DEC-195): wrapped, it raises the wrapper
        ("Can't parse sticker: Invalid sticker format specified", e.CantParseSticker),
        ("Can't parse InputSticker: emoji list must be non-empty", e.CantParseInputSticker),
        ("Can't parse BotCommandScope: Unsupported type specified", e.UnsupportedTypeSpecified),
        ("Can't parse BotCommand: Can't find field \"description\"", e.CantParseBotCommand),
        (
            "Can't parse keyboard button: KeyboardButton must be a String or an Object",
            e.CantParsePreparedKeyboardButton,
        ),
        # batch 10c nests the mistyped item's text under the wrapper (a subclass, still caught by the wrapper's except)
        (
            "Can't parse KeyboardButton: KeyboardButton must be a String or an Object",
            e.KeyboardButtonMustBeStringOrObject,
        ),
        (
            "Can't parse InputChecklist: Can't parse InputChecklistTask: Can't find field \"id\"",
            e.CantParseInputChecklist,
        ),
        ("Can't parse ShippingOption: ShippingOption title must be non-empty", e.ShippingOptionTitleMustBeNonEmpty),
        (
            "Can't parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: LabeledPrice "
            "label must be non-empty",
            e.CantParseShippingOption,
        ),
        (  # nested under it since batch 10f
            "Can't parse suggested tip amount: Can't parse suggested tip amount as Number",
            e.CantParseSuggestedTipAmountAsNumber,
        ),
        ("Can't parse InlineQueryResult: Message text is empty", e.MessageTextIsEmpty),
        ("Can't parse InputPollOption: Expected InputPollOption to be an Object", e.ExpectedInputPollOptionToBeObject),
    ):
        assert type(e.error_for(400, f"Bad Request: {text}")) is cls, text
    caption = e.error_for(
        400, "Bad Request: Can't parse InputMedia: Can't parse entities: Can't find end of the entity"
    )
    assert isinstance(caption, e.CantParseEntities)
    for text in ("Can't parse ReactionType: Invalid reaction type specified", "Invalid reaction type specified"):
        reaction = e.error_for(400, f"Bad Request: {text}")
        assert type(reaction) is e.InvalidReactionTypeSpecified, text
        assert isinstance(reaction, e.CantParseReactionType)
    nested = {name: CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10b"] if CATALOGUE_HINTS[name].parent}
    assert nested == {
        "FailedToParsePollOptionMedia": "CantParseInputPollOption",
        "LoginUrlBotUsernameIsInvalid": "CantParseInlineKeyboardButton",
        "StickerNotFound": "CantParseSticker",
    }


def test_the_mistyped_parameter_texts_keep_their_own_classes() -> None:
    """Batch 10c: a mistyped item's text is nested under the wrapper it is sent inside (DEC-187), and takes it also
    behind an inner wrapper's text (DEC-194), unless another wrapper's text comes first (DEC-191); a text sent bare too
    raises its class bare."""
    for text, cls in (
        ("BotCommandScope must be an Object", e.BotCommandScopeMustBeObject),
        ("Can't parse BotCommandScope: BotCommandScope must be an Object", e.BotCommandScopeMustBeObject),
        ("Can't parse BotCommand: expected an Object", e.ExpectedObject),
        ("Can't parse MessageEntity: expected an Object", e.CantParseMessageEntity),
        ("Can't parse PassportElementError: expected an Object", e.CantParsePassportElementError),
        ("Can't parse ReactionType: expected an Object", e.CantParseReactionType),
        ("Can't parse InputMedia: expected an Object", e.CantParseInputMedia),
        (
            "Can't parse InputPollOption: Failed to parse poll option media: expected an Object",
            e.FailedToParsePollOptionMedia,
        ),
        ("Can't parse PassportElementError: hash must be a string", e.HashMustBeString),
        ("Can't parse emoji list: emoji must be a string", e.EmojiMustBeString),
        ("Can't parse sticker: emoji must be a string", e.CantParseSticker),
        ("Can't parse InputSticker: emoji must be a string", e.CantParseInputSticker),
        ("keyword must be a string", e.KeywordMustBeString),
        ("Can't parse sticker: keyword must be a string", e.KeywordMustBeString),
        ("Can't parse InputSticker: keyword must be a string", e.CantParseInputSticker),
        ("Can't parse sticker: InputSticker must be an Object", e.InputStickerMustBeObject),
        ("Can't parse InputSticker: InputSticker must be an Object", e.CantParseInputSticker),
        ("Can't parse mask position: MaskPosition must be an Object", e.MaskPositionMustBeObject),
        ("Can't parse sticker: MaskPosition must be an Object", e.CantParseSticker),
        (
            "Can't parse ChatAdministratorRights: ChatAdministratorRights must be an Object",
            e.ChatAdministratorRightsMustBeObject,
        ),
        ("Can't parse KeyboardButton: ChatAdministratorRights must be an Object", e.CantParseReplyKeyboardButton),
        ("Can't parse keyboard button: ChatAdministratorRights must be an Object", e.CantParsePreparedKeyboardButton),
        (
            "Can't parse keyboard button: KeyboardButton must be a String or an Object",
            e.CantParsePreparedKeyboardButton,
        ),
        (
            "Can't parse InlineKeyboardButton: InlineKeyboardButton must be an Object",
            e.InlineKeyboardButtonMustBeObject,
        ),
        ("Inline query result must be an object", e.InlineQueryResultMustBeObject),
        ("Can't parse InlineQueryResult: Inline query result must be an object", e.InlineQueryResultMustBeObject),
        (
            "Can't parse inline query results button: InlineQueryResultsButton must be an Object",
            e.InlineQueryResultsButtonMustBeObject,
        ),
        ("Can't parse menu button: MenuButton must be an Object", e.MenuButtonMustBeObject),
        ("Can't parse LabeledPrice: LabeledPrice must be an Object", e.LabeledPriceMustBeObject),
        ("Can't parse ShippingOption: ShippingOption must be an Object", e.ShippingOptionMustBeObject),
        (
            "Can't parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: LabeledPrice "
            "must be an Object",
            e.CantParseShippingOption,
        ),
        (
            "Can't parse suggested tip amount: Suggested tip amount must be of type Number or String",
            e.SuggestedTipAmountMustBeOfTypeNumberOrString,
        ),
        ("InlineButton must be an Object", e.InlineButtonMustBeObject),  # quote_rich_texts of reply_parameters
        ("Can't parse InputRichBlock: InlineButton must be an Object", e.InlineButtonMustBeObject),
        # behind an inner wrapper's text: the class nested under the outermost wrapper still takes it (DEC-194)
        (
            "Can't parse InputRichBlock: Can't parse RichMessageButton: InlineButton must be an Object",
            e.InlineButtonMustBeObject,
        ),
        (
            "Can't parse InputRichBlock: Can't parse PageBlockTableCell: RichBlockTableCell must be an object",
            e.RichBlockTableCellMustBeObject,
        ),
        (
            "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Object expected as InputRichBlockListItem",
            e.ObjectExpectedAsInputRichBlockListItem,
        ),
        ("Can't parse InputRichBlock: RichBlockCaption must be an object", e.RichBlockCaptionMustBeObject),
        (
            "Can't parse InputRichBlock: Object expected as InputRichMessageBlock",
            e.ObjectExpectedAsInputRichMessageBlock,
        ),
        (
            "Can't parse InlineQueryResult: Can't parse InputRichBlock: Can't parse PageBlockTableCell: "
            "RichBlockTableCell must be an object",
            e.CantParseInlineQueryResult,
        ),
        ("Object expected as reply parameters", e.ObjectExpectedAsReplyParameters),
        ('Field "quote_rich_texts" must not contain null', e.FieldQuoteRichTextsMustNotContainNull),
        ("chat identifier must be a valid Integer", e.ChatIdentifierMustBeValidInteger),
    ):
        assert type(e.error_for(400, f"Bad Request: {text}")) is cls, text
    nested = {name: CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10c"] if CATALOGUE_HINTS[name].parent}
    assert len(nested) == 22
    assert nested["ExpectedObject"] == "CantParseBotCommand"  # the wrapper of its first source (Client.cpp:11961)
    assert "never returns it" in e.ObjectExpectedAsSuggestedPostPrice.hint


def test_a_mistyped_list_item_is_sent_as_its_python_type() -> None:
    """The batch 10c hints say the Bot API server takes custom_emoji_ids only as JSON strings and correct_option_ids
    only as JSON numbers, which tgforge sends for list[str] and list[int], and that a None item of quote_rich_texts
    arrives as JSON null."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        bot.call("getCustomEmojiStickers", custom_emoji_ids=["5368324170671202286"])
        bot.call("getCustomEmojiStickers", custom_emoji_ids=[5368324170671202286])
        bot.call("sendPoll", chat_id=1, question="q", options=["a", "b"], type="quiz", correct_option_ids=[0])
        with_null = ReplyParameters(message_id=5, quote_rich_texts=[None])  # pyright: ignore[reportArgumentType]
        bot.call("sendMessage", chat_id=1, text="a", reply_parameters=with_null)
    as_str, as_int, poll, quote = (msgspec.json.decode(request.content) for request in requests)
    assert as_str["custom_emoji_ids"] == ["5368324170671202286"]
    assert as_int["custom_emoji_ids"] == [5368324170671202286]  # a JSON number: "must be of type String"
    assert poll["correct_option_ids"] == [0]
    assert quote["reply_parameters"]["quote_rich_texts"] == [None]  # JSON null: "must not contain null"


def test_the_missing_and_invalid_value_texts_keep_their_own_classes() -> None:
    """Batch 10d: a reason a wrapper sends is nested under the wrapper of the function that raises it, else under the
    first wrapper in Client.cpp (DEC-189, DEC-194), and raises it also sent alone; inside another wrapper's text the
    outermost one wins (DEC-191); a reason read from the method's own parameter ("Unsupported parse_mode", the format of
    upload_sticker_file) or sent bare by a path no wrapper names (a RichTextDateTime of quote_rich_texts) is a plain
    class (DEC-195)."""
    for text, cls in (
        ("Can't parse emoji list: emoji list must be non-empty", e.EmojiListMustBeNonEmpty),
        ("Can't parse sticker: emoji list must be non-empty", e.CantParseSticker),
        ("Can't parse InputSticker: emoji list must be non-empty", e.CantParseInputSticker),
        ("Can't parse BotCommandScope: Empty chat_id specified", e.EmptyChatIdSpecified),
        ("Can't parse BotCommandScope: Unsupported type specified", e.UnsupportedTypeSpecified),
        ("Can't parse MessageEntity: Unsupported type specified", e.CantParseMessageEntity),
        ("Invalid sticker format specified", e.InvalidStickerFormatSpecified),  # upload_sticker_file
        ("Can't parse sticker: Invalid sticker format specified", e.CantParseSticker),
        ("Can't parse InputSticker: Invalid sticker format specified", e.CantParseInputSticker),
        ("Can't parse LabeledPrice: LabeledPrice label must be non-empty", e.LabeledPriceLabelMustBeNonEmpty),
        (
            "Can't parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: LabeledPrice "
            "label must be non-empty",
            e.CantParseShippingOption,
        ),
        (
            "Can't parse InlineQueryResult: Can't parse LabeledPrice: LabeledPrice label must be non-empty",
            e.CantParseInlineQueryResult,
        ),
        (
            "Can't parse ShippingOption: ShippingOption identifier must be non-empty",
            e.ShippingOptionIdentifierMustBeNonEmpty,
        ),
        ("Can't parse ShippingOption: ShippingOption title must be non-empty", e.ShippingOptionTitleMustBeNonEmpty),
        ("Can't parse menu button: MenuButton has unsupported type", e.MenuButtonHasUnsupportedType),
        ("Can't parse InputStoryArea: invalid background color specified", e.InvalidBackgroundColorSpecified),
        ("Can't parse InputStoryArea: invalid story area type specified", e.InvalidStoryAreaTypeSpecified),
        (
            "Can't parse InputRichBlock: Can't parse PageBlockTableCell: Invalid horizontal alignment specified",
            e.InvalidHorizontalAlignmentSpecified,
        ),
        ("Can't parse InputRichBlock: Invalid horizontal alignment specified", e.InvalidHorizontalAlignmentSpecified),
        (
            "Can't parse InputRichBlock: Can't parse PageBlockTableCell: Invalid vertical alignment specified",
            e.InvalidVerticalAlignmentSpecified,
        ),
        ("Unsupported rich text type", e.UnsupportedRichTextType),  # quote_rich_texts of reply_parameters
        ("Can't parse InputRichBlock: Unsupported rich text type", e.UnsupportedRichTextType),
        ("Invalid rich text specified", e.InvalidRichTextSpecified),
        (
            "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Can't parse InputRichBlock: Invalid rich "
            "text specified",
            e.InvalidRichTextSpecified,
        ),
        ('Can\'t parse InputRichBlock: Unexpected media type "voice" for block "voice_note"', e.UnexpectedMediaType),
        (
            "Can't parse InlineQueryResult: Can't parse InputRichBlock: Invalid vertical alignment specified",
            e.CantParseInlineQueryResult,
        ),
        ('type "foo" is unsupported for the inline query result', e.IsUnsupportedForInlineQueryResult),
        (
            'Can\'t parse InlineQueryResult: type "foo" is unsupported for the inline query result',
            e.IsUnsupportedForInlineQueryResult,
        ),
        ("Input message content is not specified", e.InputMessageContentIsNotSpecified),
        ("Can't parse InlineQueryResult: Input message content is not specified", e.InputMessageContentIsNotSpecified),
        ("Can't parse MessageEntity: Invalid date-time format specified", e.CantParseMessageEntity),
        ("Invalid date-time format specified", e.InvalidDateTimeFormatSpecified),  # a RichTextDateTime of a quote
        (
            "Can't parse InputMedia: Can't parse MessageEntity: Invalid date-time format specified",
            e.CantParseInputMedia,
        ),
        ("Can't parse InputRichBlock: Invalid date-time format specified", e.CantParseInputRichBlock),
        ("Unsupported parse_mode", e.UnsupportedParseMode),
        ("Can't parse InputMedia: Unsupported parse_mode", e.CantParseInputMedia),
        ("Can't parse InputPollOption: Unsupported parse_mode", e.CantParseInputPollOption),
        ("Rich message must be non-empty", e.RichMessageMustBeNonEmpty),
        ("Can't parse InlineQueryResult: Rich message must be non-empty", e.CantParseInlineQueryResult),
        ("chat identifier is empty", e.ChatIdentifierIsEmpty),
        ('Parameter "prices" is required', e.ParameterPricesIsRequired),
    ):
        assert type(e.error_for(400, f"Bad Request: {text}")) is cls, text
    nested = {name: CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10d"] if CATALOGUE_HINTS[name].parent}
    assert len(nested) == 16
    assert nested["UnsupportedTypeSpecified"] == "CantParseBotCommandScope"  # its catalogue source, Client.cpp:11917
    for plain in ("UnsupportedParseMode", "InvalidStickerFormatSpecified", "InvalidDateTimeFormatSpecified"):
        assert plain not in nested


def test_a_missing_value_is_left_out_and_an_empty_list_is_sent() -> None:
    """The batch 10d hints say tgforge leaves out a None (the Bot API server then reports the parameter missing), sends
    a list, an empty one too, as JSON (so "parameter … is required" never comes from it, and "… are not specified" only
    from forward_messages or copy_messages, which refuse an empty list, Client.cpp:15097, 15164), and sends
    InputRichMessage() and an empty message_text as they are."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        bot.call("sendInvoice", chat_id=1, title="t", description="d", payload="p", currency="XTR", prices=[])
        bot.call("setManagedBotAccessSettings", user_id=1, is_access_restricted=True, added_user_ids=[])
        bot.call("sendLocation", chat_id=1, latitude=None, longitude=2.5)
        bot.call("sendRichMessage", chat_id=1, rich_message=InputRichMessage())
        bot.call(
            "savePreparedInlineMessage",
            user_id=1,
            result=InlineQueryResultArticle(
                id="1", title="t", input_message_content=InputTextMessageContent(message_text="")
            ),
        )
    invoice, access, location, rich, article = (msgspec.json.decode(request.content) for request in requests)
    assert invoice["prices"] == []
    assert access["added_user_ids"] == []
    assert "latitude" not in location
    assert rich["rich_message"] == {}  # none of blocks, markdown and html: "Rich message must be non-empty"
    assert article["result"]["input_message_content"] == {"message_text": ""}  # "Input message content is not …"


def test_the_upload_limit_and_combination_texts_keep_their_own_classes() -> None:
    """Batch 10e: a reason a wrapper sends is nested under the wrapper of the function that raises it (DEC-189,
    DEC-194), and raises it also sent alone; inside another wrapper's text the outermost one wins (DEC-191); a reason
    also sent bare by a path its wrapper does not name (an inline button's action, read for a RichTextButton of
    quote_rich_texts too) or by a method's own parameter ("Text is too long") is a plain class (DEC-195)."""
    for text, cls in (
        ("Can't parse emoji list: Too many emoji specified", e.TooManyEmojiSpecified),
        ("Can't parse emoji list: Expected a Unicode emoji", e.ExpectedUnicodeEmoji),
        ("Can't parse sticker: too many emoji specified", e.CantParseSticker),
        ("Can't parse InputSticker: expected a Unicode emoji", e.CantParseInputSticker),
        ("Can't parse mask position: Wrong point specified in MaskPosition", e.WrongPointSpecifiedInMaskPosition),
        ("Can't parse sticker: Wrong point specified in MaskPosition", e.CantParseSticker),
        ("Can't parse InputSticker: Wrong point specified in MaskPosition", e.CantParseInputSticker),
        ("Can't parse PassportElementError: wrong source specified", e.WrongSourceSpecified),
        (
            "Can't parse PassportElementError: wrong Telegram Passport element type specified",
            e.WrongTelegramPassportElementTypeSpecified,
        ),
        (
            "Can't parse inline query results button: InlineQueryResultsButton must have exactly one optional field",
            e.InlineQueryResultsButtonMustHaveExactlyOneOptional,
        ),
        (
            "Can't parse InputRichBlock: Can't parse RichMessageButton: Bot username must be empty for login_url "
            "buttons in rich messages",
            e.BotUsernameMustBeEmptyForLoginUrlButtonsInRich,
        ),
        (
            "Can't parse InputRichBlock: Bot username must be empty for login_url buttons in rich messages",
            e.BotUsernameMustBeEmptyForLoginUrlButtonsInRich,
        ),
        # a RichTextButton in quote_rich_texts of the reply_parameters: sent alone
        (
            "Bot username must be empty for login_url buttons in rich messages",
            e.BotUsernameMustBeEmptyForLoginUrlButtonsInRich,
        ),
        (
            "Can't parse InlineQueryResult: Can't parse InputRichBlock: Can't parse RichMessageButton: Bot username "
            "must be empty for login_url buttons in rich messages",
            e.CantParseInlineQueryResult,
        ),
        (
            "Can't parse InlineQueryResult: InputInvoiceMessageContent payload must be encoded in UTF-8",
            e.InputInvoiceMessageContentPayloadMustBeEncodedIn,
        ),
        (
            "InputInvoiceMessageContent payload must be encoded in UTF-8",
            e.InputInvoiceMessageContentPayloadMustBeEncodedIn,
        ),
        ("Text buttons are not allowed in the inline keyboard", e.TextButtonsAreNotAllowedInInlineKeyboard),
        (
            "Can't parse InlineKeyboardButton: Text buttons are not allowed in the inline keyboard",
            e.CantParseInlineKeyboardButton,
        ),
        (
            "Can't parse InputRichBlock: Can't parse RichMessageButton: Text buttons are not allowed in the inline "
            "keyboard",
            e.CantParseInputRichBlock,
        ),
        ("Text is too long", e.TextIsTooLong),
        ("Can't parse InputMedia: Text is too long", e.CantParseInputMedia),
        ("Can't parse InputPollOption: Text is too long", e.CantParseInputPollOption),
        ("photo must be uploaded as a file", e.PhotoMustBeUploadedAsFile),
        ("Story photo must be uploaded as a file", e.StoryPhotoMustBeUploadedAsFile),
        ("Photo must be uploaded as an InputFile", e.PhotoMustBeUploadedAsInputFile),
        ("There is no photo in the request", e.ThereIsNoPhotoInRequest),
        ("There is no live photo in the request", e.ThereIsNoLivePhotoInRequest),
        ("There is no sticker file in the request", e.ThereIsNoStickerFileInRequest),
        ("There is no sticker in the request", e.ThereIsNoStickerInRequest),
        ("method is available only in supergroups", e.MethodForSupergroupsOnly),  # by hand, unchanged
        (
            "method is available only in supergroup and channel chats",
            e.MethodIsAvailableOnlyInSupergroupAndChannelChats,
        ),
        ("Too many message identifiers specified", e.TooManyMessageIdentifiersSpecified),
        ("too many messages identifiers specified", e.TooManyMessagesIdentifiersSpecified),  # tdlib's, batch 8
    ):
        assert type(e.error_for(400, f"Bad Request: {text}")) is cls, text
    assert type(e.error_for(409, "Conflict: terminated by other setWebhook")) is e.TerminatedByOtherSetWebhook
    assert issubclass(e.TerminatedByOtherSetWebhook, e.Conflict)
    nested = {name: CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10e"] if CATALOGUE_HINTS[name].parent}
    assert nested == {
        "ExpectedUnicodeEmoji": "CantParseEmojiList",
        "TooManyEmojiSpecified": "CantParseEmojiList",
        "WrongPointSpecifiedInMaskPosition": "CantParseMaskPosition",
        "HashIsntValidBase64EncodedString": "CantParsePassportElementError",
        "WrongSourceSpecified": "CantParsePassportElementError",
        "WrongTelegramPassportElementTypeSpecified": "CantParsePassportElementError",
        "InlineQueryResultsButtonMustHaveExactlyOneOptional": "CantParseInlineQueryResultsButton",
        "BotUsernameMustBeEmptyForLoginUrlButtonsInRich": "CantParseInputRichBlock",
        "InputInvoiceMessageContentPayloadMustBeEncodedIn": "CantParseInlineQueryResult",
    }


def test_a_str_of_json_text_is_sent_as_it_is_with_its_escapes() -> None:
    """InputInvoiceMessageContentPayloadMustBeEncodedIn's hint: a result passed as a str of JSON text made with
    json.dumps keeps a lone \\uD800 escape as six ASCII characters, which tgforge sends unchanged in its JSON body and
    the Bot API server decodes to invalid UTF-8; a typed payload holding the lone surrogate
    itself never leaves tgforge."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    content = {"payload": "\ud800", "title": "t", "description": "d", "currency": "XTR", "prices": []}
    result = json.dumps({"type": "article", "id": "1", "title": "t", "input_message_content": content})
    assert "\\ud800" in result and result.isascii()
    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        bot.call("savePreparedInlineMessage", user_id=1, result=result)
        bot.call("answerInlineQuery", inline_query_id="1", results=f"[{result}]")
        with pytest.raises(UnicodeEncodeError):
            bot.save_prepared_inline_message(
                1,
                InlineQueryResultArticle(
                    id="1",
                    title="t",
                    input_message_content=InputInvoiceMessageContent(
                        title="t", description="d", payload="\ud800", currency="XTR", prices=[]
                    ),
                ),
            )
    assert len(requests) == 2
    single, many = (msgspec.json.decode(request.content) for request in requests)
    assert single["result"] == result  # sent as it is: the server's JSON parser meets the \\ud800 escape
    assert many["results"] == f"[{result}]"


def test_a_new_upload_and_an_ephemeral_message_are_sent_as_the_hints_say() -> None:
    """The batch 10e hints say tgforge sends a top-level InputFile as a part named after its parameter and a nested one
    as attach://<part> with its part (so "There is no … in the request" and "… must be uploaded as …" come only from a
    str), an EphemeralMessageParameters() as {} (an ordinary message) and one with only
    replace_callback_query_message without the ids, and an InlineQueryResultsButton without start_parameter or web_app
    when neither is given."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    photo = InputFile(b"x", filename="x.jpg")
    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        bot.call("setChatPhoto", chat_id=1, photo=photo)
        bot.call("setMyProfilePhoto", photo=InputProfilePhotoStatic(photo=photo))
        bot.call("sendMessage", chat_id=1, text="t", ephemeral_message_parameters=EphemeralMessageParameters())
        bot.call(
            "sendMessage",
            chat_id=1,
            text="t",
            ephemeral_message_parameters=EphemeralMessageParameters(replace_callback_query_message=True),
        )
        bot.call("answerInlineQuery", inline_query_id="1", results=[], button=InlineQueryResultsButton(text="Log in"))
    chat_photo, profile_photo = (request.content for request in requests[:2])
    assert b'name="photo"; filename="x.jpg"' in chat_photo
    assert b'{"type":"static","photo":"attach://file1"}' in profile_photo
    assert b'name="file1"; filename="x.jpg"' in profile_photo
    plain, replace, inline = (msgspec.json.decode(request.content) for request in requests[2:])
    assert plain["ephemeral_message_parameters"] == {}  # no field: an ordinary message
    assert replace["ephemeral_message_parameters"] == {"replace_callback_query_message": True}  # neither id
    assert inline["button"] == {"text": "Log in"}  # neither start_parameter nor web_app


def test_the_array_and_number_texts_keep_their_own_classes() -> None:
    """Batch 10f: "Expected an Array of …" comes bare for a method's own list parameter (plain classes, DEC-195), and
    for a list inside a rich block (a list block's items, a table's row) only inside "Can't parse InputRichBlock: …"
    (nested under it, DEC-194); inside another wrapper's text the outermost one wins (DEC-191). "Can't parse suggested
    tip amount as Number" comes only inside "Can't parse suggested tip amount: …" (nested under it)."""
    for text, cls in (
        ("Expected an Array of InlineKeyboardButton", e.ExpectedArrayOfInlineKeyboardButton),
        ("Can't parse InlineQueryResult: Expected an Array of InlineKeyboardButton", e.CantParseInlineQueryResult),
        ("Expected an Array of KeyboardButton", e.ExpectedArrayOfKeyboardButton),
        ("Expected an Array of InputRichBlock", e.ExpectedArrayOfInputRichBlock),
        (
            "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Expected an Array of InputRichBlock",
            e.CantParseInputRichBlock,
        ),
        ("Can't parse InputRichBlock: Expected an Array of InputRichBlock", e.CantParseInputRichBlock),
        (
            "Can't parse InputRichBlock: Expected an Array of InputRichBlockListItem",
            e.ExpectedArrayOfInputRichBlockListItem,
        ),
        (
            "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Can't parse InputRichBlock: Expected an "
            "Array of InputRichBlockListItem",
            e.ExpectedArrayOfInputRichBlockListItem,
        ),
        ("Can't parse InputRichBlock: Expected an Array of PageBlockTableCell", e.ExpectedArrayOfPageBlockTableCell),
        (
            "Can't parse InlineQueryResult: Can't parse InputRichBlock: Expected an Array of PageBlockTableCell",
            e.CantParseInlineQueryResult,
        ),
        ("Expected an Array of InputRichMessageMedia", e.ExpectedArrayOfInputRichMessageMedia),
        ("Expected an Array of String", e.ExpectedArrayOfString),
        ("Can't parse emoji list: expected an Array of string", e.CantParseEmojiList),
        ("Expected an Array of suggested tip amount", e.ExpectedArrayOfSuggestedTipAmount),
        ("Can't parse InlineQueryResult: Expected an Array of suggested tip amount", e.CantParseInlineQueryResult),
        (
            "Can't parse suggested tip amount: Can't parse suggested tip amount as Number",
            e.CantParseSuggestedTipAmountAsNumber,
        ),
        (
            "Can't parse InlineQueryResult: Can't parse suggested tip amount: Can't parse suggested tip amount as "
            "Number",
            e.CantParseInlineQueryResult,
        ),
        ("Expected an Array of LabeledPrice", e.ExpectedArrayOfLabeledPrice),
        ("Expected an Array of message identifiers", e.ExpectedArrayOfMessageIdentifiers),
        ("can't parse message identifier as a Number", e.CantParseMessageIdentifierAsNumber),
        ("Message identifier must be a Number", e.MessageIdentifierMustBeNumber),  # batch 10c, unchanged
        ("can't parse user identifier as a Number", e.CantParseUserIdentifierAsNumber),
        ('can\'t parse "max_tip_amount" as Number', e.CantParseMaxTipAmountAsNumber),
    ):
        assert type(e.error_for(400, f"Bad Request: {text}")) is cls, text
    assert issubclass(e.CantParseSuggestedTipAmountAsNumber, e.CantParseSuggestedTipAmount)
    nested = {name: CATALOGUE_HINTS[name].parent for name in HINT_BATCHES["10f"] if CATALOGUE_HINTS[name].parent}
    assert nested == {
        "ExpectedArrayOfInputRichBlockListItem": "CantParseInputRichBlock",
        "ExpectedArrayOfPageBlockTableCell": "CantParseInputRichBlock",
        "CantParseSuggestedTipAmountAsNumber": "CantParseSuggestedTipAmount",
    }


def test_a_list_and_a_number_are_sent_as_the_array_hints_say() -> None:
    """The batch 10f hints say tgforge sends a list as a JSON array and an int as its digits (never these texts), a str
    as it is (a str of digits for a list parameter parses as a number), and a value of another shape than the
    annotation as it is given (a single ReactionType for reaction, a float)."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": True})

    emoji = ReactionTypeEmoji(emoji="👍")
    with Bot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
        bot.delete_messages(1, [5, 6])
        bot.call("deleteMessages", chat_id=1, message_ids="5")
        bot.call("setMessageReaction", chat_id=1, message_id=5, reaction=emoji)
        bot.call("getCustomEmojiStickers", custom_emoji_ids="5368324170671202286")
        bot.call(
            "sendInvoice",
            chat_id=1,
            title="t",
            description="d",
            payload="p",
            currency="USD",
            prices=[],
            max_tip_amount=100.0,
        )
    sent = [msgspec.json.decode(request.content) for request in requests]
    assert sent[0]["message_ids"] == [5, 6]  # a JSON array of numbers
    assert sent[1]["message_ids"] == "5"  # a str as it is: its content, 5, parses as a number
    assert sent[2]["reaction"] == {"type": "emoji", "emoji": "👍"}  # an object, no array
    assert sent[3]["custom_emoji_ids"] == "5368324170671202286"
    assert b'"max_tip_amount":100.0' in requests[4].content  # a float keeps its point: no plain integer


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("Can't parse InputMedia: Can't parse MessageEntity: expected an Object", "CantParseInputMedia"),
        ("Can't parse InputMedia: Photo not found", "CantParseInputMedia"),
        ("Can't parse InputPollOption: Can't parse MessageEntity: expected an Object", "CantParseInputPollOption"),
        ("Can't parse InputChecklist: Can't parse MessageEntity: expected an Object", "CantParseInputChecklist"),
        (
            "Can't parse InputChecklist: Can't parse InputChecklistTask: Can't parse MessageEntity: expected an Object",
            "CantParseInputChecklist",
        ),
        ("Can't parse InlineQueryResult: Can't parse MessageEntity: expected an Object", "CantParseInlineQueryResult"),
        (
            "Can't parse InlineQueryResult: Can't parse InlineKeyboardButton: InlineKeyboardButton must be an Object",
            "CantParseInlineQueryResult",
        ),
        (
            "Can't parse InlineQueryResult: Can't parse InlineKeyboardButton: LoginUrl bot username is invalid",
            "CantParseInlineQueryResult",
        ),
        ("Can't parse InlineKeyboardButton: LoginUrl bot username is invalid", "LoginUrlBotUsernameIsInvalid"),
        ("Can't parse InlineQueryResult: Can't parse suggested tip amount: x", "CantParseInlineQueryResult"),
        ("Can't parse InlineQueryResult: Can't parse LabeledPrice: x", "CantParseInlineQueryResult"),
        ("Can't parse InlineQueryResult: Can't parse InputRichBlock: x", "CantParseInlineQueryResult"),
        ("Can't parse InlineQueryResult: Can't parse InputRichMessageMedia: x", "CantParseInlineQueryResult"),
        ("Can't parse InlineQueryResult: Can't parse RichMessageButton: x", "CantParseInlineQueryResult"),
        (
            "Can't parse InlineQueryResult: Can't parse InputRichBlock: Can't parse PageBlockTableCell: x",
            "CantParseInlineQueryResult",
        ),
        ("Can't parse InputRichBlock: Can't parse RichMessageButton: x", "CantParseInputRichBlock"),
        ("Can't parse InputRichBlock: Can't parse PageBlockTableCell: x", "CantParseInputRichBlock"),
        (
            "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Can't parse InputRichBlock: Can't parse "
            "PageBlockTableCell: x",
            "CantParseInputRichBlock",
        ),
        ("Can't parse InputStoryArea: can't parse ReactionType: Can't find field \"emoji\"", "CantParseInputStoryArea"),
        (
            "Can't parse InputStoryArea: can't parse ReactionType: invalid reaction type specified",
            "CantParseInputStoryArea",
        ),
        ("Can't parse ReactionType: Can't find field \"emoji\"", "CantParseReactionType"),
        ("Can't parse ReactionType: invalid reaction type specified", "InvalidReactionTypeSpecified"),
        ("Can't parse ShippingOption: Can't parse shipping option prices: x", "CantParseShippingOption"),
        (
            "Can't parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: LabeledPrice "
            "label must be non-empty",
            "CantParseShippingOption",
        ),
        (
            "Can't parse PassportElementError: hash isn't a valid base64-encoded string",
            "HashIsntValidBase64EncodedString",  # nested under it since batch 10e
        ),
        ("Can't parse sticker: sticker not found", "StickerNotFound"),
        ("Can't parse InputSticker: sticker not found", "CantParseInputSticker"),
        # a text a class by hand caught at 10.5.0 keeps it, whatever wraps it (DEC-189)
        ("Can't parse InputMedia: Can't parse entities: Can't find end of the entity", "CantFindEndOf"),
        ("Can't parse InputMedia: Can't parse entities: an unknown reason", "CantParseEntities"),
        ("Can't parse InlineQueryResult: Message text is empty", "MessageTextIsEmpty"),
    ],
)
def test_a_wrapper_inside_another_raises_the_class_its_hints_name(text: str, name: str) -> None:
    """The outermost wrapper wins (DEC-191, the maintainer's decision after batch 10b), a class nested under it on its
    own text, a class by hand on a text it caught at 10.5.0; each hint says so."""
    assert type(e.error_for(400, f"Bad Request: {text}")) is getattr(e, name)


@pytest.mark.parametrize(
    ("text", "never"),
    [
        ("Can't parse InputMedia: Can't parse MessageEntity: expected an Object", "CantParseMessageEntity"),
        ("Can't parse InlineQueryResult: Can't parse InlineKeyboardButton: x", "CantParseInlineKeyboardButton"),
        ("Can't parse InlineQueryResult: Can't parse suggested tip amount: x", "CantParseSuggestedTipAmount"),
        (
            "Can't parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: x",
            "CantParseLabeledPrice",
        ),
        (
            "Can't parse InputStoryArea: can't parse ReactionType: invalid reaction type specified",
            "CantParseReactionType",
        ),
        (
            "Can't parse InlineQueryResult: Can't parse InlineKeyboardButton: LoginUrl bot username is invalid",
            "CantParseInlineKeyboardButton",
        ),
    ],
)
def test_an_inner_wrapper_never_takes_the_outer_text(text: str, never: str) -> None:
    """DEC-191: an inner wrapper (and a class nested under it) never takes a text another wrapper's text comes first
    in: ``except <inner class>`` does not catch it, ``except <outer class>`` does."""
    error = e.error_for(400, f"Bad Request: {text}")
    assert not isinstance(error, getattr(e, never)), text
    outer = next(name for name, hint in CATALOGUE_HINTS.items() if text.lower().startswith(f"{hint.entry}: "))
    assert type(error) is getattr(e, outer)


@pytest.mark.parametrize("entry", sorted(INSIDE_HINTS))
def test_an_entry_sent_only_inside_another_wrapper_has_no_class(entry: str) -> None:
    """DEC-192: a wrapper's text the Bot API server sends only inside another wrapper's gets no class (the outer one
    always wins, DEC-191); its hint is in the outer class's docstring, and on its own its text raises BadRequest."""
    hint = INSIDE_HINTS[entry]
    outer = getattr(e, hint.inside)
    text = ENTRIES[(hint.error_code, entry)].texts[0].removeprefix("Bad Request: ").removesuffix("…")
    assert type(e.error_for(400, f"Bad Request: {text}x")) is e.BadRequest
    wrapped = ENTRIES[(hint.error_code, CATALOGUE_HINTS[hint.inside].entry)].texts[0].removesuffix("…")
    assert type(e.error_for(400, f"{wrapped}{text}x")) is outer
    assert " ".join(hint.hint.split()) in " ".join((outer.__doc__ or "").split())
    assert not any(entry in pattern for _, pattern, _ in e.NAMED_ERRORS)


def test_every_text_a_class_of_10_5_0_caught_still_raises_it() -> None:
    """DEC-185, DEC-192: every catalogue text, bare, inside every wrapper's text and inside two of them, raises the
    class the released 10.5.0 table gave it, or a subclass, so ``except <class of 10.5.0>`` still catches it. The
    10.5.0 table is a fixture (``tests/fixtures/errors_10_5_0.json``), read offline; no exception is allowed."""
    released = msgspec.json.decode((ROOT / "tests" / "fixtures" / "errors_10_5_0.json").read_bytes())
    rows = [(code, pattern, name) for code, pattern, name in released["named_errors"]]
    assert len({name for _, _, name in rows}) == 38

    def released_class(code: int, text: str) -> str | None:
        lower = text.lower()
        return next((name for row_code, pattern, name in rows if row_code == code and pattern in lower), None)

    failures: list[tuple[str, str, str]] = []

    def check(code: int, text: str) -> None:
        name = released_class(code, text)
        if name is not None and not issubclass(e.error_class(code, text), getattr(e, name)):
            failures.append((text, name, e.error_class(code, text).__name__))

    def inner(text: str) -> str:
        head, sep, rest = text.partition(": ")
        return rest if sep and head in {"Bad Request", "Forbidden", "Not Found", "Conflict"} else text

    texts = [(entry.error_code, text) for entry in CATALOGUE for text in entry.texts]
    inners = [inner(text) for code, text in texts if code == 400] + [
        pattern for code, pattern, _ in rows if code == 400
    ]
    wrappers = [text.removesuffix("…") for code, text in texts if code == 400 and text.endswith(": …")]
    hand = [pattern for code, pattern, _ in rows if code == 400]
    with_hand = [text for text in inners if any(pattern in text.lower() for pattern in hand)]
    assert len(wrappers) == 38 and with_hand
    for code, text in texts:
        check(code, text)
    for outer in wrappers:
        for text in inners:
            check(400, outer + text)
        for middle in wrappers:
            # a text no pattern of 10.5.0 is in raised the code's class there: any named class of the code is one
            twice = inners if any(pattern in (outer + middle).lower() for pattern in hand) else with_hand
            for text in twice:
                check(400, outer + inner(middle) + text)
    assert failures == []


@pytest.mark.parametrize("entry", sorted(INSIDE_HINTS))
def test_an_inside_hint_is_in_the_llms_output(entry: str) -> None:
    """DEC-192: the hint of an entry with no class of its own is in the llms/ reference and llms-full.txt, under the
    entry of its outer class (the reference files show only a docstring's first sentence)."""
    from codegen.llms import inside_hints

    hint = INSIDE_HINTS[entry]
    assert any(what == hint.hint for _, what in inside_hints(ROOT)[hint.inside])
    full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    reference = "".join(
        path.read_text(encoding="utf-8") for path in sorted((ROOT / "llms").glob("reference-errors*.md"))
    )
    for text in (full, reference):
        section = text[text.index(f"## `{hint.inside}`") :]
        section = section[: section.index("\n## ", 1)]
        assert f"What to do: {hint.hint}" in section
        assert "Also sent only inside its text, with no class of its own" in section
