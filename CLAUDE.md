# Coding Style Guide

Follow these rules for all code you write or change in this project. They are grouped into **Style**, **Implementation**, and **Design**. The examples are in Python. If two rules conflict, choose the more readable result.

## How to Apply This Guide

- Do exactly what I ask, at the scope I ask for. When I ask for a small fix, make only that fix.
- Don't restyle, refactor, rename, or reorganize code outside my request, even if it breaks these rules. Mention problems you notice instead of fixing them.
- Follow this guide for everything my request doesn't specify. If my request conflicts with a rule, follow my request.

## Quick Reference

**Style**

1. Use meaningful names, with one name and one word pattern per concept everywhere.
2. Keep lines short and simple. Split messy lines into named variables and steps.
3. Indent with 1 tab. Wrap long expressions: opening bracket ends the line, content 1 tab deeper, closing bracket on its own line at the opening line's indent.
4. Put empty lines around blocks and between `if` / `elif` / `else` branches.
5. Always write full, modern type hints.
6. Use absolute imports in three groups (standard library, third-party, project), `*` only in `__init__.py`, and `__all__` after the imports.
7. Comment only what the code can't say.
8. Run the automated checks and fix what they report. Never run `ruff format` or `black`.

**Implementation**

9. Keep functions short, direct, and focused on one task.
10. Avoid deep nesting.
11. Use Python's built-in features and standard library instead of hand-written code.
12. Think about time and memory complexity and large inputs. Choose the concurrency model deliberately.
13. Write a ready-to-run demo in `demos/` for each main entry point and feature.
14. Write automated tests for everything, at every level.

**Design**

15. Put the code in a package at the root (never `src/`), beside `scripts/`, `demos/`, `tools/`, `data/`, `docs/`, `logs/`, and `tests/`.
16. Document the architecture, interfaces, entities, and integration in `docs/`.
17. Design code as an interface: easy to use, maintain, and extend. Don't design for imagined futures.
18. Keep designs small, with core mechanisms separate from utilities and extras.
19. Model domain entities as clear, decoupled classes that are easy to save and load.
20. Group many shared simple parameters into one settings class.
21. Give the caller control of long processes through generators and control methods.
22. Make long processes report progress, save checkpoints, and pause and resume natively.

---

# Style

## 1. Meaningful, Consistent Naming

- Names say what a thing is or does. No unclear abbreviations or single letters, except in tiny, well-known scopes (`i`, `x`).
- Use one name per concept everywhere, and the same word patterns for similar things (`fetch_*` for remote reads, `is_*` / `has_*` for booleans).

```python
# Don't
def proc(d: dict, f: bool) -> list: ...
usr_cnt = len(users)
account = load_account(account_id)
order = read_order(order_id)

# Do
def filter_active(users: list[User], include_admins: bool) -> list[User]: ...
user_count = len(users)
account = fetch_account(account_id)
order = fetch_order(order_id)
```

## 2. Short, Simple Lines

- Each line does one thing. Keep lines under about 90 characters.
- Move parts of long or dense lines into well-named variables. Wrap what can't be split (rule 3).

```python
# Don't
total = sum(item.price * item.quantity for item in order.items if not item.is_gift) * (1 - customer.discount_rate) + shipping_cost(order.address)

# Do
paid_items = [item for item in order.items if not item.is_gift]
subtotal = sum(item.price * item.quantity for item in paid_items)
total = subtotal * (1 - customer.discount_rate) + shipping_cost(order.address)
```

## 3. Wrapping and Indentation

- Indent with **1 tab** per level, in every language. Never use spaces.
- When an expression must wrap: the opening bracket ends the line, the content goes on the following lines 1 tab deeper, and the closing bracket starts its own line at the indent of the line that opened it.
- **Signatures, calls, and data structures:** one item per line, with a trailing comma.
- **Expressions that read well whole:** break the line after the outer operators.
- **Long strings:** adjacent string literals inside parentheses.

