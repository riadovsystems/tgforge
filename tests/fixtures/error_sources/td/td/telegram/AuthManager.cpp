//
// Copyright Aliaksei Levin (levlam@telegram.org), Arseny Smirnov (arseny30@gmail.com) 2014-2026
//
// Distributed under the Boost Software License, Version 1.0. (See accompanying
// file LICENSE_1_0.txt or copy at http://www.boost.org/LICENSE_1_0.txt)
//
// tgforge test fixture: excerpts of td/td/telegram/AuthManager.cpp at f10611ee1f03f91ddae8185483a1ccfd3d664668, each marked with its line range
// [lines 458-474]
void AuthManager::check_bot_token(uint64 query_id, string bot_token) {
  if (state_ == State::WaitPhoneNumber && net_query_id_ == 0) {
    // can ignore previous checks
    was_check_bot_token_ = false;  // TODO can we remove was_check_bot_token_?
  }
  if (state_ != State::WaitPhoneNumber) {
    return on_query_error(query_id, Status::Error(400, "Call to checkAuthenticationBotToken unexpected"));
  }
  if (!send_code_helper_.get_phone_number().empty() || was_qr_code_request_ || was_passkey_login_request_ ||
      was_web_token_login_request_) {
    return on_query_error(
        query_id, Status::Error(400, "Cannot set bot token after authentication began. You must log out first"));
  }
  if (was_check_bot_token_ && bot_token_ != bot_token) {
    return on_query_error(query_id, Status::Error(400, "Cannot change bot token. You must log out first"));
  }

