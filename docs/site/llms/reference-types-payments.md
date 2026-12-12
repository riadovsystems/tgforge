# Types: Payments

The types that a method of the section "Payments" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `LabeledPrice`

Type (tgforge.types). This object represents a portion of the price for goods or services.

```python
class LabeledPrice
LabeledPrice(*, label: str, amount: int)
```

## `ShippingOption`

Type (tgforge.types). This object represents one shipping option.

```python
class ShippingOption
ShippingOption(*, id: str, title: str, prices: list[LabeledPrice])
```

## `StarTransactions`

Type (tgforge.types). Contains a list of Telegram Star transactions.

```python
class StarTransactions
StarTransactions(*, transactions: list[StarTransaction])
```