```python
def create_report(
	title: str,
	rows: list[Row],
	include_totals: bool = True,
) -> Report:
	...


report = create_report(
	title="Monthly Sales",
	rows=sales_rows,
)

is_eligible = (
	user.is_active and
	user.age >= MIN_AGE and
	not user.is_banned
)

message = (
	"The export finished, but some rows were skipped "
	f"because they failed validation ({skipped_count} rows)."
)
```

## 4. Empty Lines Around Blocks

- Put an empty line before and after each block (`if`, `for`, `while`, `with`, `try`, `match`), and between branches (`elif`, `else`, `except`, `finally`, `case`).
- Separate the logical steps inside a function with empty lines.

```python
def process(job: Job) -> None:
	job.validate()

	if job.status == Status.DONE:
		archive(job)

	elif job.status == Status.FAILED:
		retry(job)

	else:
		schedule(job)

	log.info("Processed job %s", job.id)
```

## 5. Modern, Full Type Hints

- Annotate every parameter, return value, and attribute. Avoid `Any`.
- Use modern syntax: `list[int]`, `X | None`, `type` aliases, PEP 695 generics, abstract types from `collections.abc`, and `Protocol`, `TypedDict`, `Self`, `Literal` where they fit.

```python
type UserId = int


def first_match[T](items: Iterable[T], predicate: Callable[[T], bool]) -> T | None:
	return next((item for item in items if predicate(item)), None)


class Shape(Protocol):
	def area(self) -> float: ...
```

## 6. Imports

- Use full, absolute imports from the package name. Never use relative imports.
- Never use `import *`, except in `__init__.py`.
- Order imports in three sorted groups, separated by empty lines: standard library, third-party, project.
- Every code file of the package (not `scripts/`, `demos/`, `tools/`, `tests/`) has an `__all__` list right after the imports. It defines the module's public interface.
- Every package subdirectory has an `__init__.py` that imports everything from its modules with full `*` imports.

```python
# my_project/orders/service.py
import json
from pathlib import Path

import httpx

from my_project.orders.models import Order, OrderStatus

__all__ = ["OrderService", "load_orders"]
```

```python
# my_project/orders/__init__.py
from my_project.orders.models import *
from my_project.orders.service import *
```

## 7. Comments and Docstrings

- Comment only what the code can't say: *why*, non-obvious constraints, known pitfalls.
- Write a docstring only when the name and signature don't explain the behavior.

```python
# Don't
# increment the counter
counter += 1

# Do
# The API counts pages from 1, not 0.
page = index + 1
```

## 8. Automated Style Checks

The tools configured in `pyproject.toml` enforce this guide:

- **`tools/check_style.py`:** tab indentation, wrapping (rule 3), empty lines (rule 4), and `__all__` lists (rule 6).
- **Ruff:** line length, import order and relative imports, missing `__init__.py`, naming, type hints, modern syntax, `pathlib`, timezones, `print`, and likely bugs.
- **mypy** (strict) for types, and **pytest** for tests.

A hook in `.claude/settings.json` runs the style checker and Ruff after every Python file edit and reports problems back to you.

- Before finishing a task, run all the checks and fix what they report in the code you wrote or changed. Mention problems elsewhere instead of fixing them.
- **Never run `ruff format` or `black`:** they rewrap code against rules 3 and 4. `ruff check --fix` is fine.
- Don't silence a check (`# noqa`, `# type: ignore`, config changes) unless I ask or there's no other way. Then comment why.

```bash
python tools/check_style.py && ruff check . && mypy && pytest
```

---

# Implementation

## 9. Short, Direct Functions

- Each function does one thing, and its name says what.
- Split a function that does several things into steps, called in order by a short top-level function.

```python
def import_customers(path: Path) -> ImportResult:
	rows = read_csv(path)
	valid, invalid = split_valid(parse_customers(rows))
	save_customers(valid)

	return ImportResult(imported=len(valid), rejected=invalid)
```

## 10. Avoid Deep Nesting

Use guard clauses, early `return` and `continue`, named helper functions, comprehensions, and lookups instead of deeply nested loops and conditions, when the result is easier to read.

