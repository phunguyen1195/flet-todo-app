import os
from dataclasses import field
from typing import Any, Callable

import flet as ft
from supabase import create_client

# supabase = create_client(
#     os.environ["SUPABASE_URL"],
#     os.environ["SUPABASE_PUBLISHABLE_KEY"],
# )


@ft.control
class Task(ft.Column):
    db: Any = None
    task_name: str = ""
    task_id: int = 0
    completed: bool = False
    on_status_change: Callable[[], None] = field(default=lambda: None)
    on_delete: Callable[["Task"], None] = field(default=lambda task: None)

    def init(self):
        self.display_task = ft.Checkbox(
            value=self.completed, label=self.task_name, on_change=self.status_changed
        )
        self.edit_name = ft.TextField(expand=1)

        self.display_view = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.display_task,
                ft.Row(
                    spacing=0,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.CREATE_OUTLINED,
                            tooltip="Edit To-Do",
                            on_click=self.edit_clicked,
                        ),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE,
                            tooltip="Delete To-Do",
                            on_click=self.delete_clicked,
                        ),
                    ],
                ),
            ],
        )

        self.edit_view = ft.Row(
            visible=False,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.edit_name,
                ft.IconButton(
                    icon=ft.Icons.DONE_OUTLINE_OUTLINED,
                    icon_color=ft.Colors.GREEN,
                    tooltip="Update To-Do",
                    on_click=self.save_clicked,
                ),
            ],
        )
        self.controls = [self.display_view, self.edit_view]

    def edit_clicked(self, e):
        self.edit_name.value = self.display_task.label
        self.display_view.visible = False
        self.edit_view.visible = True
        self.update()

    def save_clicked(self, e):
        title = self.edit_name.value.strip()
        if not title:
            return
        result = (
            self.db.table("tasks")
            .update({"title": title})
            .eq("id", self.task_id)
            .execute()
        )
        if not result.data:
            return
        
        self.display_task.label = title
        self.display_view.visible = True
        self.edit_view.visible = False
        self.update()

    def status_changed(self, e):
        wanted = self.display_task.value
        result = (
            self.db.table("tasks")
            .update({"completed": wanted})
            .eq("id", self.task_id)
            .execute()
        )
        if result.data:
            self.completed = wanted
        else:
            self.display_task.value = self.completed

        self.on_status_change()

    def delete_clicked(self, e):
        self.on_delete(self)


@ft.control
class TodoApp(ft.Column):
    db: Any = None

    # application's root control is a Column containing all other controls
    def init(self):
        self.new_task = ft.TextField(hint_text="Whats needs to be done?", expand=True)
        self.tasks = ft.Column()

        self.filter = ft.TabBar(
            scrollable=False,
            tabs=[
                ft.Tab(label="all"),
                ft.Tab(label="active"),
                ft.Tab(label="completed"),
            ],
        )

        self.filter_tabs = ft.Tabs(
            length=3,
            selected_index=0,
            on_change=lambda e: self.update(),
            content=self.filter,
        )

        self.width = 600
        self.controls = [
            ft.Row(
                controls=[
                    self.new_task,
                    ft.FloatingActionButton(
                        icon=ft.Icons.ADD, on_click=self.add_clicked
                    ),
                ],
            ),
            ft.Column(
                spacing=25,
                controls=[
                    self.filter_tabs,
                    self.tasks,
                ],
            ),
        ]
        self.load_tasks()


    # Replace add_clicked() with 3 methods
    # def add_clicked(self, e):
    #     task = Task(
    #         task_name=self.new_task.value,
    #         on_status_change=self.task_status_change,
    #         on_delete=self.task_delete,
    #     )
    #     self.tasks.controls.append(task)
    #     self.new_task.value = ""
    #     self.update()

    def load_tasks(self):
        result = self.db.table("tasks").select("*").order("id").execute()
        for row in result.data:
            self.show_task(row)

    def show_task(self, row):
        task = Task(
            db= self.db,
            task_name=row["title"],
            task_id= row["id"],
            completed=row["completed"],
            on_status_change=self.task_status_change,
            on_delete= self.task_delete,
        )
        self.tasks.controls.append(task)

    def add_clicked(self, e):
        title = self.new_task.value.strip()
        if not title:
            return
        result = self.db.table("tasks").insert({"title": title}).execute()
        self.show_task(result.data[0])
        self.new_task.value = ""
        self.update()

    def task_status_change(self):
        self.update()

    def task_delete(self, task):
        result = self.db.table("tasks").delete().eq("id", task.task_id).execute()
        if not result.data:
            return
        self.tasks.controls.remove(task)
        self.update()

    def before_update(self):
        status = self.filter.tabs[self.filter_tabs.selected_index].label
        for task in self.tasks.controls:
            task.visible = (
                status == "all"
                or (status == "active" and not task.completed)
                or (status == "completed" and task.completed)
            )

    def tabs_changed(self, e):
        self.update()


def main(page: ft.Page):
    supabase = create_client(
        os.environ["SUPABASE_URL"],
        os.environ["SUPABASE_PUBLISHABLE_KEY"],
    )

    page.title = "To-Do App"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.update()

    # create application instance
    app = TodoApp(db=supabase)

    # add application's root control to the page
    page.add(app)

if __name__ == "__main__":
    ft.run(main)