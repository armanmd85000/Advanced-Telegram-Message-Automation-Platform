"""A bot to controll settings for tgcf live mode."""

import logging

import yaml
from telethon import events

from tgcf import config, const, plugins
from tgcf.bot.utils import (
    admin_protect,
    display_forwards,
    get_args,
    get_command_prefix,
    remove_source,
)
from tgcf.config import CONFIG, write_config
from tgcf.plugin_models import Style


@admin_protect
async def forward_command_handler(event):
    """Handle the `/forward` command."""
    notes = """The `/forward` command allows you to add a new forward.
    Example: suppose you want to forward from a to (b and c)

    ```
    /forward source: a
    dest: [b,c]
    ```

    a,b,c are chat ids

    """.replace(
        "    ", ""
    )

    try:
        args = get_args(event.message.text)
        if not args:
            raise ValueError(f"{notes}\n{display_forwards(config.CONFIG.forwards)}")

        parsed_args = yaml.safe_load(args)
        forward = config.Forward(**parsed_args)
        try:
            remove_source(forward.source, config.CONFIG.forwards)
        except:
            pass
        CONFIG.forwards.append(forward)
        config.from_to = await config.load_from_to(event.client, config.CONFIG.forwards)

        await event.respond("Success")
        write_config(config.CONFIG)
    except ValueError as err:
        logging.error(err)
        await event.respond(str(err))

    finally:
        raise events.StopPropagation


@admin_protect
async def remove_command_handler(event):
    """Handle the /remove command."""
    notes = """The `/remove` command allows you to remove a source from forwarding.
    Example: Suppose you want to remove the channel with id -100, then run

    `/remove source: -100`

    """.replace(
        "    ", ""
    )

    try:
        args = get_args(event.message.text)
        if not args:
            raise ValueError(f"{notes}\n{display_forwards(config.CONFIG.forwards)}")

        parsed_args = yaml.safe_load(args)
        source_to_remove = parsed_args.get("source")
        CONFIG.forwards = remove_source(source_to_remove, config.CONFIG.forwards)
        config.from_to = await config.load_from_to(event.client, config.CONFIG.forwards)

        await event.respond("Success")
        write_config(config.CONFIG)
    except ValueError as err:
        logging.error(err)
        await event.respond(str(err))

    finally:
        raise events.StopPropagation


@admin_protect
async def style_command_handler(event):
    """Handle the /style command"""
    notes = """This command is used to set the style of the messages to be forwarded.

    Example: `/style bold`

    Options are preserve,normal,bold,italics,code, strike

    """.replace(
        "    ", ""
    )

    try:
        args = get_args(event.message.text)
        if not args:
            raise ValueError(f"{notes}\n")
        _valid = [item.value for item in Style]
        if args not in _valid:
            raise ValueError(f"Invalid style. Choose from {_valid}")
        CONFIG.plugins.fmt.style = args
        await event.respond("Success")
        write_config(CONFIG)
    except ValueError as err:
        logging.error(err)
        await event.respond(str(err))

    finally:
        raise events.StopPropagation


async def start_command_handler(event):
    """Handle the /start command."""
    await event.respond(CONFIG.bot_messages.start)


async def help_command_handler(event):
    """Handle the /help command."""
    await event.respond(CONFIG.bot_messages.bot_help)


@admin_protect
async def setmsg_command_handler(event):
    """Handle /setmsg command."""
    args = get_args(event.message.text)
    if not args:
        await event.respond("Usage: /setmsg <message>")
        raise events.StopPropagation
    CONFIG.autopost.msg = args
    await event.respond(f"Message set to: {args}")
    write_config(CONFIG)
    raise events.StopPropagation


@admin_protect
async def setdelay_command_handler(event):
    """Handle /setdelay command."""
    args = get_args(event.message.text)
    if not args:
        await event.respond("Usage: /setdelay <min> <max>")
        raise events.StopPropagation
    try:
        parts = args.split()
        if len(parts) != 2:
            raise ValueError
        min_val = int(parts[0])
        max_val = int(parts[1])
        if min_val > max_val:
            await event.respond("Error: min > max")
            raise events.StopPropagation
        CONFIG.autopost.delay_min = min_val
        CONFIG.autopost.delay_max = max_val
        await event.respond(f"Delay set to: {min_val} - {max_val} seconds")
        write_config(CONFIG)
    except ValueError:
        await event.respond("Invalid format. Usage: /setdelay <min> <max> (in seconds)")
    finally:
        raise events.StopPropagation


@admin_protect
async def settarget_command_handler(event):
    """Handle /settarget command."""
    args = get_args(event.message.text)
    if not args:
        await event.respond("Usage: /settarget <channel_id or username>")
        raise events.StopPropagation
    try:
        # try to parse as int
        target = int(args)
    except ValueError:
        target = args
    CONFIG.autopost.target = target
    await event.respond(f"Target set to: {target}")
    write_config(CONFIG)
    raise events.StopPropagation


@admin_protect
async def startpost_command_handler(event):
    CONFIG.autopost.enabled = True
    await event.respond("Auto posting started!")
    write_config(CONFIG)
    raise events.StopPropagation


@admin_protect
async def stoppost_command_handler(event):
    CONFIG.autopost.enabled = False
    await event.respond("Auto posting stopped!")
    write_config(CONFIG)
    raise events.StopPropagation


def get_events():
    _ = get_command_prefix()
    logging.info(f"Command prefix is . for userbot and / for bot")
    command_events = {
        "start": (start_command_handler, events.NewMessage(pattern=f"{_}start")),
        "forward": (forward_command_handler, events.NewMessage(pattern=f"{_}forward")),
        "remove": (remove_command_handler, events.NewMessage(pattern=f"{_}remove")),
        "style": (style_command_handler, events.NewMessage(pattern=f"{_}style")),
        "help": (help_command_handler, events.NewMessage(pattern=f"{_}help")),
        "setmsg": (setmsg_command_handler, events.NewMessage(pattern=f"{_}setmsg")),
        "setdelay": (setdelay_command_handler, events.NewMessage(pattern=f"{_}setdelay")),
        "settarget": (settarget_command_handler, events.NewMessage(pattern=f"{_}settarget")),
        "startpost": (startpost_command_handler, events.NewMessage(pattern=f"{_}startpost")),
        "stoppost": (stoppost_command_handler, events.NewMessage(pattern=f"{_}stoppost")),
    }

    return command_events
