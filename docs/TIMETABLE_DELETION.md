# Timetable deletion and review catalog

The administrator may explicitly delete a draft, published or archived timetable from its detail page. The confirmation explains that audit records and warehouse facts will also be removed. Faculty, divisions, courses, eligibility and assignments are retained.

`sp_delete_run(run_id, actor_id)` checks for an active ADMIN account and acquires the common scheduling lock. It deletes the run's warehouse facts, audit records, occupied periods, session headers and run in dependency order. The Python transaction context owns commit/rollback. An exception rolls back the unit. The procedure clears its connection-scoped deletion marker on both success and failure. Delete guards still reject direct removal of published entries outside this explicit path. This is application workflow protection, not protection against a privileged database administrator.

Archived cohorts no longer block new division or offering inserts solely because an archive exists. Catalog records still referenced by a saved schedule remain protected. Delete the referencing timetables before changing those records. A new division requires teaching assignments before its cohort can generate a complete timetable.

## Team preparation

Prasanna should explain the procedure, foreign-key deletion order, trigger exception, shared lock and transaction rollback. Tanay should explain the confirmation, administrator requirement, removed warehouse facts and preserved catalog. Archit should explain the lifecycle and that generation/backtracking is unchanged.

## Setup

Fresh installations include `sql/09_delete_timetable.sql`. Existing prepared local installations can run `.venv\Scripts\python.exe scripts/enable_timetable_deletion.py`; it uses the ignored local administrative configuration. Do not run it against an unrelated database.

`scripts/prepare_review_catalog.py --activate` creates a NEW synthetic review database with SY-A through SY-E, TY-A through TY-C, 13 faculty, 42 offerings, eight classrooms and four computer laboratories. It preserves the previous database and keeps a local configuration backup in ignored `work/`. It requires the prepared local administrative configuration and grants the existing application account access to the new database. Restart the application after activation. It does not generate or publish schedules automatically.

Verification tests cover successful deletion with warehouse cleanup, catalog preservation, non-admin rejection, direct published-entry protection, division CRUD and visible form errors. Recorded historical test counts elsewhere refer to their dated runs.
