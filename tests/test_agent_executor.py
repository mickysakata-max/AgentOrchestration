import asyncio

from src.agent.executor import AgentExecutor


def test_cancelled_execution_stores_terminal_result():
    asyncio.run(_assert_cancelled_execution_stores_terminal_result())


async def _assert_cancelled_execution_stores_terminal_result():
    executor = AgentExecutor()
    started = asyncio.Event()

    async def handler(agent_id, task):
        started.set()
        await asyncio.sleep(10)

    execute_task = asyncio.create_task(
        executor.execute("agent-1", {"id": "task-1"}, handler)
    )

    while not executor._active_tasks:
        await asyncio.sleep(0)

    execution_id = next(iter(executor._active_tasks))
    await started.wait()

    assert executor.cancel(execution_id)

    try:
        await execute_task
    except asyncio.CancelledError:
        pass
    else:
        raise AssertionError("execute task should be cancelled")

    result = executor.get_result(execution_id)
    assert result["execution_id"] == execution_id
    assert result["agent_id"] == "agent-1"
    assert result["task_id"] == "task-1"
    assert result["status"] == "cancelled"
    assert result["error"] == "Execution cancelled"
    assert result["duration"] >= 0


def test_shutdown_stores_cancelled_results_for_active_executions():
    asyncio.run(
        _assert_shutdown_stores_cancelled_results_for_active_executions()
    )


async def _assert_shutdown_stores_cancelled_results_for_active_executions():
    executor = AgentExecutor()
    started = asyncio.Event()

    async def handler(agent_id, task):
        started.set()
        await asyncio.sleep(10)

    execute_task = asyncio.create_task(
        executor.execute("agent-2", {"id": "task-2"}, handler)
    )

    while not executor._active_tasks:
        await asyncio.sleep(0)

    execution_id = next(iter(executor._active_tasks))
    await started.wait()

    await executor.shutdown()

    try:
        await execute_task
    except asyncio.CancelledError:
        pass
    else:
        raise AssertionError("execute task should be cancelled")

    result = executor.get_result(execution_id)
    assert result["execution_id"] == execution_id
    assert result["agent_id"] == "agent-2"
    assert result["task_id"] == "task-2"
    assert result["status"] == "cancelled"
