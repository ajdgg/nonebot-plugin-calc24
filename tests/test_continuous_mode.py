import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import nonebot
import pytest
from nonebot.exception import FinishedException
from nonebot.matcher import Matcher


@pytest.fixture
def game(monkeypatch):
    nonebot.init(driver="~none")
    import nonebot_plugin_calc24 as plugin

    monkeypatch.setattr(plugin, "_timers", {})
    monkeypatch.setattr(plugin, "_calc24_session", {"bob": "waiting_for_input"})
    monkeypatch.setattr(plugin, "_original_array", {"bob": {"array": [6, 6, 6, 6]}})
    monkeypatch.setattr(Matcher, "send", AsyncMock())
    return plugin


def message(text):
    return SimpleNamespace(
        sender=SimpleNamespace(nickname="Alice"),
        get_user_id=lambda: "alice",
        get_message=lambda: text,
    )


async def start_round(game):
    args = SimpleNamespace(extract_plain_text=lambda: "")
    await game.handle_first_receive(None, message(""), {}, args)


@pytest.mark.parametrize(
    "numbers, answer",
    [
        ([10, 2, 13, 3], "10+13-2+3"),
        ([5, 9, 7, 1], "(9-5)*(7-1)"),
    ],
)
def test_continuous_mode_grades_displayed_numbers(game, monkeypatch, numbers, answer):
    monkeypatch.setitem(game._continuous_mode, "pattern", True)

    async def play():
        await start_round(game)
        await game.handle_calc24_input(None, message("(11+5)/6*9"))
        Matcher.send.assert_awaited_with(f"Alice答对了呢，下一题是：{numbers}")

        await game.handle_calc24_input(None, message(answer))
        Matcher.send.assert_awaited_with("Alice答对了呢，下一题是：[1, 2, 3, 4]")
        assert game._original_array == {
            "alice": {"array": [1, 2, 3, 4]},
            "bob": {"array": [6, 6, 6, 6]},
        }

    with patch("random.sample", side_effect=[[11, 5, 9, 6], numbers, [1, 2, 3, 4]]):
        asyncio.run(play())


def test_single_round_still_checks_numbers_and_finishes(game, monkeypatch):
    monkeypatch.setitem(game._continuous_mode, "pattern", False)

    async def play():
        await start_round(game)
        await game.handle_calc24_input(None, message("6+6+6+6"))
        Matcher.send.assert_awaited_with("输入无效，请重新输入")
        with pytest.raises(FinishedException):
            await game.handle_calc24_input(None, message("1*2*3*4"))
        Matcher.send.assert_awaited_with("Alice答对了呢，游戏结束")
        assert "alice" not in game._calc24_session
        assert "alice" not in game._original_array

    with patch("random.sample", return_value=[1, 2, 3, 4]):
        asyncio.run(play())
