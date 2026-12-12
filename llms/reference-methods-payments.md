# Bot API methods: Payments

The Bot API methods of the section "Payments" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `send_invoice`

Bot API method sendInvoice; awaited on AsyncBot. Use this method to send invoices.

```python
bot.send_invoice(
    chat_id: int | str,
    title: str,
    description: str,
    payload: str,
    currency: str,
    prices: Sequence[LabeledPrice],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    provider_token: str | None = None,
    max_tip_amount: int | None = None,
    suggested_tip_amounts: Sequence[int] | None = None,
    start_parameter: str | None = None,
    provider_data: str | None = None,
    photo_url: str | None = None,
    photo_size: int | None = None,
    photo_width: int | None = None,
    photo_height: int | None = None,
    need_name: bool | None = None,
    need_phone_number: bool | None = None,
    need_email: bool | None = None,
    need_shipping_address: bool | None = None,
    send_phone_number_to_provider: bool | None = None,
    send_email_to_provider: bool | None = None,
    is_flexible: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

## `create_invoice_link`

Bot API method createInvoiceLink; awaited on AsyncBot. Use this method to create a link for an invoice.

```python
bot.create_invoice_link(
    title: str,
    description: str,
    payload: str,
    currency: str,
    prices: Sequence[LabeledPrice],
    *,
    business_connection_id: str | None = None,
    provider_token: str | None = None,
    subscription_period: int | None = None,
    max_tip_amount: int | None = None,
    suggested_tip_amounts: Sequence[int] | None = None,
    provider_data: str | None = None,
    photo_url: str | None = None,
    photo_size: int | None = None,
    photo_width: int | None = None,
    photo_height: int | None = None,
    need_name: bool | None = None,
    need_phone_number: bool | None = None,
    need_email: bool | None = None,
    need_shipping_address: bool | None = None,
    send_phone_number_to_provider: bool | None = None,
    send_email_to_provider: bool | None = None,
    is_flexible: bool | None = None,
) -> str
```

## `answer_shipping_query`

Bot API method answerShippingQuery; awaited on AsyncBot. If you sent an invoice requesting a shipping address and the parameter is_flexible was specified, the Bot API will send an Update with a shipping_query field to the bot.

```python
bot.answer_shipping_query(
    shipping_query_id: str,
    ok: bool,
    *,
    shipping_options: Sequence[ShippingOption] | None = None,
    error_message: str | None = None,
) -> Literal[True]
```

## `answer_pre_checkout_query`

Bot API method answerPreCheckoutQuery; awaited on AsyncBot. Once the user has confirmed their payment and shipping details, the Bot API sends the final confirmation in the form of an Update with the field pre_checkout_query.

```python
bot.answer_pre_checkout_query(
    pre_checkout_query_id: str,
    ok: bool,
    *,
    error_message: str | None = None,
) -> Literal[True]
```

## `get_my_star_balance`

Bot API method getMyStarBalance; awaited on AsyncBot. A method to get the current Telegram Stars balance of the bot.

```python
bot.get_my_star_balance() -> StarAmount
```

## `get_star_transactions`

Bot API method getStarTransactions; awaited on AsyncBot. Returns the bot's Telegram Star transactions in chronological order.

```python
bot.get_star_transactions(*, offset: int | None = None, limit: int | None = None) -> StarTransactions
```

## `refund_star_payment`

Bot API method refundStarPayment; awaited on AsyncBot. Refunds a successful payment in Telegram Stars.

```python
bot.refund_star_payment(user_id: int, telegram_payment_charge_id: str) -> Literal[True]
```

## `edit_user_star_subscription`

Bot API method editUserStarSubscription; awaited on AsyncBot. Allows the bot to cancel or re-enable extension of a subscription paid in Telegram Stars.

```python
bot.edit_user_star_subscription(user_id: int, telegram_payment_charge_id: str, is_canceled: bool) -> Literal[True]
```
