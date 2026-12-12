# Types: Games

The types that a method of the section "Games" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `GameHighScore`

Type (tgforge.types). This object represents one row of the high scores table for a game.

```python
class GameHighScore
GameHighScore(*, position: int, user: User, score: int)
```
