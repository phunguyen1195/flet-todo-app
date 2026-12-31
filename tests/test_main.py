import pytest

import main

class FakeResult:
    def __init__(self, data):
        self.data = data


class FakeQuery:
    def __init__(self,db):
        self.db = db
        self.action = None
        self.sort_by = None

    def select(self, columns="*"):
        self.action = "select"
        return self

    def order(self, column):
        self.sort_by = column
        return self

    def execute(self):
        self.db.calls.append(self.action)
        if self.action == "select":
            rows = [dict(r) for r in self.db.rows]
            if self.sort_by:
                rows.sort(key = lambda r: r[self.sort_by])
            return FakeResult(rows)
        raise AssertionError(f"unexpected request: {self.action}")


class FakeSupabase:
    def __init__(self, rows=None):
        self.rows = [dict(r) for r in rows or []]
        self.calls =[]

    def table(self, name):
        return FakeQuery(self)

@pytest.fixture
def make_app(monkeypatch):
    monkeypatch.setattr(main.TodoApp, "update", lambda self: None)
    monkeypatch.setattr(main.Task, "update", lambda self: None)

    def build(rows=None):
        db = FakeSupabase(rows)
        return main.TodoApp(db=db), db

    return build


def test_loads_saved_tasks_in_order(make_app):
    app, db = make_app([
        {"id": 2, "title": "Walk dog", "completed": True},
        {"id": 1, "title": "Buy milk", "completed": False},
    ])

    labels = [task.display_task.label for task in app.tasks.controls]

    assert labels == ["Buy milk", "Walk dog"]
    assert app.tasks.controls[1].display_task.value is True

