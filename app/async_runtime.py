import asyncio
import threading
import atexit

from concurrent.futures import TimeoutError as FutureTimeoutError


_event_loop = None
_loop_thread = None

_start_lock = threading.Lock()


def _run_event_loop(loop):

    asyncio.set_event_loop(loop)

    loop.run_forever()


def get_event_loop():

    global _event_loop
    global _loop_thread

    with _start_lock:

        if (
            _event_loop is not None
            and _loop_thread is not None
            and _loop_thread.is_alive()
            and not _event_loop.is_closed()
        ):

            return _event_loop

        _event_loop = asyncio.new_event_loop()

        _loop_thread = threading.Thread(
            target=_run_event_loop,
            args=(_event_loop,),
            name="agent-async-runtime",
            daemon=True,
        )

        _loop_thread.start()

        return _event_loop


def run_async(coroutine, timeout=200):

    loop = get_event_loop()

    future = asyncio.run_coroutine_threadsafe(
        coroutine,
        loop,
    )

    try:

        return future.result(timeout=timeout)

    except FutureTimeoutError:

        future.cancel()

        raise TimeoutError(
            "Asynchronous agent execution timed out."
        )


async def _cancel_pending_tasks():

    current_task = asyncio.current_task()

    tasks = [
        task
        for task in asyncio.all_tasks()
        if task is not current_task
    ]

    for task in tasks:

        task.cancel()

    if tasks:

        await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )


def shutdown_async_runtime():

    global _event_loop
    global _loop_thread

    with _start_lock:

        if (
            _event_loop is None
            or _event_loop.is_closed()
            or _loop_thread is None
            or not _loop_thread.is_alive()
        ):

            return

        try:

            future = asyncio.run_coroutine_threadsafe(
                _cancel_pending_tasks(),
                _event_loop,
            )

            future.result(timeout=5)

        except Exception:

            pass

        finally:

            _event_loop.call_soon_threadsafe(
                _event_loop.stop
            )

            _loop_thread.join(timeout=5)

            if not _loop_thread.is_alive():

                _event_loop.close()

                _event_loop = None
                _loop_thread = None


atexit.register(shutdown_async_runtime)