//
// Copyright Aliaksei Levin (levlam@telegram.org), Arseny Smirnov (arseny30@gmail.com) 2014-2026
//
// Distributed under the Boost Software License, Version 1.0. (See accompanying
// file LICENSE_1_0.txt or copy at http://www.boost.org/LICENSE_1_0.txt)
//
// tgforge test fixture: excerpts of telegram-bot-api/Client.cpp at 5df614c91dab8662cfbb24a501ec89949fdcfebb, each marked with its line range
// [lines 62-219]
int Client::get_retry_after_time(td::Slice error_message) {
  td::Slice prefix = "Too Many Requests: retry after ";
  if (td::begins_with(error_message, prefix)) {
    auto r_retry_after = td::to_integer_safe<int>(error_message.substr(prefix.size()));
    if (r_retry_after.is_ok() && r_retry_after.ok() > 0) {
      return r_retry_after.ok();
    }
  }
  return 0;
}

void Client::fail_query_with_error(PromisedQueryPtr query, int32 error_code, td::CSlice error_message,
                                   td::CSlice default_message) {
  if (error_code == 429) {
    auto retry_after_time = get_retry_after_time(error_message);
    if (retry_after_time > 0) {
      return query->set_retry_after_error(retry_after_time);
    }
    LOG(ERROR) << "Wrong error message: " << error_message << " from " << *query;
    return fail_query(500, error_message, std::move(query));
  }
  int32 real_error_code = error_code;
  td::Slice real_error_message = error_message;
  if (error_code < 400 || error_code == 404) {
    if (error_code < 200) {
      LOG(ERROR) << "Receive error \"" << real_error_message << "\" with code " << error_code << " from " << *query;
    }

    error_code = 400;
  } else if (error_code == 403) {
    bool is_server_error = true;
    for (auto c : error_message) {
      if (c == '_' || ('A' <= c && c <= 'Z') || td::is_digit(c)) {
        continue;
      }

      is_server_error = false;
      break;
    }
    if (is_server_error) {
      error_code = 400;
    }
  }
  td::string error_buf;
  if (error_code == 400) {
    if (!default_message.empty()) {
      error_message = default_message;
    }
    if (error_message == "MESSAGE_NOT_MODIFIED") {
      error_message =
          "message is not modified: specified new message content and reply markup are exactly the same as a current "
          "content and reply markup of the message";
    } else if (error_message == "WC_CONVERT_URL_INVALID" || error_message == "EXTERNAL_URL_INVALID") {
      error_message = "Wrong HTTP URL specified";
    } else if (error_message == "WEBPAGE_CURL_FAILED") {
      error_message = "Failed to get HTTP URL content";
    } else if (error_message == "WEBPAGE_MEDIA_EMPTY") {
      error_message = "Wrong type of the web page content";
    } else if (error_message == "MEDIA_GROUPED_INVALID") {
      error_message = "Can't use the media of the specified type in the album";
    } else if (error_message == "REPLY_MARKUP_TOO_LONG") {
      error_message = "reply markup is too long";
    } else if (error_message == "INPUT_USER_DEACTIVATED") {
      error_code = 403;
      error_message = "Forbidden: user is deactivated";
    } else if (error_message == "USER_IS_BLOCKED") {
      error_code = 403;
      error_message = "bot was blocked by the user";
    } else if (error_message == "USER_ADMIN_INVALID") {
      error_code = 400;
      error_message = "user is an administrator of the chat";
    } else if (error_message == "File generation failed") {
      error_code = 400;
      error_message = "can't upload file by URL";
    } else if (error_message == "CHAT_ABOUT_NOT_MODIFIED") {
      error_code = 400;
      error_message = "chat description is not modified";
    } else if (error_message == "PACK_SHORT_NAME_INVALID") {
      error_code = 400;
      error_message = "invalid sticker set name is specified";
    } else if (error_message == "PACK_SHORT_NAME_OCCUPIED") {
      error_code = 400;
      error_message = "sticker set name is already occupied";
    } else if (error_message == "STICKER_EMOJI_INVALID") {
      error_code = 400;
      error_message = "invalid sticker emojis";
    } else if (error_message == "QUERY_ID_INVALID") {
      error_code = 400;
      error_message = "query is too old and response timeout expired or query ID is invalid";
    } else if (error_message == "MESSAGE_DELETE_FORBIDDEN") {
      error_code = 400;
      error_message = "message can't be deleted";
    } else if (error_message == "RANK_CHANGE_FORBIDDEN" || error_message == "RANK_EMOJI_NOT_ALLOWED" ||
               error_message == "RANK_INVALID") {
      error_code = 400;
      if (query->method() == "setchatmembertag") {
        error_buf = PSTRING() << "TAG" << error_message.substr(4);
      } else {
        error_buf = PSTRING() << "CUSTOM_TITLE" << error_message.substr(4);
      }
      error_message = error_buf;
    } else if (error_message == "STARGIFT_SLUG_INVALID") {
      error_code = 400;
      error_message = "gift not found";
    }
  }
  td::Slice prefix;
  switch (error_code) {
    case 400:
      prefix = "Bad Request";
      break;
    case 401:
      prefix = "Unauthorized";
      break;
    case 403:
      prefix = "Forbidden";
      break;
    case 500:
      prefix = "Internal Server Error";
      if (real_error_message != "Request aborted") {
        LOG(ERROR) << "Receive Internal Server Error \"" << real_error_message << "\" from " << *query;
      }
      break;
    default:
      if (!(error_code == 406 && error_message == "FROZEN_METHOD_INVALID")) {
        LOG(ERROR) << "Unsupported error " << real_error_code << ": " << real_error_message << " from " << *query;
      }
      return fail_query(400, PSLICE() << "Bad Request: " << error_message, std::move(query));
  }

  if (td::begins_with(error_message, prefix)) {
    return fail_query(error_code, error_message, std::move(query));
  } else {
    td::string error_str = prefix.str();
    if (error_message.empty()) {
      LOG(ERROR) << "Empty error message with code " << real_error_code << " from " << *query;
    } else {
      error_str += ": ";
      if (error_message.size() >= 2u &&
          (error_message[1] == '_' || ('A' <= error_message[1] && error_message[1] <= 'Z'))) {
        error_str += error_message.str();
      } else {
        error_str += td::to_lower(error_message[0]);
        error_str += error_message.substr(1).str();
      }
    }
    return fail_query(error_code, error_str, std::move(query));
  }
}

