//
// Copyright Aliaksei Levin (levlam@telegram.org), Arseny Smirnov (arseny30@gmail.com) 2014-2026
//
// Distributed under the Boost Software License, Version 1.0. (See accompanying
// file LICENSE_1_0.txt or copy at http://www.boost.org/LICENSE_1_0.txt)
//
// tgforge test fixture: excerpts of td/td/telegram/InlineKeyboardButton.cpp at f10611ee1f03f91ddae8185483a1ccfd3d664668, each marked with its line range
// [lines 225-262]

Result<InlineKeyboardButton> InlineKeyboardButton::get_inline_keyboard_button(
    td_api::object_ptr<td_api::inlineKeyboardButton> &&button, bool switch_inline_buttons_allowed) {
  CHECK(button != nullptr);
  if (!clean_input_string(button->text_)) {
    return Status::Error(400, "Inline keyboard button text must be encoded in UTF-8");
  }
  if (button->text_.empty()) {
    return Status::Error(400, "Inline keyboard button text must be non-empty");
  }
  if (button->type_ == nullptr) {
    return Status::Error(400, "Inline keyboard button type must be non-empty");
  }

  InlineKeyboardButton keyboard_button;
  keyboard_button.text_ = std::move(button->text_);
  keyboard_button.style_ = KeyboardButtonStyle(std::move(button->style_), button->icon_custom_emoji_id_);

  switch (button->type_->get_id()) {
    case td_api::inlineKeyboardButtonTypeUrl::ID: {
      auto button_type = td_api::move_object_as<td_api::inlineKeyboardButtonTypeUrl>(button->type_);
      auto user_id = LinkManager::get_link_user_id(button_type->url_);
      if (user_id.is_valid()) {
        keyboard_button.type_ = Type::User;
        keyboard_button.user_id_ = user_id;
        break;
      }
      auto r_url = LinkManager::check_link(button_type->url_);
      if (r_url.is_error()) {
        return Status::Error(400, PSLICE() << "Inline keyboard button " << r_url.error().message());
      }
      keyboard_button.type_ = Type::Url;
      keyboard_button.data_ = r_url.move_as_ok();
      if (!clean_input_string(keyboard_button.data_)) {
        return Status::Error(400, "Inline keyboard button URL must be encoded in UTF-8");
      }
      break;
    }