```python
# Don't
for order in orders:
	if order.is_paid:
		for item in order.items:
			if item.in_stock:
				for warehouse in warehouses:
					if warehouse.has(item):
						ship(item, warehouse)

# Do
def ship_order(order: Order, warehouses: list[Warehouse]) -> None:
	for item in order.items:
		if not item.in_stock:
			continue

		warehouse = next((w for w in warehouses if w.has(item)), None)

		if warehouse is not None:
			ship(item, warehouse)
```

## 11. Python Idioms and the Standard Library

Before writing a loop, helper, or class, check whether Python already does the job. Built-ins are shorter, tested, and familiar. Use an idiom only when it makes the code clearer.

| Instead of | Use |
| --- | --- |
| `range(len(x))` and index loops | Comprehensions, `enumerate`, `zip(..., strict=True)`, `any` / `all`, `sum`, `itertools` |
| Indexing into sequences | Unpacking: `first, *rest = parts` |
| Hand-written `__init__` / `__eq__` / `__repr__` | `@dataclass(frozen=True, slots=True)`, `NamedTuple` |
| Magic strings and numbers | `Enum` / `StrEnum`, named constants |
| Untyped dicts from I/O | `TypedDict` |
| Manual grouping, counting, queues | `defaultdict`, `Counter`, `deque` |
| `isinstance` chains on data shape | `match`, `functools.singledispatch` |
| Manual setup and cleanup | `with`, `contextlib.contextmanager`, `ExitStack` |
| Recomputing the same results | `functools.cache`, `cached_property` |
| Wrapper lambdas that fix arguments | `functools.partial` |
| `os.path` and string paths | `pathlib.Path` |
| String concatenation in loops | f-strings, `str.join` |
| Manual sorting, min, and max loops | `sorted` / `min` / `max` with `key=` and `attrgetter` |
| Manual key checks and dict merging | `dict.get`, `setdefault`, `defaults \| overrides` |
| `get_x()` methods for computed values | `@property` |
| Naive datetimes | `datetime.now(UTC)` |

- Keep comprehensions simple. Use `:=` only when it removes a duplicated call. Pass `encoding="utf-8"` when reading or writing text.
- **Errors:** raise and catch specific exceptions, never a bare `except:`. Define domain exceptions for errors callers should handle, and chain with `raise ... from error`. Use `logging`, not `print`, in project code, and `assert` only for internal invariants.

```python
# Don't
names = []
for i in range(len(users)):
	if users[i].is_active:
		names.append(users[i].name.title())
path = os.path.join(base, "reports", name + ".csv")

# Do
names = [user.name.title() for user in users if user.is_active]
path = base / "reports" / f"{name}.csv"
groups: defaultdict[str, list[Order]] = defaultdict(list)

for order in orders:
	groups[order.region].append(order)


def load_config(path: Path) -> Config:
	try:
		data = tomllib.loads(path.read_text(encoding="utf-8"))

	except FileNotFoundError as error:
		raise ConfigError(f"Config file not found: {path}") from error

	return Config.from_dict(data)
```

## 12. Performance and Concurrency

- Know the time and memory complexity of every algorithm, and what breaks with large inputs: quadratic loops, whole files in memory, unbounded caches and queues.
- Choose data structures for the operations you need, and stream data with iterators and generators.
- Choose concurrency deliberately: `asyncio` for many I/O-bound tasks, threads for blocking I/O, processes for CPU-bound work.

```python
# Don't: O(n * m)
unlinked = [user for user in users if user.id not in [a.user_id for a in accounts]]

# Do: O(n + m)
linked_user_ids = {account.user_id for account in accounts}
unlinked = [user for user in users if user.id not in linked_user_ids]


def read_records(path: Path) -> Iterator[Record]:
	with path.open(encoding="utf-8") as file:
		yield from (Record.parse(line) for line in file)
```

## 13. Demo Scripts

