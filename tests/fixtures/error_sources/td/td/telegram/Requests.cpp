//
// Copyright Aliaksei Levin (levlam@telegram.org), Arseny Smirnov (arseny30@gmail.com) 2014-2026
//
// Distributed under the Boost Software License, Version 1.0. (See accompanying
// file LICENSE_1_0.txt or copy at http://www.boost.org/LICENSE_1_0.txt)
//
// tgforge test fixture: excerpts of td/td/telegram/Requests.cpp at f10611ee1f03f91ddae8185483a1ccfd3d664668, each marked with its line range
// [lines 1992-2007]
#define CLEAN_INPUT_STRING(field_name)                                  \
  if (!clean_input_string(field_name)) {                                \
    return send_error_raw(id, 400, "Strings must be encoded in UTF-8"); \
  }
#define CHECK_IS_BOT()                                              \
  if (!td_->auth_manager_->is_bot()) {                              \
    return send_error_raw(id, 400, "Only bots can use the method"); \
  }
#define CHECK_IS_USER()                                                    \
  if (td_->auth_manager_->is_bot()) {                                      \
    return send_error_raw(id, 400, "The method is not available to bots"); \
  }
#define CHECK_IS_USER_OR_BUSINESS()                                              \
  if (td_->auth_manager_->is_bot() && request.business_connection_id_.empty()) { \
    return send_error_raw(id, 400, "The method is not available to bots");       \
  }
