---
inclusion: fileMatch
fileMatchPattern: "**/tests/**"
keywords: ["test", "testing", "pytest", "fixture", "mock", "hypothesis"]
---

# Testing Essentials

## Framework

- pytest + pytest-asyncio + pytest-cov + Hypothesis
- Target ≥90% coverage
- Mirror source structure: `src/module.py` → `tests/test_module.py`

## Fixtures

```python
@pytest.fixture(scope="function")  # function, class, module, session
def db_connection():
    conn = create_connection()
    yield conn
    conn.close()
```

## Parametrization

```python
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("", ""),
])
def test_uppercase(input, expected):
    assert uppercase(input) == expected
```

## Async Testing

```python
@pytest.mark.asyncio
async def test_async_function():
    result = await async_operation()
    assert result == expected
```

## Property-Based (Hypothesis)

```python
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort_is_idempotent(lst):
    assert sorted(sorted(lst)) == sorted(lst)
```

## Mocking

```python
def test_api_call(mocker):
    mock_response = mocker.Mock()
    mock_response.json.return_value = {"status": "ok"}
    mocker.patch("requests.get", return_value=mock_response)

    result = fetch_data()
    assert result["status"] == "ok"
```

## Test Categories

- **Unit**: Fast, isolated, mocked
- **Integration**: Real dependencies
- **Property**: Random inputs, universal properties
