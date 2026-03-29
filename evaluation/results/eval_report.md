# Evaluation summary

- Status: **incomplete**
- Tickets completed: **3** / 20
- Category split: standard=3, exception_heavy=0, conflict=0, not_in_policy=0
- Citation coverage: **100.0%**
- Unsupported claim rate: **0.0%**
- Correct escalation rate (conflict + not_in_policy): **0.0%**
- Escalation-case count: 0

## Example runs

- Exception handled: `TKT-009`
- Conflict with escalation: `TKT-015`
- Abstain / need-more-info path: `TKT-018`

Full JSON: `evaluation/results/eval_report.json`

## Error (partial run)

```
Traceback (most recent call last):
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/evaluation/evaluator.py", line 307, in evaluate
    _out, data, dt = run_one_ticket(t)
                     ^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/evaluation/evaluator.py", line 251, in run_one_ticket
    output = run_ticket(ticket)
             ^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/orchestrator/crew.py", line 218, in run_ticket
    ret_raw = str(crew_ret.kickoff())
                  ^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/crew.py", line 739, in kickoff
    result = self._run_sequential_process()
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/crew.py", line 1164, in _run_sequential_process
    return self._execute_tasks(self.tasks)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/crew.py", line 1256, in _execute_tasks
    task_output = task.execute_sync(
                  ^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/task.py", line 505, in execute_sync
    return self._execute_core(agent, context, tools)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/task.py", line 786, in _execute_core
    raise e  # Re-raise the exception after emitting the event
    ^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/task.py", line 698, in _execute_core
    result = agent.execute_task(
             ^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 729, in execute_task
    result = self._handle_execution_error(e, task, context, tools)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 641, in _handle_execution_error
    return self.execute_task(task, context, tools)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 729, in execute_task
    result = self._handle_execution_error(e, task, context, tools)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 641, in _handle_execution_error
    return self.execute_task(task, context, tools)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 729, in execute_task
    result = self._handle_execution_error(e, task, context, tools)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 640, in _handle_execution_error
    self._check_execution_error(e, task)
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 620, in _check_execution_error
    raise e
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 716, in execute_task
    result = self._execute_without_timeout(task_prompt, task)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agent/core.py", line 781, in _execute_without_timeout
    return self.agent_executor.invoke(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agents/crew_agent_executor.py", line 227, in invoke
    formatted_answer = self._invoke_loop()
                       ^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agents/crew_agent_executor.py", line 326, in _invoke_loop
    return self._invoke_loop_react()
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agents/crew_agent_executor.py", line 460, in _invoke_loop_react
    raise e
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/agents/crew_agent_executor.py", line 355, in _invoke_loop_react
    answer = get_llm_response(
             ^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/utilities/agent_utils.py", line 475, in get_llm_response
    raise e
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/utilities/agent_utils.py", line 465, in get_llm_response
    answer = llm.call(
             ^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/llms/providers/gemini/completion.py", line 369, in call
    return self._handle_completion(
           ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/llms/providers/gemini/completion.py", line 1166, in _handle_completion
    raise e from e
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/crewai/llms/providers/gemini/completion.py", line 1155, in _handle_completion
    response = self.client.models.generate_content(
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/models.py", line 6021, in generate_content
    response = self._generate_content(
               ^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/models.py", line 4683, in _generate_content
    response = self._api_client.request(
               ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/_api_client.py", line 1532, in request
    response = self._request(http_request, http_options, stream=False)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/_api_client.py", line 1327, in _request
    return self._retry(self._request_once, http_request, stream)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/tenacity/__init__.py", line 470, in __call__
    do = self.iter(retry_state=retry_state)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/tenacity/__init__.py", line 371, in iter
    result = action(retry_state)
             ^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/tenacity/__init__.py", line 413, in exc_check
    raise retry_exc.reraise()
          ^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/tenacity/__init__.py", line 184, in reraise
    raise self.last_attempt.result()
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.11/3.11.14_1/Frameworks/Python.framework/Versions/3.11/lib/python3.11/concurrent/futures/_base.py", line 449, in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.11/3.11.14_1/Frameworks/Python.framework/Versions/3.11/lib/python3.11/concurrent/futures/_base.py", line 401, in __get_result
    raise self._exception
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/tenacity/__init__.py", line 473, in __call__
    result = fn(*args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/_api_client.py", line 1304, in _request_once
    errors.APIError.raise_for_response(response)
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/errors.py", line 155, in raise_for_response
    cls.raise_error(response.status_code, response_json, response)
  File "/Users/sparshsharma/Desktop/Project/ecommerce-support-agent/.venv/lib/python3.11/site-packages/google/genai/errors.py", line 184, in raise_error
    raise ClientError(status_code, response_json, response)
google.genai.errors.ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-2.5-flash\nPlease retry in 51.491137036s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://ai.google.dev/gemini-api/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-2.5-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '51s'}]}}

```
