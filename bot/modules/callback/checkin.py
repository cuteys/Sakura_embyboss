import asyncio
import random
from datetime import datetime, timezone, timedelta

from pyrogram import filters

from bot import bot, _open, sakura_b, api as config_api
from bot.func_helper.filters import user_in_group_on_filter
from bot.func_helper.msg_utils import callAnswer, sendMessage, deleteMessage
from bot.sql_helper.sql_emby import sql_get_emby, sql_update_emby, Emby


@bot.on_callback_query(filters.regex('checkin') & user_in_group_on_filter)
async def user_in_checkin(_, call):
    if config_api.webapp_url and config_api.webapp_url.strip():
        await callAnswer(call, '📅 这个签到按钮已过期，请重新打开菜单签到。', True)
        return

    now = datetime.now(timezone(timedelta(hours=8))).replace(tzinfo=None)
    today = now.strftime("%Y-%m-%d")
    if ':' not in call.data:
        await callAnswer(call, '📅 这个签到按钮已过期，请重新打开菜单签到。', True)
        return
    else:
        _, date_str = call.data.split(':', 1)
        if date_str != today:
            await callAnswer(call, '📅 这个签到按钮已过期，请重新打开菜单签到。', True)
            return

    if _open.checkin:
        e = sql_get_emby(call.from_user.id)
        if not e:
            await callAnswer(call, '🧮 未查询到数据库', True)

        elif not e.ch or e.ch.strftime("%Y-%m-%d") < today:
            if _open.checkin_lv:
                if e.lv > _open.checkin_lv:
                    await callAnswer(call, f'❌ 您无权签到，如有异议，请不要有异议。', True)
                    return
            reward = random.randint(_open.checkin_reward[0], _open.checkin_reward[1])
            s = e.iv + reward
            sql_update_emby(Emby.tg == call.from_user.id, iv=s, ch=now)
            text = f'🎉 **签到成功** | {reward} {sakura_b}\n💴 **当前持有** | {s} {sakura_b}\n⏳ **签到日期** | {now.strftime("%Y-%m-%d")}'
            await asyncio.gather(deleteMessage(call), sendMessage(call, text=text))

        else:
            await callAnswer(call, '⭕ 您今天已经签到过了，再签到剁掉你的小鸡鸡🐤。', True)
    else:
        await callAnswer(call, '❌ 未开启签到功能，等待！', True)
