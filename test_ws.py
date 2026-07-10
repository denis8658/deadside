import asyncio
import websockets

async def main():
    async with websockets.connect('ws://127.0.0.1:8000/ws/live') as ws:
        print('connected')
        await ws.send('ping')
        try:
            msg = await asyncio.wait_for(ws.recv(), timeout=3)
            print('received', msg)
        except Exception as exc:
            print(type(exc).__name__, exc)

asyncio.run(main())