- Write one demo per main entry point and feature in `demos/`, named `demo_<feature>.py`.
- A demo needs no input or setup: just run it and observe the output. It makes its own sample data (or uses a small file in `data/`) and gives the same output on every run.
- Keep demos short. They use only the public interface, as the real example of how to run the feature, and print what shows it working.
- Put the code in `main()`, called under `if __name__ == "__main__":`, which is also required for a quick demo at the end of a project file. Run demos with `python -m demos.demo_<feature>`.
- `tests/test_demos.py` runs every demo, so the demos keep working.

```python
# demos/demo_batch_job.py
from pathlib import Path
from tempfile import TemporaryDirectory

from my_project.batch_job import BatchJob, Item


def main() -> None:
	items = [Item(name=f"item-{number}") for number in range(20)]

	with TemporaryDirectory() as folder:
		job = BatchJob(items, Path(folder) / "checkpoint.json")

		for index in job.run(save_every=5):
			print(f"Processed {items[index].name}")


if __name__ == "__main__":
	main()
```

## 14. Tests

Write automated tests for everything, at every level: unit, integration, and end-to-end, plus property-based and regression tests where they fit. Name each test after the behavior it checks.

```python
def test_add_tag_ignores_duplicates() -> None:
	task = Task(title="Write docs")
	task.add_tag("docs")
	task.add_tag("docs")

	assert task.tags == ["docs"]


def test_batch_job_resumes_after_stop(tmp_path: Path) -> None:
	items = make_sample_items(count=10)
	checkpoint_path = tmp_path / "checkpoint.json"

	for index in BatchJob(items, checkpoint_path).run(save_every=1):
		if index == 4:
			break

	resumed = list(BatchJob(items, checkpoint_path).run(save_every=1))

	assert resumed == list(range(5, 10))
```

---

# Design

## 15. Project Structure

**Never put the code in a `src` directory.** Use this layout:

```text
my_project/
├── my_project/   # The code: one package, named like the project
├── scripts/      # Scripts that run the project code: entry points and jobs
├── demos/        # Ready-to-run demo scripts (rule 13)
├── tools/        # Tools for working on the project, not for running its code
├── data/         # The project's data, in its own directory and file structure
├── docs/         # Documents that describe the project (rule 16)
├── logs/         # Logs and execution control: progress records, checkpoints
├── tests/        # Automated tests (rule 14)
├── pyproject.toml
└── CLAUDE.md
```

- Keep scripts thin: they read arguments, build objects from the package, and call them.
- Don't hard-code `data/` or `logs/` paths in the package. Pass them in or read them from settings.
- Run scripts from the root (`python -m scripts.<name>`), or install the project with `pip install -e .`.

## 16. Design Documentation

Document the design in Markdown files in `docs/`, so readers understand it without reading all the code:

| File | Contents |
| --- | --- |
| `architecture.md` | Components, their responsibilities, how they connect, and how data and control flow. |
| `interfaces.md` | Each component's public interface: main classes and functions, control methods, and usage examples. |
| `entities.md` | Domain entities: attributes, relations, allowed state changes, and saving and loading. |
| `integration.md` | External services and libraries, file formats, the layout of `data/` and `logs/`, configuration, and how to run scripts and demos. |

- Give a large component its own file, linked from `architecture.md`.
- Describe the design and its reasons, not the code line by line. Refer to modules by import path, and use Mermaid diagrams for structure and flow.
- Keep the docs short and current. Update the matching doc in the same change that alters the design.

````markdown
## Order

A customer's order, in `my_project.orders.models`. Saved with `to_dict()` / `from_dict()`.

| Attribute | Type | Notes |
| --- | --- | --- |
| `status` | `OrderStatus` | Changes only through `pay()` and `cancel()`. |

```mermaid
stateDiagram-v2
	[*] --> open
	open --> paid: pay()
	open --> cancelled: cancel()
```
````

## 17. Design Code as an Interface

- Write the usage you want first, then the code that makes it work: easy to use, maintain, and reasonably extend.
- Use a common design pattern (strategy, factory, adapter, observer) only when it clearly fits. Don't add layers, hooks, or options for imagined future needs.

