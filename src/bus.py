from async_event_bus import EventBus

from src.bot import BetterCog


class BusCog(BetterCog):
    BUS_HANDLERS: dict[str, list]

    async def cog_load(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                bus.on(event)(h)

    async def cog_unload(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                bus.unsubscribe(event, h)


bus = EventBus()  # HACK: Modules using the logger are imported through discord-py's auto cog importing         #fmt: skip
