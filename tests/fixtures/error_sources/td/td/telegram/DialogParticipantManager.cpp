//
// Copyright Aliaksei Levin (levlam@telegram.org), Arseny Smirnov (arseny30@gmail.com) 2014-2026
//
// Distributed under the Boost Software License, Version 1.0. (See accompanying
// file LICENSE_1_0.txt or copy at http://www.boost.org/LICENSE_1_0.txt)
//
// tgforge test fixture: excerpts of td/td/telegram/DialogParticipantManager.cpp at f10611ee1f03f91ddae8185483a1ccfd3d664668, each marked with its line range
// [lines 2753-2783]
void DialogParticipantManager::add_channel_participants(
    ChannelId channel_id, vector<UserId> user_ids, Promise<td_api::object_ptr<td_api::failedToAddMembers>> &&promise) {
  if (td_->auth_manager_->is_bot()) {
    return promise.set_error(400, "Bots can't add new chat members");
  }

  if (!td_->chat_manager_->have_channel(channel_id)) {
    return promise.set_error(400, "Chat info not found");
  }

  if (!td_->chat_manager_->get_channel_permissions(channel_id).can_invite_users() ||
      td_->chat_manager_->is_monoforum_channel(channel_id)) {
    return promise.set_error(400, "Not enough rights to invite members to the supergroup chat");
  }

  // can't invite self
  td::remove(user_ids, td_->user_manager_->get_my_id());

  TRY_RESULT_PROMISE(promise, input_users, td_->user_manager_->get_input_users(user_ids));

  for (auto user_id : user_ids) {
    speculative_add_channel_user(channel_id, user_id, DialogParticipantStatus::Member(0, string()),
                                 DialogParticipantStatus::Left());
  }

  if (input_users.empty()) {
    return promise.set_value(MissingInvitees().get_failed_to_add_members_object(td_->user_manager_.get()));
  }

  td_->create_handler<InviteToChannelQuery>(std::move(promise))->send(channel_id, user_ids, std::move(input_users));
}
