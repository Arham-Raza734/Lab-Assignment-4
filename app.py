from flask import Flask, render_template, request, redirect, url_for
from models import db, Task
from flask import request, redirect, url_for, flash
from sqlalchemy.exc import SQLAlchemyError


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.secret_key = "dev-secret-key"

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def index():
    tasks = Task.query.all()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    try:
        title = request.form.get("title", "").strip()

        if not title:
            flash("Task title cannot be empty.", "warning")
            return redirect(url_for("index"))

        new_task = Task(title=title)
        db.session.add(new_task)
        db.session.commit()

        flash("Task added successfully!", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Database error occurred while adding task.", "danger")

    except Exception:
        db.session.rollback()
        flash("Unexpected error occurred.", "danger")

    return redirect(url_for("index"))

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_task(id):
    task = Task.query.get_or_404(id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()

        if not title:
            flash("Title cannot be empty", "warning")
            return redirect(url_for("edit_task", id=id))

        task.title = title
        db.session.commit()
        flash("Task updated successfully", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", task=task)


@app.route("/delete/<int:id>")
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()

    return redirect(url_for("index"))


@app.route("/toggle/<int:id>")
def toggle_task(id):
    task = Task.query.get_or_404(id)
    task.completed = not task.completed
    db.session.commit()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)