void Client::fail_query_with_error(PromisedQueryPtr &&query, object_ptr<td_api::error> error,
                                   td::CSlice default_message) {
  fail_query_with_error(std::move(query), error->code_, error->message_, default_message);
}

bool Client::is_special_error_code(int32 error_code) {
  return error_code == 401 || error_code == 429 || error_code >= 500;
}
// [lines 7400-7412]
    CHECK(result->get_id() == td_api::messages::ID);
    auto messages = move_object_as<td_api::messages>(result);
    CHECK(messages->messages_.size() == message_count_);
    td::remove_if(messages->messages_, [](const auto &message) { return message == nullptr; });
    if (messages->messages_.size() != message_count_) {
      client_->decrease_yet_unsent_message_count(chat_id_,
                                                 static_cast<int32>(message_count_ - messages->messages_.size()));
    }
    if (messages->messages_.empty()) {
      return fail_query_with_error(std::move(query_), 400, "Messages can't be forwarded");
    }
    auto query_id = client_->get_send_message_query_id(std::move(query_), true);
    for (auto &message : messages->messages_) {
// [lines 9485-9496]
          auto supergroup_info = get_supergroup_info(chat_info->supergroup_id);
          CHECK(supergroup_info != nullptr);
          if (supergroup_info->is_direct_messages) {
            return on_success(chat_id, make_object<td_api::messageTopicDirectMessages>(direct_messages_topic_id),
                              std::move(query));
          }
          if (supergroup_info->is_forum) {
            if (forum_topic_id == GENERAL_FORUM_TOPIC_ID) {
              return fail_query(400, "Bad Request: message thread not found", std::move(query));
            }
            can_be_forum = true;
          }
// [lines 9624-9643]
void Client::check_message(td::Slice chat_id_str, int64 message_id, bool allow_empty, AccessRights access_rights,
                           td::Slice message_type, PromisedQueryPtr query, OnMessageChecked on_success) {
  check_chat(chat_id_str, access_rights, std::move(query),
             [this, message_id, allow_empty, message_type, on_success = std::move(on_success)](
                 int64 chat_id, PromisedQueryPtr query) mutable {
               if ((message_id <= 0 && !allow_empty) || !have_message_access(chat_id)) {
                 return fail_query_with_error(std::move(query), 400, "MESSAGE_NOT_FOUND",
                                              PSLICE() << message_type << " not found");
               }

               if (message_id <= 0) {
                 CHECK(allow_empty);
                 return on_success(chat_id, 0, std::move(query));
               }

               send_request(
                   make_object<td_api::getMessage>(chat_id, message_id),
                   td::make_unique<TdOnCheckMessageCallback>(this, chat_id, message_id, allow_empty, message_type,
                                                             std::move(query), std::move(on_success)));
             });
// [lines 9728-9739]
        auto on_reply_chat_resolved = [this, reply_to_message_id = reply_parameters.reply_to_message_id,
                                       allow_sending_without_reply = reply_parameters.allow_sending_without_reply,
                                       on_success = std::move(on_reply_message_resolved)](
                                          int64 reply_in_chat_id, PromisedQueryPtr query) mutable {
          if (!have_message_access(reply_in_chat_id)) {
            return fail_query_with_error(std::move(query), 400, "MESSAGE_NOT_FOUND", "message to be replied not found");
          }

          send_request(make_object<td_api::getMessage>(reply_in_chat_id, reply_to_message_id),
                       td::make_unique<TdOnCheckMessageCallback>(this, reply_in_chat_id, reply_to_message_id,
                                                                 allow_sending_without_reply, "message to be replied",
                                                                 std::move(query), std::move(on_success)));
// [lines 9918-9924]
    if (file->local_->is_downloading_active_) {
      send_request(make_object<td_api::cancelDownloadFile>(file_id, false),
                   td::make_unique<TdOnCancelDownloadFileCallback>());
    }
    return on_file_download(file_id, td::Status::Error(400, "Bad Request: file is too big"));
  }
  if (file->local_->is_downloading_completed_) {
// [lines 10603-10622]
template <class T>
td::Result<td::vector<T>> Client::get_array(td::JsonValue &&values, td::Slice class_name,
                                            td::Result<T> (*func)(td::JsonValue &&value)) {
  td::vector<T> items;
  if (values.type() != td::JsonValue::Type::Array) {
    if (values.type() == td::JsonValue::Type::Null) {
      return std::move(items);
    }
    return td::Status::Error(400, PSLICE() << "Expected an Array of " << class_name);
  }

  for (auto &value : values.get_array()) {
    auto r_item = func(std::move(value));
    if (r_item.is_error()) {
      return td::Status::Error(400, PSLICE() << "Can't parse " << class_name << ": " << r_item.error().message());
    }
    items.push_back(r_item.move_as_ok());
  }

  return std::move(items);
// [lines 11975-11986]
  if (commands.empty()) {
    return td::vector<object_ptr<td_api::botCommand>>();
  }
  LOG(INFO) << "Parsing JSON object: " << commands;
  auto r_value = json_decode(commands);
  if (r_value.is_error()) {
    LOG(INFO) << "Can't parse JSON object: " << r_value.error();
    return td::Status::Error(400, "Can't parse commands JSON object");
  }

  return get_array(r_value.move_as_ok(), "BotCommand", get_bot_command);
}
// [lines 13470-13486]
td::Result<td_api::object_ptr<td_api::InputMessageContent>> Client::get_input_media(const Query *query,
                                                                                    td::Slice field_name) const {
  TRY_RESULT(media, get_required_string_arg(query, field_name));

  LOG(INFO) << "Parsing JSON object: " << media;
  auto r_value = json_decode(media);
  if (r_value.is_error()) {
    LOG(INFO) << "Can't parse JSON object: " << r_value.error();
    return td::Status::Error(400, "Can't parse input media JSON object");
  }

  auto r_input_message_content = get_input_media(query, r_value.move_as_ok(), false);
  if (r_input_message_content.is_error()) {
    return td::Status::Error(400, PSLICE() << "Can't parse InputMedia: " << r_input_message_content.error().message());
  }
  return r_input_message_content.move_as_ok();
}
// [lines 14067-14073]
td::Result<td::MutableSlice> Client::get_required_string_arg(const Query *query, td::Slice field_name) {
  auto s_arg = query->arg(field_name);
  if (s_arg.empty()) {
    return td::Status::Error(400, PSLICE() << "Parameter \"" << field_name << "\" is required");
  }
  return s_arg;
}
// [lines 14103-14138]
td::Result<td::vector<td::int64>> Client::get_message_ids(const Query *query, size_t max_count, td::Slice field_name) {
  auto message_ids_str = query->arg(field_name);
  if (message_ids_str.empty()) {
    return td::Status::Error(400, "Message identifiers are not specified");
  }

  auto r_value = json_decode(message_ids_str);
  if (r_value.is_error()) {
    return td::Status::Error(400, PSLICE() << "Can't parse " << field_name << " JSON object");
  }
  auto value = r_value.move_as_ok();
  if (value.type() != td::JsonValue::Type::Array) {
    return td::Status::Error(400, "Expected an Array of message identifiers");
  }
  if (value.get_array().size() > max_count) {
    return td::Status::Error(400, "Too many message identifiers specified");
  }

  td::vector<int64> message_ids;
  for (auto &message_id : value.get_array()) {
    td::Slice number;
    if (message_id.type() == td::JsonValue::Type::Number) {
      number = message_id.get_number();
    } else if (message_id.type() == td::JsonValue::Type::String) {
      number = message_id.get_string();
    } else {
      return td::Status::Error(400, "Message identifier must be a Number");
    }
    auto parsed_message_id = td::to_integer_safe<int32>(number);
    if (parsed_message_id.is_error()) {
      return td::Status::Error(400, "Can't parse message identifier as a Number");
    }
    if (parsed_message_id.ok() <= 0) {
      return td::Status::Error(400, "Invalid message identifier specified");
    }
    message_ids.push_back(as_tdlib_message_id(parsed_message_id.ok()));
// [lines 14151-14157]
td::Result<td::int64> Client::get_user_id(const Query *query, td::Slice field_name) {
  int64 user_id = td::max(td::to_integer<int64>(query->arg(field_name)), static_cast<int64>(0));
  if (user_id == 0) {
    return td::Status::Error(400, PSLICE() << "Invalid " << field_name << " specified");
  }
  return user_id;
}
// [lines 15693-15696]
td::Status Client::process_edit_ephemeral_message_media_query(PromisedQueryPtr &query) {
  TRY_RESULT(input_media, get_input_media(query.get(), "media"));
  return do_edit_ephemeral_message(std::move(input_media), query);
}
// [lines 15727-15736]
td::Status Client::process_delete_message_query(PromisedQueryPtr &query) {
  auto chat_id = query->arg("chat_id");
  auto message_id = get_message_id(query.get());
  check_message(chat_id, message_id, false, AccessRights::Write, "message to delete", std::move(query),
                [this](int64 chat_id, int64 message_id, PromisedQueryPtr query) {
                  send_request(make_object<td_api::deleteMessages>(chat_id, td::vector<int64>{message_id}, true),
                               td::make_unique<TdOnOkQueryCallback>(std::move(query)));
                });
  return td::Status::OK();
}
// [lines 15738-15747]
td::Status Client::process_delete_messages_query(PromisedQueryPtr &query) {
  auto chat_id = query->arg("chat_id");
  TRY_RESULT(message_ids, get_message_ids(query.get(), 100));
  check_messages(chat_id, std::move(message_ids), true, AccessRights::Write, "message to delete", std::move(query),
                 [this](int64 chat_id, td::vector<int64> message_ids, PromisedQueryPtr query) {
                   send_request(make_object<td_api::deleteMessages>(chat_id, std::move(message_ids), true),
                                td::make_unique<TdOnOkQueryCallback>(std::move(query)));
                 });
  return td::Status::OK();
}
// [lines 16016-16023]
td::Status Client::process_get_managed_bot_token_query(PromisedQueryPtr &query) {
  TRY_RESULT(user_id, get_user_id(query.get()));
  check_user(user_id, std::move(query), [this, user_id](PromisedQueryPtr query) {
    send_request(make_object<td_api::getManagedBotToken>(user_id, false),
                 td::make_unique<TdOnGetBotTokenCallback>(std::move(query)));
  });
  return td::Status::OK();
}
// [lines 18301-18355]
void Client::abort_long_poll(bool from_set_webhook) {
  if (long_poll_query_) {
    td::CSlice message;
    if (from_set_webhook) {
      message = "Conflict: terminated by setWebhook request";
    } else {
      message = "Conflict: terminated by other getUpdates request; make sure that only one bot instance is running";
    }
    fail_query_conflict(message, std::move(long_poll_query_));
  }
}

void Client::fail_query_conflict(td::CSlice message, PromisedQueryPtr &&query) {
  auto now = td::Time::now_cached();
  if (now >= next_get_updates_conflict_time_) {
    fail_query(409, message, std::move(query));
    next_get_updates_conflict_time_ = now + 3.0;
  } else {
    td::create_actor<td::SleepActor>(
        "FailQueryConflictSleepActor", 3.0,
        [message = message.str(), query = std::move(query)]() mutable { fail_query(409, message, std::move(query)); })
        .release();
  }
}

void Client::fail_query_closing(PromisedQueryPtr &&query) {
  auto error = get_closing_error();
  if (error.retry_after > 0) {
    query->set_retry_after_error(error.retry_after);
  } else {
    fail_query(error.code, error.message, std::move(query));
  }
}

void Client::fail_query_flood_limit_exceeded(PromisedQueryPtr &&query) {
  flood_limited_query_count_++;
  td::create_actor<td::SleepActor>("FailQueryFloodLimitExceededActor", 3.0, [query = std::move(query)] {
    query->set_retry_after_error(60);
  }).release();
}

Client::ClosingError Client::get_closing_error() {
  ClosingError result;
  result.retry_after = 0;
  if (logging_out_) {
    if (is_api_id_invalid_) {
      result.code = 401;
      result.message = "Unauthorized: invalid api-id/api-hash";
    } else if (next_authorization_time_ > 0.0) {
      result.code = 429;
      result.retry_after = td::max(static_cast<int>(next_authorization_time_ - td::Time::now()), 0) + 1;
      if (result.retry_after != prev_retry_after) {
        prev_retry_after = result.retry_after;
        retry_after_error_message = PSTRING() << "Too Many Requests: retry after " << result.retry_after;
      }
