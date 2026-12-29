# Flet To-Do App

A cross-platform to-do list app written in Python with [Flet](https://flet.dev). Tasks are stored in a hosted PostgreSQL database on [Supabase](https://supabase.com), so they are still there after you close and reopen the app.

![Screenshot of the to-do app](assets/screenshot.png)

## Built with

- **Python** and **Flet** for the interface, using custom controls (`TodoApp`, `Task`)
- **Supabase** (PostgreSQL) for storage, through the official `supabase` Python client
- **uv** for dependencies and running the app
- **pytest** for tests, with a fake Supabase client so tests never touch real data

## Features

**Working now**

- Add tasks, saved to Supabase
- Load saved tasks when the app starts
- Edit, tick and delete tasks, with every change saved to Supabase
- Filter tabs for all, active and completed tasks

**Next**

- Show a message when a save fails or the connection is lost
- User login, so each person sees only their own tasks
- More tests: adding, editing, ticking, deleting and the filter tabs (loading saved tasks is tested so far)

## Running it locally

1. Install [uv](https://docs.astral.sh/uv/).
2. Clone the repo:

   ```
   git clone https://github.com/phunguyen1195/flet-todo-app.git
   cd flet-todo-app
   ```

3. Create a free Supabase project and run this in its SQL editor:

   ```sql
   create table tasks (
     id bigint generated always as identity primary key,
     title text not null,
     completed boolean not null default false
   );
   ```

   Turn on Row Level Security for the table and add a policy that allows the access you want.

4. Create a `.env` file in the project folder with your project's values (Project Settings → API):

   ```
   SUPABASE_URL=https://YOUR-PROJECT.supabase.co
   SUPABASE_PUBLISHABLE_KEY=your-publishable-key
   ```

   `.env` is listed in `.gitignore`, so it is never committed.

5. Run the app:

   ```
   uv run --env-file .env flet run
   ```

## Running the tests

```
uv run python -m pytest
```

The tests need no `.env` file and no internet connection. They give the app a fake Supabase client that keeps rows in memory, so your real tasks are never read or changed.

## How it works

`TodoApp` is the root control. On startup it loads every row from the `tasks` table and creates a `Task` control for each one. Adding a task inserts the row first, then shows it using the `id` the database returns, so the screen only shows tasks that were actually saved.

Edits, ticks and deletes follow the same rule. Each one targets a single row by its `id`, and the screen changes only if Supabase reports that the row was changed. If a tick fails to save, the checkbox flips back.

The Supabase client is created in `main` and passed in with `TodoApp(db=client)`, and `TodoApp` passes it to each `Task`. Nothing connects to the database when the file is imported, which lets the tests pass in a fake client instead.

The app uses Supabase's Data API with the publishable key, which is safe to ship in an app because Row Level Security decides which rows each request can reach.