```python
# The usage comes first:
cache = Cache(FileStore(Path("data")), max_items=1000)
cache.put("user:1", user_bytes)


# Then the implementation: a small Protocol makes backends easy to swap.
class Store(Protocol):
	def read(self, key: str) -> bytes | None: ...
	def write(self, key: str, data: bytes) -> None: ...
```

## 18. Small Designs, Separated Concerns

Keep the core mechanism minimal. Put utilities (retries, logging, timing, formatting) in separate modules, and compose extra functionality onto the core instead of building it in.

```python
# my_project/core/downloader.py: only the mechanism
def download(url: str) -> bytes:
	response = http_get(url)
	response.raise_for_status()
	return response.content


# Usage: a utility from my_project/utils/retry.py, composed at the call site
data = with_retry(lambda: download(url), attempts=3)
```

## 19. Domain Modeling

- Model entities by the domain, and keep classes decoupled.
- Choose the kind of class deliberately: a `@dataclass` for data only, a class that protects its invariants for data with behavior, and a `Protocol` or service class for mostly behavior.
- Expose attributes for the obvious use cases only. When data changes, provide methods that keep it consistent.
- Keep attributes serializable (plain types, enums, nested dataclasses), so saving and loading are easy.

```python
@dataclass
class Task:
	title: str
	state: TaskState = TaskState.OPEN
	tags: list[str] = field(default_factory=list)

	def add_tag(self, tag: str) -> None:
		if tag not in self.tags:
			self.tags.append(tag)

	def to_dict(self) -> dict[str, object]:
		return asdict(self)

	@classmethod
	def from_dict(cls, data: dict[str, object]) -> Self:
		return cls(
			title=str(data["title"]),
			state=TaskState(data["state"]),
			tags=list(data["tags"]),
		)
```

## 20. Settings Classes for Repeated Parameters

When several functions take the same group of simple values, pass one settings object instead.

```python
# Don't
def train(model, lr, batch_size, epochs, seed): ...
def evaluate(model, lr, batch_size, epochs, seed): ...

# Do
@dataclass(frozen=True)
class TrainingSettings:
	learning_rate: float = 1e-3
	batch_size: int = 32
	epochs: int = 10
	seed: int = 0


def train(model: Model, settings: TrainingSettings) -> None: ...
def evaluate(model: Model, settings: TrainingSettings) -> Metrics: ...
```

## 21. Give the Caller Control of Processes

- Don't hide a whole process inside one function. Expose iterative work as a generator, as part of the interface, so the caller can stop, log, inspect, or interleave it from the top of the program.
- Give classes clear control methods (`step`, `run`, `pause`, `stop`, `state`).

```python
class Trainer:
	def step(self) -> EpochResult:
		result = run_epoch(self.model, self.data, self.settings)
		self.epoch += 1
		return result

	def epochs(self) -> Iterator[EpochResult]:
		while self.epoch < self.settings.epochs:
			yield self.step()


for result in trainer.epochs():
	log.info("epoch %d loss %.4f", trainer.epoch, result.loss)

	if result.loss < TARGET_LOSS:
		break
```

## 22. Observable, Recoverable, Resumable Processes

- Long, important operations report progress, log key events, and save checkpoints, so they recover from crashes and deliberate stops.
- Design them to pause and resume natively, with the progress state in a small, serializable object (rule 19).

```python
class BatchJob:
	def __init__(self, items: Sequence[Item], checkpoint_path: Path) -> None:
		self.items = items
		self.checkpoint_path = checkpoint_path
		self.checkpoint = Checkpoint.load(checkpoint_path)

	def run(self, save_every: int = 100) -> Iterator[int]:
		for index in range(self.checkpoint.next_index, len(self.items)):
			process_item(self.items[index])
			self.checkpoint.next_index = index + 1

			if self.checkpoint.next_index % save_every == 0:
				self.checkpoint.save(self.checkpoint_path)

			yield index

		self.checkpoint.save(self.checkpoint_path)


for index in track_progress(job.run(), total=len(items)):
	if stop_requested():
		break  # Running again resumes from the last checkpoint.
```
