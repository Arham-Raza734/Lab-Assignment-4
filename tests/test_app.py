import pytest
from app import app, db, Task


# -----------------------------
# TEST CLIENT FIXTURE
# -----------------------------
@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.secret_key = "test-secret-key"

    with app.test_client() as client:
        with app.app_context():
            db.create_all()

        yield client

        with app.app_context():
            db.drop_all()


# -----------------------------
# SAMPLE DATA
# -----------------------------
valid_tasks = [
    {"title": "Buy milk"},
    {"title": "Complete assignment"},
    {"title": "Go to gym"},
]

invalid_tasks = [
    {"title": ""},
    {"title": " "},
    {"title": None},
    {},
]

long_tasks = [
    {"title": "A" * 200},
    {"title": "Very long task " * 50},
]


# -----------------------------
# ADD VALID TASKS
# -----------------------------
@pytest.mark.parametrize("task", valid_tasks)
def test_add_valid_tasks(client, task):
    response = client.post("/add", data=task, follow_redirects=True)

    assert response.status_code == 200

    with app.app_context():
        assert Task.query.count() == 1


# -----------------------------
# ADD INVALID TASKS
# -----------------------------
@pytest.mark.parametrize("task", invalid_tasks)
def test_add_invalid_tasks(client, task):
    response = client.post("/add", data=task, follow_redirects=True)

    assert response.status_code == 200

    with app.app_context():
        assert Task.query.count() == 0


# -----------------------------
# LONG TASK TITLES
# -----------------------------
@pytest.mark.parametrize("task", long_tasks)
def test_long_task_titles(client, task):
    response = client.post("/add", data=task, follow_redirects=True)

    assert response.status_code == 200


# -----------------------------
# DUPLICATE TASKS
# -----------------------------
def test_duplicate_tasks(client):
    task = {"title": "Buy groceries"}

    client.post("/add", data=task, follow_redirects=True)
    client.post("/add", data=task, follow_redirects=True)

    with app.app_context():
        assert Task.query.count() == 2


# -----------------------------
# GET ALL TASKS
# -----------------------------
def test_get_all_tasks(client):
    with app.app_context():
        db.session.add(Task(title="Task 1"))
        db.session.add(Task(title="Task 2"))
        db.session.commit()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Task 1" in response.data
    assert b"Task 2" in response.data


# -----------------------------
# EDIT TASK NORMAL
# -----------------------------
def test_edit_task_normal(client):
    with app.app_context():
        task = Task(title="Old Title")
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    response = client.post(
        f"/edit/{task_id}",
        data={"title": "New Title"},
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        updated_task = db.session.get(Task, task_id)
        assert updated_task.title == "New Title"


# -----------------------------
# EDIT INVALID ID
# -----------------------------
def test_edit_task_invalid_id(client):
    response = client.post(
        "/edit/999",
        data={"title": "Test"},
        follow_redirects=True
    )

    assert response.status_code in [404, 500]


# -----------------------------
# EDIT EMPTY TITLE
# -----------------------------
def test_edit_task_empty_title(client):
    with app.app_context():
        task = Task(title="Valid")
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    client.post(
        f"/edit/{task_id}",
        data={"title": ""},
        follow_redirects=True
    )

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.title == "Valid"


# -----------------------------
# DELETE TASK NORMAL
# -----------------------------
def test_delete_task_normal(client):
    with app.app_context():
        task = Task(title="Delete Me")
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    response = client.get(
        f"/delete/{task_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        assert db.session.get(Task, task_id) is None


# -----------------------------
# DELETE INVALID ID
# -----------------------------
def test_delete_task_invalid_id(client):
    response = client.get(
        "/delete/999",
        follow_redirects=True
    )

    assert response.status_code in [404, 500]


# -----------------------------
# TOGGLE COMPLETE
# -----------------------------
def test_complete_task_toggle(client):
    with app.app_context():
        task = Task(title="Toggle Task", completed=False)
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    client.get(f"/toggle/{task_id}", follow_redirects=True)

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.completed is True

    client.get(f"/toggle/{task_id}", follow_redirects=True)

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.completed is False


# -----------------------------
# TOGGLE INVALID ID
# -----------------------------
def test_toggle_invalid_id(client):
    response = client.get(
        "/toggle/999",
        follow_redirects=True
    )

    assert response.status_code in [404, 500]